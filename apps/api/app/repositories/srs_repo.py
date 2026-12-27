"""SM-2 Spaced Repetition System (SRS) repository backed by JSON (Zero SQL)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from app.storage.json_store import JsonFileStore, sanitize_key


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.isoformat()


def _parse_iso(value: str | None) -> datetime:
    if not value:
        return _utc_now()
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def sm2_update(item: dict[str, Any], rating: int, now: datetime | None = None) -> dict[str, Any]:
    """Apply SM-2 scheduling update for rating in [0..5].

    Ratings >= 3 are successful recalls; < 3 reset repetitions and increment lapses.
    """
    if rating < 0 or rating > 5:
        raise ValueError("SM-2 rating must be between 0 and 5.")
    ts = now or _utc_now()
    ease = float(item.get("ease_factor", 2.5))
    reps = int(item.get("repetitions", 0))
    interval = float(item.get("interval_days", 0))
    lapses = int(item.get("lapses", 0))

    if rating < 3:
        reps = 0
        interval = 1.0
        lapses += 1
        state = "relearning"
    else:
        if reps == 0:
            interval = 1.0
        elif reps == 1:
            interval = 6.0
        else:
            interval = round(interval * ease, 2)
        reps += 1
        state = "review"

    # Standard SM-2 ease factor adjustment, floored at 1.30
    ease = round(max(1.3, ease + (0.1 - (5 - rating) * (0.08 + (5 - rating) * 0.02))), 2)

    due_at = ts + timedelta(days=interval)
    return {
        **item,
        "scheduler_version": "sm2-1.0",
        "ease_factor": ease,
        "repetitions": reps,
        "interval_days": interval,
        "lapses": lapses,
        "state": state,
        "due_at": _iso(due_at),
        "last_reviewed_at": _iso(ts),
    }


class SRSRepository:
    def __init__(self, store: JsonFileStore) -> None:
        self.store = store

    def _path(self, owner_id: str):
        safe_owner = sanitize_key(owner_id)
        return self.store.resolve_path("users", safe_owner, "srs", "items.json")

    def _load(self, owner_id: str) -> dict[str, dict[str, Any]]:
        return self.store.read_json(self._path(owner_id), default={})

    def _save(self, owner_id: str, items: dict[str, dict[str, Any]]) -> None:
        self.store.write_json_atomic(self._path(owner_id), items)

    @staticmethod
    def make_key(language_code: str, item_type: str, item_ref: str) -> str:
        return f"{language_code}:{item_type}:{item_ref}"

    def enqueue_items(
        self,
        owner_id: str,
        language_code: str,
        entries: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Add new vocabulary/sentence items to SRS queue without overwriting existing schedule."""
        now_iso = _iso(_utc_now())
        added = 0
        with self.store.lock_owner(owner_id):
            items = self._load(owner_id)
            for entry in entries:
                item_type = entry.get("item_type", "vocabulary")
                item_ref = entry["item_ref"]
                key = self.make_key(language_code, item_type, item_ref)
                if key in items:
                    continue
                items[key] = {
                    "key": key,
                    "language_code": language_code,
                    "item_type": item_type,
                    "item_ref": item_ref,
                    "prompt": entry.get("prompt", item_ref),
                    "pronunciation": entry.get("pronunciation", ""),
                    "answer_vi": entry.get("answer_vi", ""),
                    "scheduler_version": "sm2-1.0",
                    "ease_factor": 2.5,
                    "interval_days": 0.0,
                    "repetitions": 0,
                    "lapses": 0,
                    "state": "new",
                    "due_at": now_iso,
                    "last_reviewed_at": None,
                }
                added += 1
            self._save(owner_id, items)
        return {"added": added, "total": len(items)}

    def list_due(
        self,
        owner_id: str,
        language_code: str | None = None,
        limit: int = 30,
    ) -> list[dict[str, Any]]:
        now = _utc_now()
        with self.store.lock_owner(owner_id):
            items = self._load(owner_id)
        due: list[dict[str, Any]] = []
        for item in items.values():
            if language_code and item.get("language_code") != language_code:
                continue
            if _parse_iso(item.get("due_at")) <= now:
                due.append(item)
        due.sort(key=lambda x: x.get("due_at", ""))
        return due[:limit]

    def submit_review(
        self,
        owner_id: str,
        key: str,
        rating: int,
    ) -> dict[str, Any]:
        with self.store.lock_owner(owner_id):
            items = self._load(owner_id)
            if key not in items:
                raise KeyError(f"SRS item not found: {key}")
            updated = sm2_update(items[key], rating)
            items[key] = updated
            self._save(owner_id, items)
            return updated

    def export_all(self, owner_id: str) -> dict[str, dict[str, Any]]:
        with self.store.lock_owner(owner_id):
            return self._load(owner_id)

    def import_all(self, owner_id: str, incoming: dict[str, dict[str, Any]]) -> int:
        with self.store.lock_owner(owner_id):
            current = self._load(owner_id)
            merged = 0
            for key, item in incoming.items():
                existing = current.get(key)
                if existing is None or str(item.get("last_reviewed_at") or "") > str(
                    existing.get("last_reviewed_at") or ""
                ):
                    current[key] = item
                    merged += 1
            self._save(owner_id, current)
            return merged
