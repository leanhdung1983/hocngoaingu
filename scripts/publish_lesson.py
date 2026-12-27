#!/usr/bin/env python3
"""Promote reviewed lesson JSON files from 'draft' to 'published' (CLI tool).

Usage:
  python scripts/publish_lesson.py --list
  python scripts/publish_lesson.py ja-n5-direction-01
  python scripts/publish_lesson.py --language ja --level N5
  python scripts/publish_lesson.py --all --confirm-reviewed
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CURRICULA_DIR = ROOT / "curricula"


def iter_lessons() -> list[tuple[Path, dict]]:
    results: list[tuple[Path, dict]] = []
    for path in sorted(CURRICULA_DIR.rglob("*.json")):
        results.append((path, json.loads(path.read_text(encoding="utf-8"))))
    return results


def promote_lesson(path: Path, data: dict) -> None:
    now = datetime.now(timezone.utc).isoformat()
    data["content_review_status"] = "published"
    data["published_at"] = now
    for item in data.get("vocabulary_set", []):
        if item.get("review_status") in {None, "draft", "review"}:
            item["review_status"] = "approved"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish reviewed curriculum lessons.")
    parser.add_argument("lesson_ids", nargs="*", help="Specific lesson_id(s) to publish")
    parser.add_argument("--list", action="store_true", help="List all lessons and statuses")
    parser.add_argument("--language", choices=["en", "zh", "ja"], help="Filter by language_code")
    parser.add_argument("--level", help="Filter by level (e.g. N5, HSK1, A1)")
    parser.add_argument("--all", action="store_true", help="Publish all draft lessons")
    parser.add_argument(
        "--confirm-reviewed",
        action="store_true",
        help="Required confirmation flag when publishing with --all",
    )
    args = parser.parse_args()

    lessons = iter_lessons()
    if args.list or (not args.lesson_ids and not args.language and not args.level and not args.all):
        for path, data in lessons:
            print(
                f"{data['lesson_id']:28s} | {data['language_code']}/{data['level']:8s} "
                f"| status={data['content_review_status']:9s} | {path.relative_to(ROOT)}"
            )
        return 0

    if args.all and not args.confirm_reviewed:
        print("ERROR: Use --confirm-reviewed with --all to confirm human review.", file=sys.stderr)
        return 1

    updated = 0
    for path, data in lessons:
        lid = data["lesson_id"]
        match = False
        if args.all:
            match = True
        elif args.lesson_ids and lid in args.lesson_ids:
            match = True
        elif args.language and data["language_code"] == args.language:
            match = (args.level is None) or (data["level"] == args.level)
        elif args.level and not args.language:
            match = data["level"] == args.level

        if match:
            promote_lesson(path, data)
            updated += 1
            print(f"[PUBLISHED] {lid} ({path.relative_to(ROOT)})")

    print(f"\nPromoted {updated} lesson(s) to 'published'. Run scripts/validate_curriculum.py to verify.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
