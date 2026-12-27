"""Crash-safe JSON / JSONL file store (Zero SQL).

Safety guarantees (per ADR-0001):
- Atomic writes: write temp file -> flush -> fsync -> os.replace()
- Per-key locking (threading.RLock) for safe concurrent updates inside one process
- Append-only JSONL event logs
- Path traversal protection for owner/lesson/session identifiers
"""

from __future__ import annotations

import json
import os
import re
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

_SAFE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._@:-]{0,127}$")


def sanitize_key(raw: str) -> str:
    """Validate identifier to prevent directory traversal."""
    if not raw or not _SAFE_ID_RE.match(raw) or ".." in raw:
        raise ValueError(f"Unsafe storage identifier: {raw!r}")
    return raw.replace(":", "_")


class JsonFileStore:
    """Thread-safe atomic JSON and JSONL storage engine."""

    def __init__(self, root_dir: Path) -> None:
        self.root_dir = Path(root_dir).resolve()
        self.root_dir.mkdir(parents=True, exist_ok=True)
        self._locks_guard = threading.Lock()
        self._locks: dict[str, threading.RLock] = {}

    def _get_lock(self, key: str) -> threading.RLock:
        with self._locks_guard:
            lock = self._locks.get(key)
            if lock is None:
                lock = threading.RLock()
                self._locks[key] = lock
            return lock

    @contextmanager
    def lock_owner(self, owner_id: str) -> Iterator[None]:
        safe = sanitize_key(owner_id)
        with self._get_lock(f"owner:{safe}"):
            yield

    def resolve_path(self, *parts: str) -> Path:
        target = self.root_dir.joinpath(*parts).resolve()
        if target != self.root_dir and self.root_dir not in target.parents:
            raise ValueError(f"Path escapes storage root: {parts!r}")
        return target

    def read_json(self, path: Path, default: Any = None) -> Any:
        if not path.exists():
            return default
        text = path.read_text(encoding="utf-8")
        if not text.strip():
            return default
        return json.loads(text)

    def write_json_atomic(self, path: Path, data: Any) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = path.with_name(f".{path.name}.tmp.{os.getpid()}.{threading.get_ident()}")
        payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        try:
            with tmp_path.open("w", encoding="utf-8", newline="\n") as fh:
                fh.write(payload)
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp_path, path)
        finally:
            if tmp_path.exists():
                try:
                    tmp_path.unlink()
                except OSError:
                    pass

    def append_jsonl(self, path: Path, record: dict[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps(record, ensure_ascii=False) + "\n"
        with self._get_lock(f"jsonl:{path}"):
            with path.open("a", encoding="utf-8", newline="\n") as fh:
                fh.write(line)
                fh.flush()
                os.fsync(fh.fileno())

    def read_jsonl(self, path: Path) -> list[dict[str, Any]]:
        if not path.exists():
            return []
        records: list[dict[str, Any]] = []
        with path.open("r", encoding="utf-8") as fh:
            for line in fh:
                stripped = line.strip()
                if stripped:
                    records.append(json.loads(stripped))
        return records
