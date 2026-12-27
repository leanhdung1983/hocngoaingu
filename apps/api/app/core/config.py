"""Application configuration for Polyglot Voice Studio 4.0 API (JSON-only)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

_CONFIG_PATH = Path(__file__).resolve()
REPO_ROOT = _CONFIG_PATH.parents[4] if len(_CONFIG_PATH.parents) > 4 else _CONFIG_PATH.parents[-1]


def _parse_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    app_env: str
    data_dir: Path
    curricula_dir: Path
    curriculum_seed_path: Path
    include_draft_lessons: bool
    cors_origins: tuple[str, ...]

    @classmethod
    def from_env(cls) -> "Settings":
        app_env = os.getenv("APP_ENV", "development")
        data_dir = Path(os.getenv("DATA_DIR", str(REPO_ROOT / "data")))
        curricula_dir = Path(os.getenv("CURRICULA_DIR", str(REPO_ROOT / "curricula")))
        seed_path = Path(
            os.getenv(
                "CURRICULUM_SEED_PATH",
                str(REPO_ROOT / "database" / "seeds" / "curriculum_seed.json"),
            )
        )
        include_draft = _parse_bool(
            os.getenv("INCLUDE_DRAFT_LESSONS"),
            default=(app_env == "development"),
        )
        raw_origins = os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        )
        origins = tuple(o.strip() for o in raw_origins.split(",") if o.strip())
        return cls(
            app_env=app_env,
            data_dir=data_dir,
            curricula_dir=curricula_dir,
            curriculum_seed_path=seed_path,
            include_draft_lessons=include_draft,
            cors_origins=origins,
        )
