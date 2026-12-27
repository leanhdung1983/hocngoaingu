#!/usr/bin/env python3
"""Build 18 enriched Japanese JLPT lessons (10 vocab items each) into curricula/ja/."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ja_pack_advanced import LESSONS_ADVANCED
from ja_pack_beginner import LESSONS_BEGINNER
from ja_pack_intermediate import LESSONS_INTERMEDIATE

CURRICULA_JA = ROOT / "curricula" / "ja"


def build_lesson_json(spec: dict, status: str = "draft") -> tuple[Path, dict]:
    lid = spec["lesson_id"]
    vocab_set = []
    for idx, (term, kana, romaji, vi, ex_jp, ex_vi, note) in enumerate(spec["words"], start=1):
        vocab_set.append(
            {
                "vocabulary_id": f"{lid}-v{idx:02d}",
                "term": term,
                "meaning_vi": vi,
                "is_required": True,
                "pronunciation": {
                    "kana": kana,
                    "romaji": romaji,
                    "notes": note,
                },
                "examples": [
                    {
                        "text": ex_jp,
                        "translation_vi": ex_vi,
                    }
                ],
                "review_status": "approved" if status == "published" else "draft",
            }
        )

    v0, v1, v2, v3 = vocab_set[0], vocab_set[1], vocab_set[2], vocab_set[3]
    questions = [
        {
            "question_id": f"{lid}-q1",
            "kind": "listen_choose",
            "prompt": f"Nghe và chọn nghĩa đúng của '{v0['term']}'",
            "options": [
                {"id": "a", "label": v0["meaning_vi"]},
                {"id": "b", "label": v1["meaning_vi"]},
                {"id": "c", "label": v2["meaning_vi"]},
            ],
            "correct_answer": "a",
            "explanation_vi": f"'{v0['term']}' ({v0['pronunciation']['kana']}) nghĩa là '{v0['meaning_vi']}'.",
            "vocabulary_ids": [v0["vocabulary_id"]],
        },
        {
            "question_id": f"{lid}-q2",
            "kind": "match_pairs",
            "prompt": "Ghép từ tiếng Nhật với nghĩa tiếng Việt",
            "options": [
                {"id": "p1", "label": v1["term"]},
                {"id": "p2", "label": v2["term"]},
                {"id": "p3", "label": v3["term"]},
            ],
            "correct_answer": {
                v1["term"]: v1["meaning_vi"],
                v2["term"]: v2["meaning_vi"],
                v3["term"]: v3["meaning_vi"],
            },
            "explanation_vi": "Ôn kỹ cách đọc kana và nghĩa ngữ cảnh của nhóm từ trọng tâm.",
            "vocabulary_ids": [v1["vocabulary_id"], v2["vocabulary_id"], v3["vocabulary_id"]],
        },
        {
            "question_id": f"{lid}-q3",
            "kind": "fill_blank",
            "prompt": f"Gõ lại từ tiếng Nhật có nghĩa '{v0['meaning_vi']}': ___",
            "correct_answer": v0["term"],
            "explanation_vi": f"Đáp án đúng: '{v0['term']}' ({v0['pronunciation']['kana']}).",
            "vocabulary_ids": [v0["vocabulary_id"]],
        },
    ]

    turns = []
    for idx, (speaker, text, pron, vi) in enumerate(spec["turns"], start=1):
        turns.append(
            {
                "turn_id": f"t{idx}",
                "speaker": speaker,
                "text": text,
                "pronunciation": pron,
                "translation_vi": vi,
            }
        )

    lesson = {
        "lesson_id": lid,
        "version": "1.0.0",
        "schema_version": "2.0.0",
        "language_code": "ja",
        "locale": "ja-JP",
        "framework": "JLPT",
        "framework_version": "current",
        "level": spec["level"],
        "is_internal_level": spec["is_internal_level"],
        "topic": spec["topic"],
        "title": spec["title"],
        "estimated_minutes": spec["estimated_minutes"],
        "can_do": spec["can_do"],
        "skills": ["vocabulary", "listening", "pronunciation", "speaking", "interaction"],
        "vocabulary_set": vocab_set,
        "learning_flow": [
            {
                "step_id": "step-vocab-preview",
                "title": "Học từ vựng",
                "type": "vocabulary_preview",
                "order": 0,
                "required_for_unlock": True,
            },
            {
                "step_id": "step-vocab-checkpoint",
                "title": "Kiểm tra nhanh từ vựng",
                "type": "vocabulary_checkpoint",
                "order": 1,
                "required_for_unlock": True,
                "unlock_rule": {
                    "requires_step_ids": ["step-vocab-preview"],
                    "min_items_seen": len(vocab_set),
                },
                "payload": {
                    "pass_score": 80,
                    "shuffle_seed_supported": True,
                    "questions": questions,
                },
            },
            {
                "step_id": "step-grammar",
                "title": "Ngữ pháp & Lưu ý",
                "type": "grammar",
                "order": 2,
                "required_for_unlock": False,
                "unlock_rule": {
                    "requires_step_ids": ["step-vocab-checkpoint"],
                    "checkpoint_min_score": 80,
                },
                "payload": {
                    "points": [spec["grammar"]],
                },
            },
            {
                "step_id": "step-roleplay",
                "title": "Đóng vai A/B",
                "type": "roleplay",
                "order": 3,
                "required_for_unlock": False,
                "unlock_rule": {
                    "requires_step_ids": ["step-vocab-checkpoint"],
                    "checkpoint_min_score": 80,
                },
                "payload": {
                    "scenario": f"Hội thoại thực tế: {spec['topic']}",
                    "roles": {"A": "Người A", "B": "Người B"},
                    "turns": turns,
                },
            },
            {
                "step_id": "step-summary",
                "title": "Tổng kết & lịch ôn",
                "type": "summary",
                "order": 4,
                "required_for_unlock": False,
            },
        ],
        "content_review_status": status,
        "source": [
            {
                "name": "Polyglot Voice Studio Japanese expansion pack (JLPT reference — not official exam list)",
                "license": "internal-draft",
                "accessed_at": "2026-12-27",
            }
        ],
    }

    out_path = CURRICULA_JA / spec["folder"] / f"{lid}@1.0.0.json"
    return out_path, lesson


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--publish", action="store_true", help="Emit as published after human review")
    args = parser.parse_args()
    status = "published" if args.publish else "draft"

    all_specs = LESSONS_BEGINNER + LESSONS_INTERMEDIATE + LESSONS_ADVANCED
    for spec in all_specs:
        out_path, lesson = build_lesson_json(spec, status=status)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(lesson, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[CREATED] {out_path.relative_to(ROOT)} | {lesson['level']} | vocab={len(lesson['vocabulary_set'])} | status={status}")
    print(f"\nGenerated {len(all_specs)} Japanese lessons ({sum(len(s['words']) for s in all_specs)} total words).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
