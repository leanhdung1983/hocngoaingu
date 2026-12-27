"""FastAPI application for Polyglot Voice Studio 4.0 (JSON-only, Zero SQL)."""

from __future__ import annotations

import uuid
from typing import Any, Literal

from pathlib import Path

from fastapi import FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.core.config import Settings
from app.repositories.curriculum_repo import CurriculumRepository
from app.repositories.progress_repo import ProgressRepository
from app.repositories.srs_repo import SRSRepository
from app.repositories.user_repo import UserRepository
from app.storage.json_store import JsonFileStore, sanitize_key


class VocabProgressRequest(BaseModel):
    event_id: str = Field(..., min_length=1)
    lesson_id: str = Field(..., min_length=1)
    lesson_version: str | None = None
    status: Literal["new", "seen", "practiced", "mastered", "needs_review"]
    seen_delta: int = Field(default=0, ge=0)
    listen_delta: int = Field(default=0, ge=0)
    correct_delta: int = Field(default=0, ge=0)
    incorrect_delta: int = Field(default=0, ge=0)


class CheckpointAnswer(BaseModel):
    question_id: str
    answer: Any


class CheckpointSubmitRequest(BaseModel):
    event_id: str = Field(..., min_length=1)
    lesson_version: str | None = None
    answers: list[CheckpointAnswer]


class StepProgressRequest(BaseModel):
    lesson_version: str | None = None
    status: Literal["available", "in_progress", "completed"]
    data: dict[str, Any] | None = None


class EventItem(BaseModel):
    event_id: str
    event_type: str
    occurred_at: str
    payload: dict[str, Any] = Field(default_factory=dict)


class PushEventsRequest(BaseModel):
    device_id: str
    events: list[EventItem]


class SRSEnqueueRequest(BaseModel):
    lesson_id: str
    lesson_version: str | None = None


class SRSReviewRequest(BaseModel):
    key: str
    rating: int = Field(..., ge=0, le=5)


class ImportBundleRequest(BaseModel):
    lessons: list[dict[str, Any]] = Field(default_factory=list)
    srs_items: dict[str, dict[str, Any]] = Field(default_factory=dict)


class RegisterRequest(BaseModel):
    email: str
    password: str = Field(..., min_length=8)
    display_name: str = ""
    anonymous_owner_id: str | None = None


class LoginRequest(BaseModel):
    email: str
    password: str
    anonymous_owner_id: str | None = None


def create_app(settings: Settings | None = None) -> FastAPI:
    cfg = settings or Settings.from_env()
    store = JsonFileStore(cfg.data_dir)
    curriculum_repo = CurriculumRepository(
        seed_path=cfg.curriculum_seed_path,
        curricula_dir=cfg.curricula_dir,
        include_drafts=cfg.include_draft_lessons,
    )
    progress_repo = ProgressRepository(store)
    srs_repo = SRSRepository(store)
    user_repo = UserRepository(store)

    app = FastAPI(title="Polyglot Voice Studio API", version="2.0.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(cfg.cors_origins),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    def _meta() -> dict[str, str]:
        return {"request_id": str(uuid.uuid4())}

    def _extract_bearer(authorization: str | None) -> str | None:
        if authorization and authorization.lower().startswith("bearer "):
            return authorization[7:].strip()
        return None

    def _resolve_owner(x_owner_id: str | None, authorization: str | None = None) -> str:
        token = _extract_bearer(authorization)
        if token:
            uid = user_repo.resolve_token(token)
            if uid:
                return uid
        return x_owner_id.strip() if x_owner_id and x_owner_id.strip() else "anon-local"

    def _merge_anonymous_into_user(anon_id: str | None, user_id: str) -> None:
        if not anon_id or anon_id == user_id:
            return
        try:
            snap = progress_repo.get_snapshot(anon_id)
            srs_items = srs_repo.export_all(anon_id)
        except ValueError:
            return
        safe_user = sanitize_key(user_id)
        with store.lock_owner(user_id):
            for lesson_prog in snap.get("lessons", []):
                lid = lesson_prog.get("lesson_id")
                ver = lesson_prog.get("lesson_version")
                if not lid or not ver:
                    continue
                target = store.resolve_path(
                    "users", safe_user, "progress", f"{sanitize_key(f'{lid}@{ver}')}.json"
                )
                existing = store.read_json(target)
                if existing is None or int(lesson_prog.get("sync_version", 0)) > int(
                    existing.get("sync_version", 0)
                ):
                    store.write_json_atomic(target, {**lesson_prog, "owner_id": user_id})
        if srs_items:
            srs_repo.import_all(user_id, srs_items)

    @app.get("/api/v1/health")
    def health():
        return {"data": {"status": "ok", "storage": "json-only"}, "meta": _meta()}

    @app.post("/api/v1/auth/register", status_code=201)
    def auth_register(body: RegisterRequest):
        try:
            profile, token = user_repo.register(body.email, body.password, body.display_name)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except FileExistsError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        _merge_anonymous_into_user(body.anonymous_owner_id, profile["user_id"])
        return {"data": {"user": profile, "access_token": token}, "meta": _meta()}

    @app.post("/api/v1/auth/login")
    def auth_login(body: LoginRequest):
        try:
            profile, token = user_repo.login(body.email, body.password)
        except PermissionError as exc:
            raise HTTPException(status_code=401, detail=str(exc)) from exc
        _merge_anonymous_into_user(body.anonymous_owner_id, profile["user_id"])
        return {"data": {"user": profile, "access_token": token}, "meta": _meta()}

    @app.post("/api/v1/auth/logout")
    def auth_logout(authorization: str | None = Header(default=None)):
        token = _extract_bearer(authorization)
        if token:
            user_repo.revoke_token(token)
        return {"data": {"logged_out": True}, "meta": _meta()}

    @app.get("/api/v1/me")
    def get_me(authorization: str | None = Header(default=None)):
        token = _extract_bearer(authorization)
        uid = user_repo.resolve_token(token)
        if not uid:
            raise HTTPException(status_code=401, detail="Authentication required.")
        profile = user_repo.get_profile(uid)
        if not profile:
            raise HTTPException(status_code=404, detail="User not found.")
        return {"data": profile, "meta": _meta()}

    @app.delete("/api/v1/me")
    def delete_me(authorization: str | None = Header(default=None)):
        token = _extract_bearer(authorization)
        uid = user_repo.resolve_token(token)
        if not uid:
            raise HTTPException(status_code=401, detail="Authentication required.")
        user_repo.delete_account(uid)
        return {"data": {"deleted": True}, "meta": _meta()}

    @app.get("/api/v1/curricula")
    def list_curricula():
        return {"data": curriculum_repo.list_curricula(), "meta": _meta()}

    @app.get("/api/v1/curricula/{language_code}/levels")
    def list_levels(language_code: Literal["en", "zh", "ja"]):
        levels = curriculum_repo.list_levels(language_code)
        return {"data": levels, "meta": _meta()}

    @app.get("/api/v1/lessons")
    def list_lessons(
        language_code: Literal["en", "zh", "ja"] | None = Query(default=None),
        level: str | None = Query(default=None),
    ):
        return {
            "data": curriculum_repo.list_lessons(language_code=language_code, level=level),
            "meta": _meta(),
        }

    @app.get("/api/v1/lessons/{lesson_id}")
    def get_lesson(lesson_id: str, version: str | None = Query(default=None)):
        lesson = curriculum_repo.get_lesson(lesson_id, version=version)
        if lesson is None:
            raise HTTPException(status_code=404, detail="Lesson not found.")
        return {"data": lesson, "meta": _meta()}

    @app.get("/api/v1/lessons/{lesson_id}/learning-flow")
    def get_learning_flow(
        lesson_id: str,
        version: str | None = Query(default=None),
        x_owner_id: str | None = Header(default=None),
    ):
        lesson = curriculum_repo.get_lesson(lesson_id, version=version)
        if lesson is None:
            raise HTTPException(status_code=404, detail="Lesson not found.")
        owner_id = _resolve_owner(x_owner_id)
        progress = progress_repo.get_or_create_progress(owner_id, lesson)
        steps = []
        for step in lesson.get("learning_flow", []):
            sid = step["step_id"]
            st = progress.get("step_states", {}).get(sid, {"status": "locked"})
            steps.append(
                {
                    "step_id": sid,
                    "title": step.get("title"),
                    "type": step["type"],
                    "order": step["order"],
                    "required_for_unlock": step["required_for_unlock"],
                    "status": st["status"],
                    "unlocked": sid in progress.get("unlocked_step_ids", []),
                }
            )
        return {
            "data": {
                "lesson_id": lesson_id,
                "lesson_version": lesson["version"],
                "current_step_id": progress["current_step_id"],
                "steps": steps,
            },
            "meta": _meta(),
        }

    @app.get("/api/v1/lessons/{lesson_id}/vocabulary")
    def get_lesson_vocabulary(
        lesson_id: str,
        version: str | None = Query(default=None),
        x_owner_id: str | None = Header(default=None),
    ):
        lesson = curriculum_repo.get_lesson(lesson_id, version=version)
        if lesson is None:
            raise HTTPException(status_code=404, detail="Lesson not found.")
        owner_id = _resolve_owner(x_owner_id)
        progress = progress_repo.get_or_create_progress(owner_id, lesson)
        vmap = progress.get("vocabulary_progress", {})
        items = [{**item, "progress": vmap.get(item["vocabulary_id"])} for item in lesson.get("vocabulary_set", [])]
        return {"data": {"lesson_id": lesson_id, "items": items}, "meta": _meta()}

    @app.put("/api/v1/vocabulary/{vocabulary_id}/progress")
    def update_vocab_progress(
        vocabulary_id: str,
        body: VocabProgressRequest,
        x_owner_id: str | None = Header(default=None),
    ):
        lesson = curriculum_repo.get_lesson(body.lesson_id, version=body.lesson_version)
        if lesson is None:
            raise HTTPException(status_code=404, detail="Lesson not found.")
        valid_ids = {v["vocabulary_id"] for v in lesson.get("vocabulary_set", [])}
        if vocabulary_id not in valid_ids:
            raise HTTPException(status_code=404, detail="Vocabulary item not found in lesson.")
        owner_id = _resolve_owner(x_owner_id)
        result = progress_repo.update_vocabulary_progress(
            owner_id=owner_id,
            lesson=lesson,
            vocabulary_id=vocabulary_id,
            event_id=body.event_id,
            status=body.status,
            seen_delta=body.seen_delta,
            listen_delta=body.listen_delta,
            correct_delta=body.correct_delta,
            incorrect_delta=body.incorrect_delta,
        )
        return {"data": result, "meta": _meta()}

    @app.post("/api/v1/lessons/{lesson_id}/vocabulary-checkpoints")
    def submit_checkpoint(
        lesson_id: str,
        body: CheckpointSubmitRequest,
        x_owner_id: str | None = Header(default=None),
    ):
        lesson = curriculum_repo.get_lesson(lesson_id, version=body.lesson_version)
        if lesson is None:
            raise HTTPException(status_code=404, detail="Lesson not found.")
        owner_id = _resolve_owner(x_owner_id)
        try:
            result = progress_repo.grade_vocabulary_checkpoint(
                owner_id=owner_id,
                lesson=lesson,
                event_id=body.event_id,
                answers=[a.model_dump() for a in body.answers],
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"data": result, "meta": _meta()}

    @app.put("/api/v1/lessons/{lesson_id}/steps/{step_id}/progress")
    def update_step(
        lesson_id: str,
        step_id: str,
        body: StepProgressRequest,
        x_owner_id: str | None = Header(default=None),
    ):
        lesson = curriculum_repo.get_lesson(lesson_id, version=body.lesson_version)
        if lesson is None:
            raise HTTPException(status_code=404, detail="Lesson not found.")
        owner_id = _resolve_owner(x_owner_id)
        try:
            progress = progress_repo.update_step_progress(
                owner_id=owner_id,
                lesson=lesson,
                step_id=step_id,
                status=body.status,
                data=body.data,
            )
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc)) from exc
        return {"data": progress, "meta": _meta()}

    @app.post("/api/v1/progress/events")
    def push_events(
        body: PushEventsRequest,
        idempotency_key: str = Header(..., alias="Idempotency-Key"),
        x_owner_id: str | None = Header(default=None),
    ):
        _ = idempotency_key
        owner_id = _resolve_owner(x_owner_id)
        result = progress_repo.append_events(
            owner_id=owner_id,
            device_id=body.device_id,
            events=[e.model_dump() for e in body.events],
        )
        return {"data": result, "meta": _meta()}

    @app.get("/api/v1/progress/snapshot")
    def get_snapshot(x_owner_id: str | None = Header(default=None)):
        owner_id = _resolve_owner(x_owner_id)
        return {"data": progress_repo.get_snapshot(owner_id), "meta": _meta()}

    @app.post("/api/v1/srs/enqueue")
    def srs_enqueue_lesson(
        body: SRSEnqueueRequest,
        x_owner_id: str | None = Header(default=None),
    ):
        lesson = curriculum_repo.get_lesson(body.lesson_id, version=body.lesson_version)
        if lesson is None:
            raise HTTPException(status_code=404, detail="Lesson not found.")
        owner_id = _resolve_owner(x_owner_id)
        entries = []
        for item in lesson.get("vocabulary_set", []):
            p = item.get("pronunciation") or {}
            pron_str = " · ".join(
                v for v in [p.get("ipa"), p.get("pinyin"), p.get("kana"), p.get("romaji")] if v
            )
            entries.append(
                {
                    "item_type": "vocabulary",
                    "item_ref": item["vocabulary_id"],
                    "prompt": item["term"],
                    "pronunciation": pron_str,
                    "answer_vi": item["meaning_vi"],
                }
            )
        result = srs_repo.enqueue_items(owner_id, lesson["language_code"], entries)
        return {"data": result, "meta": _meta()}

    @app.get("/api/v1/srs/due")
    def srs_due(
        language_code: Literal["en", "zh", "ja"] | None = Query(default=None),
        limit: int = Query(default=30, ge=1, le=200),
        x_owner_id: str | None = Header(default=None),
    ):
        owner_id = _resolve_owner(x_owner_id)
        return {
            "data": srs_repo.list_due(owner_id, language_code=language_code, limit=limit),
            "meta": _meta(),
        }

    @app.post("/api/v1/srs/reviews")
    def srs_review(
        body: SRSReviewRequest,
        x_owner_id: str | None = Header(default=None),
    ):
        owner_id = _resolve_owner(x_owner_id)
        try:
            updated = srs_repo.submit_review(owner_id, body.key, body.rating)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return {"data": updated, "meta": _meta()}

    @app.get("/api/v1/me/export")
    def export_json_bundle(x_owner_id: str | None = Header(default=None)):
        owner_id = _resolve_owner(x_owner_id)
        snapshot = progress_repo.get_snapshot(owner_id)
        srs_items = srs_repo.export_all(owner_id)
        return {
            "data": {
                "schema_version": "1.0.0",
                "owner_id": owner_id,
                "lessons": snapshot["lessons"],
                "srs_items": srs_items,
            },
            "meta": _meta(),
        }

    @app.post("/api/v1/me/import")
    def import_json_bundle(
        body: ImportBundleRequest,
        x_owner_id: str | None = Header(default=None),
    ):
        owner_id = _resolve_owner(x_owner_id)
        safe_owner = sanitize_key(owner_id)
        lessons_imported = 0
        with store.lock_owner(owner_id):
            for lesson_prog in body.lessons:
                lid = lesson_prog.get("lesson_id")
                ver = lesson_prog.get("lesson_version")
                if not lid or not ver:
                    continue
                target = store.resolve_path(
                    "users", safe_owner, "progress", f"{sanitize_key(f'{lid}@{ver}')}.json"
                )
                existing = store.read_json(target)
                if existing is None or int(lesson_prog.get("sync_version", 0)) > int(
                    existing.get("sync_version", 0)
                ):
                    store.write_json_atomic(target, {**lesson_prog, "owner_id": owner_id})
                    lessons_imported += 1
        srs_imported = srs_repo.import_all(owner_id, body.srs_items)
        return {
            "data": {"lessons_imported": lessons_imported, "srs_imported": srs_imported},
            "meta": _meta(),
        }

    # Optional: serve built React/Vite SPA when STATIC_DIR is configured (e.g. Render Docker deploy)
    import os
    static_dir_env = os.getenv("STATIC_DIR")
    if static_dir_env:
        static_root = Path(static_dir_env).resolve()
        if static_root.exists():
            @app.get("/{full_path:path}")
            def serve_spa(full_path: str):
                if full_path.startswith("api/"):
                    raise HTTPException(status_code=404, detail="API endpoint not found.")
                candidate = (static_root / full_path).resolve()
                if full_path and static_root in candidate.parents and candidate.is_file():
                    return FileResponse(candidate)
                # Never return index.html for missing JS/CSS/static assets (prevents blank SPA on stale cache)
                if full_path.startswith("assets/") or Path(full_path).suffix.lower() in {
                    ".js", ".mjs", ".css", ".json", ".webmanifest", ".png", ".jpg", ".svg", ".ico", ".woff2"
                }:
                    raise HTTPException(status_code=404, detail="Static asset not found.")
                return FileResponse(static_root / "index.html")

    return app


app = create_app()
