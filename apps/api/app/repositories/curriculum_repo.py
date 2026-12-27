"""Read-only JSON repository for curricula and versioned lessons."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class CurriculumRepository:
    def __init__(
        self,
        seed_path: Path,
        curricula_dir: Path,
        include_drafts: bool = False,
    ) -> None:
        self.seed_path = Path(seed_path)
        self.curricula_dir = Path(curricula_dir)
        self.include_drafts = include_drafts

    def _load_seed(self) -> dict[str, Any]:
        return json.loads(self.seed_path.read_text(encoding="utf-8"))

    def list_curricula(self) -> list[dict[str, Any]]:
        seed = self._load_seed()
        versions_by_lang = {
            cv["language_code"]: cv for cv in seed.get("curriculum_versions", [])
        }
        result: list[dict[str, Any]] = []
        for fw in seed.get("frameworks", []):
            cv = versions_by_lang.get(fw["language_code"], {})
            result.append(
                {
                    **fw,
                    "framework_version": cv.get("version"),
                    "level_count": len(cv.get("levels", [])),
                }
            )
        return result

    def list_levels(self, language_code: str) -> list[dict[str, Any]]:
        seed = self._load_seed()
        for cv in seed.get("curriculum_versions", []):
            if cv.get("language_code") == language_code:
                return sorted(cv.get("levels", []), key=lambda x: x.get("sort_order", 0))
        return []

    def _iter_lessons(self) -> list[dict[str, Any]]:
        if not self.curricula_dir.exists():
            return []
        lessons: list[dict[str, Any]] = []
        for path in sorted(self.curricula_dir.rglob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            if not self.include_drafts and data.get("content_review_status") != "published":
                continue
            lessons.append(data)
        return lessons

    def list_lessons(
        self,
        language_code: str | None = None,
        level: str | None = None,
    ) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        for lesson in self._iter_lessons():
            if language_code and lesson.get("language_code") != language_code:
                continue
            if level and lesson.get("level") != level:
                continue
            items.append(
                {
                    "lesson_id": lesson["lesson_id"],
                    "version": lesson["version"],
                    "language_code": lesson["language_code"],
                    "locale": lesson["locale"],
                    "framework": lesson["framework"],
                    "framework_version": lesson["framework_version"],
                    "level": lesson["level"],
                    "topic": lesson["topic"],
                    "title": lesson["title"],
                    "estimated_minutes": lesson.get("estimated_minutes"),
                    "vocabulary_count": len(lesson.get("vocabulary_set", [])),
                    "step_count": len(lesson.get("learning_flow", [])),
                    "content_review_status": lesson.get("content_review_status"),
                }
            )
        return items

    def get_lesson(self, lesson_id: str, version: str | None = None) -> dict[str, Any] | None:
        matches = [
            lesson
            for lesson in self._iter_lessons()
            if lesson.get("lesson_id") == lesson_id
            and (version is None or lesson.get("version") == version)
        ]
        if not matches:
            return None
        matches.sort(key=lambda x: tuple(int(p) for p in x["version"].split(".")), reverse=True)
        return matches[0]
