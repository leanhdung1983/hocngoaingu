#!/usr/bin/env python3
"""Validate all Polyglot Voice Studio lesson JSON files in curricula/."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "contracts" / "lesson.schema.json"
CURRICULA_DIR = ROOT / "curricula"

try:
    from jsonschema import Draft202012Validator
except ImportError:
    Draft202012Validator = None  # type: ignore[assignment]


def semantic_checks(lesson: dict, path: Path) -> list[str]:
    errors: list[str] = []

    # 1. Versioned filename convention: <lesson_id>@<version>.json
    expected_name = f"{lesson.get('lesson_id')}@{lesson.get('version')}.json"
    if path.name != expected_name:
        errors.append(f"Filename '{path.name}' should match '{expected_name}'")

    # 2. Never label JLPT as N6
    if lesson.get("framework") == "JLPT" and str(lesson.get("level", "")).upper() == "N6":
        errors.append("JLPT level must never be 'N6' (use Pre-N5 for internal pre-course).")

    # 3. Unique vocabulary_id within lesson
    vocab_ids: list[str] = []
    for item in lesson.get("vocabulary_set", []):
        vid = item.get("vocabulary_id")
        if vid in vocab_ids:
            errors.append(f"Duplicate vocabulary_id: '{vid}'")
        vocab_ids.append(vid)
    vocab_id_set = set(vocab_ids)

    # 4. learning_flow ordering & vocabulary_preview first
    flow = lesson.get("learning_flow", [])
    if not flow:
        errors.append("learning_flow must not be empty.")
        return errors

    if flow[0].get("type") != "vocabulary_preview" or flow[0].get("order") != 0:
        errors.append("learning_flow[0] must be type='vocabulary_preview' with order=0.")

    seen_step_ids: set[str] = set()
    for idx, step in enumerate(flow):
        sid = step.get("step_id")
        if sid in seen_step_ids:
            errors.append(f"Duplicate step_id: '{sid}'")
        seen_step_ids.add(sid)
        if step.get("order") != idx:
            errors.append(f"Step '{sid}' has order={step.get('order')}, expected {idx}.")

    # 5. Checkpoint references valid step_ids and vocabulary_ids + min 3 question kinds
    for step in flow:
        rule = step.get("unlock_rule") or {}
        for req_id in rule.get("requires_step_ids", []):
            if req_id not in seen_step_ids:
                errors.append(f"Step '{step.get('step_id')}' requires unknown step_id '{req_id}'.")

        if step.get("type") == "vocabulary_checkpoint":
            questions = (step.get("payload") or {}).get("questions", [])
            kinds = {q.get("kind") for q in questions}
            required_kinds = {"listen_choose", "match_pairs", "fill_blank"}
            missing_kinds = required_kinds - kinds
            if missing_kinds:
                errors.append(
                    f"vocabulary_checkpoint missing required question kinds: {sorted(missing_kinds)}"
                )
            for q in questions:
                for qvid in q.get("vocabulary_ids", []):
                    if qvid not in vocab_id_set:
                        errors.append(
                            f"Question '{q.get('question_id')}' references unknown vocabulary_id '{qvid}'."
                        )

    return errors


def main() -> int:
    if not SCHEMA_PATH.exists():
        print(f"ERROR: Schema not found at {SCHEMA_PATH}", file=sys.stderr)
        return 1

    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema) if Draft202012Validator else None
    if validator is None:
        print("WARN: 'jsonschema' package not installed; running semantic checks only.")

    lesson_files = sorted(CURRICULA_DIR.rglob("*.json"))
    if not lesson_files:
        print(f"No lesson files found in {CURRICULA_DIR}")
        return 1

    failed = 0
    for path in lesson_files:
        rel = path.relative_to(ROOT)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"[FAIL] {rel}: Invalid JSON ({exc})")
            failed += 1
            continue

        errs: list[str] = []
        if validator is not None:
            for err in sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path)):
                loc = ".".join(str(p) for p in err.absolute_path) or "<root>"
                errs.append(f"schema[{loc}]: {err.message}")

        errs.extend(semantic_checks(data, path))

        if errs:
            failed += 1
            print(f"[FAIL] {rel}")
            for e in errs:
                print(f"  - {e}")
        else:
            vocab_count = len(data.get("vocabulary_set", []))
            step_count = len(data.get("learning_flow", []))
            print(
                f"[PASS] {rel} | {data.get('language_code')}/{data.get('framework')}-{data.get('level')} "
                f"| vocab={vocab_count} | steps={step_count} | status={data.get('content_review_status')}"
            )

    print(f"\nChecked {len(lesson_files)} lesson file(s): {len(lesson_files) - failed} passed, {failed} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
