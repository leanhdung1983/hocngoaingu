"""JSON/JSONL repository for learner progress, vocabulary mastery, and checkpoints."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from app.storage.json_store import JsonFileStore, sanitize_key


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _normalize_text(value: Any) -> str:
    return " ".join(str(value).strip().lower().split())


class ProgressRepository:
    """Persists mutable learner state as atomic JSON snapshots + append-only JSONL events."""

    def __init__(self, store: JsonFileStore) -> None:
        self.store = store

    def _progress_path(self, owner_id: str, lesson_id: str, version: str):
        safe_owner = sanitize_key(owner_id)
        safe_file = sanitize_key(f"{lesson_id}@{version}") + ".json"
        return self.store.resolve_path("users", safe_owner, "progress", safe_file)

    def _events_path(self, owner_id: str, occurred_at: str):
        safe_owner = sanitize_key(owner_id)
        month = occurred_at[:7] if len(occurred_at) >= 7 else _utc_now()[:7]
        return self.store.resolve_path("users", safe_owner, "events", f"{month}.jsonl")

    def _dedup_path(self, owner_id: str):
        safe_owner = sanitize_key(owner_id)
        return self.store.resolve_path("users", safe_owner, "processed_event_ids.json")

    def _is_duplicate_event(self, owner_id: str, event_id: str) -> bool:
        ids = self.store.read_json(self._dedup_path(owner_id), default=[])
        return event_id in ids

    def _mark_event_processed(self, owner_id: str, event_id: str) -> None:
        path = self._dedup_path(owner_id)
        ids: list[str] = self.store.read_json(path, default=[])
        if event_id not in ids:
            ids.append(event_id)
            if len(ids) > 10000:
                ids = ids[-10000:]
            self.store.write_json_atomic(path, ids)

    def _init_progress(self, owner_id: str, lesson: dict[str, Any]) -> dict[str, Any]:
        flow = lesson.get("learning_flow", [])
        first_step_id = flow[0]["step_id"] if flow else "step-vocab-preview"
        now = _utc_now()
        step_states: dict[str, Any] = {}
        for idx, step in enumerate(flow):
            step_states[step["step_id"]] = {
                "status": "available" if idx == 0 else "locked",
                "data": {},
                "updated_at": now,
            }
        return {
            "schema_version": "1.0.0",
            "owner_id": owner_id,
            "lesson_id": lesson["lesson_id"],
            "lesson_version": lesson["version"],
            "language_code": lesson["language_code"],
            "status": "not_started",
            "current_step_id": first_step_id,
            "unlocked_step_ids": [first_step_id],
            "completed_step_ids": [],
            "vocabulary_progress": {
                item["vocabulary_id"]: {
                    "status": "new",
                    "seen_count": 0,
                    "listen_count": 0,
                    "correct_count": 0,
                    "incorrect_count": 0,
                    "last_reviewed_at": None,
                }
                for item in lesson.get("vocabulary_set", [])
            },
            "vocabulary_checkpoints": [],
            "step_states": step_states,
            "sync_version": 1,
            "started_at": None,
            "completed_at": None,
            "updated_at": now,
        }

    def get_or_create_progress(self, owner_id: str, lesson: dict[str, Any]) -> dict[str, Any]:
        with self.store.lock_owner(owner_id):
            path = self._progress_path(owner_id, lesson["lesson_id"], lesson["version"])
            data = self.store.read_json(path)
            if data is None:
                data = self._init_progress(owner_id, lesson)
                self.store.write_json_atomic(path, data)
            return data

    def _recompute_unlocks(self, lesson: dict[str, Any], progress: dict[str, Any]) -> list[str]:
        """Re-evaluate step unlock rules strictly on the server."""
        flow = lesson.get("learning_flow", [])
        unlocked = set(progress.get("unlocked_step_ids", []))
        completed = set(progress.get("completed_step_ids", []))
        vocab_prog = progress.get("vocabulary_progress", {})
        seen_total = sum(1 for v in vocab_prog.values() if v.get("seen_count", 0) > 0)
        best_checkpoint = max(
            (cp.get("score", 0) for cp in progress.get("vocabulary_checkpoints", [])),
            default=0,
        )
        now = _utc_now()
        newly_unlocked: list[str] = []

        for idx, step in enumerate(flow):
            sid = step["step_id"]
            if idx == 0:
                unlocked.add(sid)
                continue
            if sid in unlocked:
                continue
            rule = step.get("unlock_rule") or {}
            reqs = rule.get("requires_step_ids", [])
            min_seen = rule.get("min_items_seen", 0)
            # Never self-gate the vocabulary_checkpoint step on its own score!
            min_score = 0 if step.get("type") == "vocabulary_checkpoint" else rule.get("checkpoint_min_score", 0)

            reqs_ok = all(r in completed for r in reqs)
            seen_ok = seen_total >= min_seen
            score_ok = best_checkpoint >= min_score

            # Fallback for summary/review or steps without explicit unlock_rule:
            # unlock once vocabulary_checkpoint is passed (or previous step completed)
            if not rule:
                cp_step = next((s["step_id"] for s in flow if s.get("type") == "vocabulary_checkpoint"), None)
                if step.get("type") in {"summary", "review"} and cp_step:
                    reqs_ok = cp_step in completed
                else:
                    reqs_ok = flow[idx - 1]["step_id"] in completed

            if reqs_ok and seen_ok and score_ok:
                unlocked.add(sid)
                newly_unlocked.append(sid)
                state = progress.setdefault("step_states", {}).setdefault(
                    sid, {"status": "available", "data": {}, "updated_at": now}
                )
                if state["status"] == "locked":
                    state["status"] = "available"
                    state["updated_at"] = now

        progress["unlocked_step_ids"] = [s["step_id"] for s in flow if s["step_id"] in unlocked]
        return newly_unlocked

    def update_vocabulary_progress(
        self,
        owner_id: str,
        lesson: dict[str, Any],
        vocabulary_id: str,
        event_id: str,
        status: str,
        seen_delta: int = 0,
        listen_delta: int = 0,
        correct_delta: int = 0,
        incorrect_delta: int = 0,
    ) -> dict[str, Any]:
        with self.store.lock_owner(owner_id):
            progress = self.get_or_create_progress(owner_id, lesson)
            if self._is_duplicate_event(owner_id, event_id):
                return {"duplicate": True, "progress": progress, "newly_unlocked": []}

            now = _utc_now()
            vprog = progress.setdefault("vocabulary_progress", {}).setdefault(
                vocabulary_id,
                {
                    "status": "new",
                    "seen_count": 0,
                    "listen_count": 0,
                    "correct_count": 0,
                    "incorrect_count": 0,
                    "last_reviewed_at": None,
                },
            )
            vprog["status"] = status
            vprog["seen_count"] += max(0, seen_delta)
            vprog["listen_count"] += max(0, listen_delta)
            vprog["correct_count"] += max(0, correct_delta)
            vprog["incorrect_count"] += max(0, incorrect_delta)
            vprog["last_reviewed_at"] = now

            if progress["status"] == "not_started":
                progress["status"] = "in_progress"
                progress["started_at"] = progress["started_at"] or now

            # Mark vocabulary_preview completed once all required items have been seen
            required_ids = [
                item["vocabulary_id"]
                for item in lesson.get("vocabulary_set", [])
                if item.get("is_required", True)
            ]
            all_seen = all(
                progress["vocabulary_progress"].get(vid, {}).get("seen_count", 0) > 0
                for vid in required_ids
            )
            first_step_id = lesson["learning_flow"][0]["step_id"]
            if all_seen and first_step_id not in progress["completed_step_ids"]:
                progress["completed_step_ids"].append(first_step_id)
                progress["step_states"][first_step_id]["status"] = "completed"
                progress["step_states"][first_step_id]["updated_at"] = now

            newly_unlocked = self._recompute_unlocks(lesson, progress)
            progress["sync_version"] += 1
            progress["updated_at"] = now

            self.store.write_json_atomic(
                self._progress_path(owner_id, lesson["lesson_id"], lesson["version"]),
                progress,
            )
            self._mark_event_processed(owner_id, event_id)
            return {"duplicate": False, "progress": progress, "newly_unlocked": newly_unlocked}

    def grade_vocabulary_checkpoint(
        self,
        owner_id: str,
        lesson: dict[str, Any],
        event_id: str,
        answers: list[dict[str, Any]],
    ) -> dict[str, Any]:
        with self.store.lock_owner(owner_id):
            progress = self.get_or_create_progress(owner_id, lesson)
            if self._is_duplicate_event(owner_id, event_id):
                return {"duplicate": True, "checkpoint": progress["vocabulary_checkpoints"][-1] if progress["vocabulary_checkpoints"] else None, "newly_unlocked": []}

            checkpoint_step = next(
                (s for s in lesson.get("learning_flow", []) if s.get("type") == "vocabulary_checkpoint"),
                None,
            )
            if checkpoint_step is None:
                raise ValueError("Lesson does not define a vocabulary_checkpoint step.")

            payload = checkpoint_step.get("payload") or {}
            questions = payload.get("questions", [])
            pass_score = float(payload.get("pass_score", 80))
            answer_map = {a.get("question_id"): a.get("answer") for a in answers}

            results: list[dict[str, Any]] = []
            correct_total = 0
            for q in questions:
                qid = q["question_id"]
                expected = q["correct_answer"]
                submitted = answer_map.get(qid)
                is_correct = False
                if isinstance(expected, dict) and isinstance(submitted, dict):
                    is_correct = {
                        _normalize_text(k): _normalize_text(v) for k, v in expected.items()
                    } == {
                        _normalize_text(k): _normalize_text(v) for k, v in submitted.items()
                    }
                else:
                    is_correct = _normalize_text(submitted) == _normalize_text(expected)
                if is_correct:
                    correct_total += 1
                results.append(
                    {
                        "question_id": qid,
                        "correct": is_correct,
                        "explanation_vi": q.get("explanation_vi", ""),
                    }
                )

            score = round((correct_total / len(questions)) * 100, 2) if questions else 0.0
            passed = score >= pass_score
            now = _utc_now()
            attempt_no = len(progress.get("vocabulary_checkpoints", [])) + 1
            record = {
                "attempt_no": attempt_no,
                "event_id": event_id,
                "score": score,
                "passed": passed,
                "verified_by": "server",
                "answers": answers,
                "results": results,
                "completed_at": now,
            }
            progress.setdefault("vocabulary_checkpoints", []).append(record)
            cp_sid = checkpoint_step["step_id"]
            if passed:
                if cp_sid not in progress["completed_step_ids"]:
                    progress["completed_step_ids"].append(cp_sid)
                progress["step_states"][cp_sid]["status"] = "completed"
            else:
                progress["step_states"][cp_sid]["status"] = "in_progress"
            progress["step_states"][cp_sid]["updated_at"] = now
            progress["status"] = "in_progress"
            progress["started_at"] = progress["started_at"] or now

            newly_unlocked = self._recompute_unlocks(lesson, progress)
            progress["sync_version"] += 1
            progress["updated_at"] = now
            self.store.write_json_atomic(
                self._progress_path(owner_id, lesson["lesson_id"], lesson["version"]),
                progress,
            )
            self._mark_event_processed(owner_id, event_id)
            return {
                "duplicate": False,
                "checkpoint": record,
                "newly_unlocked": newly_unlocked,
                "unlocked_step_ids": progress["unlocked_step_ids"],
            }

    def update_step_progress(
        self,
        owner_id: str,
        lesson: dict[str, Any],
        step_id: str,
        status: str,
        data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        with self.store.lock_owner(owner_id):
            progress = self.get_or_create_progress(owner_id, lesson)
            self._recompute_unlocks(lesson, progress)
            if step_id not in progress["unlocked_step_ids"]:
                raise PermissionError(f"Step '{step_id}' is locked until prerequisites are met.")

            now = _utc_now()
            state = progress["step_states"].setdefault(
                step_id, {"status": "available", "data": {}, "updated_at": now}
            )
            state["status"] = status
            if data is not None:
                state["data"] = data
            state["updated_at"] = now
            progress["current_step_id"] = step_id
            if status == "completed" and step_id not in progress["completed_step_ids"]:
                progress["completed_step_ids"].append(step_id)
            self._recompute_unlocks(lesson, progress)
            progress["sync_version"] += 1
            progress["updated_at"] = now
            self.store.write_json_atomic(
                self._progress_path(owner_id, lesson["lesson_id"], lesson["version"]),
                progress,
            )
            return progress

    def append_events(
        self, owner_id: str, device_id: str, events: list[dict[str, Any]]
    ) -> dict[str, Any]:
        accepted = 0
        duplicates = 0
        with self.store.lock_owner(owner_id):
            for ev in events:
                eid = ev["event_id"]
                if self._is_duplicate_event(owner_id, eid):
                    duplicates += 1
                    continue
                record = {
                    **ev,
                    "owner_id": owner_id,
                    "device_id": device_id,
                    "received_at": _utc_now(),
                }
                self.store.append_jsonl(
                    self._events_path(owner_id, ev.get("occurred_at", _utc_now())),
                    record,
                )
                self._mark_event_processed(owner_id, eid)
                accepted += 1
        return {"accepted": accepted, "duplicates": duplicates}

    def get_snapshot(self, owner_id: str) -> dict[str, Any]:
        safe_owner = sanitize_key(owner_id)
        progress_dir = self.store.resolve_path("users", safe_owner, "progress")
        items: list[dict[str, Any]] = []
        if progress_dir.exists():
            for path in sorted(progress_dir.glob("*.json")):
                data = self.store.read_json(path)
                if data is not None:
                    items.append(data)
        return {"owner_id": owner_id, "lessons": items}
