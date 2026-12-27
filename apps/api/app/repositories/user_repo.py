"""JSON-backed User & Auth repository (Zero SQL, stdlib PBKDF2-SHA256)."""

from __future__ import annotations

import hashlib
import hmac
import secrets
import shutil
import uuid
from datetime import datetime, timezone
from typing import Any

from app.storage.json_store import JsonFileStore, sanitize_key

_PBKDF2_ITERS = 120_000


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _hash_password(password: str, salt: str | None = None) -> str:
    s = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), s.encode("utf-8"), _PBKDF2_ITERS)
    return f"pbkdf2_sha256${_PBKDF2_ITERS}${s}${dk.hex()}"


def _verify_password(password: str, stored_hash: str) -> bool:
    parts = stored_hash.split("$")
    if len(parts) != 4 or parts[0] != "pbkdf2_sha256":
        return False
    iters = int(parts[1])
    salt = parts[2]
    expected_hex = parts[3]
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), iters)
    return hmac.compare_digest(dk.hex(), expected_hex)


class UserRepository:
    def __init__(self, store: JsonFileStore) -> None:
        self.store = store

    def _email_index_path(self):
        return self.store.resolve_path("index", "users_by_email.json")

    def _sessions_path(self):
        return self.store.resolve_path("index", "sessions.json")

    def _profile_path(self, user_id: str):
        return self.store.resolve_path("users", sanitize_key(user_id), "profile.json")

    def _public_profile(self, profile: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in profile.items() if k != "password_hash"}

    def register(self, email: str, password: str, display_name: str) -> tuple[dict[str, Any], str]:
        norm_email = email.strip().lower()
        if not norm_email or "@" not in norm_email:
            raise ValueError("Invalid email address.")
        if len(password) < 8:
            raise ValueError("Password must be at least 8 characters.")

        with self.store.lock_owner("global-auth"):
            email_idx: dict[str, str] = self.store.read_json(self._email_index_path(), default={})
            if norm_email in email_idx:
                raise FileExistsError("Email already registered.")

            user_id = f"usr-{uuid.uuid4().hex[:12]}"
            now = _utc_now()
            profile = {
                "schema_version": "1.0.0",
                "user_id": user_id,
                "email": norm_email,
                "password_hash": _hash_password(password),
                "display_name": display_name.strip() or norm_email.split("@")[0],
                "roles": ["learner"],
                "status": "active",
                "is_anonymous": False,
                "devices": [],
                "languages": [],
                "preferences": {
                    "show_pronunciation": True,
                    "show_translation_vi": True,
                    "playback_rate": 0.9,
                    "theme": "light",
                    "save_audio_history": False,
                },
                "consents": [],
                "created_at": now,
                "updated_at": now,
            }
            self.store.write_json_atomic(self._profile_path(user_id), profile)
            email_idx[norm_email] = user_id
            self.store.write_json_atomic(self._email_index_path(), email_idx)
            token = self._create_session_unlocked(user_id)
            return self._public_profile(profile), token

    def login(self, email: str, password: str) -> tuple[dict[str, Any], str]:
        norm_email = email.strip().lower()
        with self.store.lock_owner("global-auth"):
            email_idx: dict[str, str] = self.store.read_json(self._email_index_path(), default={})
            user_id = email_idx.get(norm_email)
            if not user_id:
                raise PermissionError("Invalid email or password.")
            profile = self.store.read_json(self._profile_path(user_id))
            if not profile or not _verify_password(password, profile.get("password_hash", "")):
                raise PermissionError("Invalid email or password.")
            token = self._create_session_unlocked(user_id)
            return self._public_profile(profile), token

    def _create_session_unlocked(self, user_id: str) -> str:
        sessions: dict[str, dict[str, str]] = self.store.read_json(self._sessions_path(), default={})
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        sessions[token_hash] = {"user_id": user_id, "created_at": _utc_now()}
        self.store.write_json_atomic(self._sessions_path(), sessions)
        return token

    def resolve_token(self, token: str | None) -> str | None:
        if not token:
            return None
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        sessions: dict[str, dict[str, str]] = self.store.read_json(self._sessions_path(), default={})
        entry = sessions.get(token_hash)
        return entry["user_id"] if entry else None

    def revoke_token(self, token: str) -> None:
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        with self.store.lock_owner("global-auth"):
            sessions: dict[str, dict[str, str]] = self.store.read_json(self._sessions_path(), default={})
            if token_hash in sessions:
                del sessions[token_hash]
                self.store.write_json_atomic(self._sessions_path(), sessions)

    def get_profile(self, user_id: str) -> dict[str, Any] | None:
        profile = self.store.read_json(self._profile_path(user_id))
        return self._public_profile(profile) if profile else None

    def delete_account(self, user_id: str) -> bool:
        with self.store.lock_owner("global-auth"):
            profile = self.store.read_json(self._profile_path(user_id))
            if not profile:
                return False
            email = profile.get("email")
            if email:
                email_idx: dict[str, str] = self.store.read_json(self._email_index_path(), default={})
                if email_idx.get(email) == user_id:
                    del email_idx[email]
                    self.store.write_json_atomic(self._email_index_path(), email_idx)
            sessions: dict[str, dict[str, str]] = self.store.read_json(self._sessions_path(), default={})
            sessions = {k: v for k, v in sessions.items() if v.get("user_id") != user_id}
            self.store.write_json_atomic(self._sessions_path(), sessions)
            user_dir = self.store.resolve_path("users", sanitize_key(user_id))
            if user_dir.exists():
                shutil.rmtree(user_dir, ignore_errors=True)
            return True
