#!/usr/bin/env python3
"""Build 10 ZH (HSK 3.0) + 7 EN (CEFR) expansion lessons (10 vocab items each)."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from en_pack_expansion import EN_EXPANSION
from zh_pack_expansion import ZH_EXPANSION


def build_json(spec: dict, lang: str, published: bool = True) -> tuple[Path, dict]:
    lid = spec["lesson_id"]
    now = datetime.now(timezone.utc).isoformat()
    is_zh = lang == "zh"

    vocab_set = []
    for idx, row in enumerate(spec["words"], start=1):
        if is_zh:
            term, pinyin, tone, vi, ex_txt, ex_vi, note = row
            pron = {"pinyin": pinyin, "tone_pattern": tone, "notes": note}
        else:
            term, ipa, vi, ex_txt, ex_vi, note = row
            pron = {"ipa": ipa, "notes": note}
        vocab_set.append(
            {
                "vocabulary_id": f"{lid}-v{idx:02d}",
                "term": term,
                "meaning_vi": vi,
                "is_required": True,
                "pronunciation": pron,
                "examples": [{"text": ex_txt, "translation_vi": ex_vi}],
                "review_status": "approved" if published else "draft",
            }
        )

    v0, v1, v2, v3 = vocab_set[0], vocab_set[1], vocab_set[2], vocab_set[3]
    questions = [
        {
            "question_id": f"{lid}-q1",
            "kind": "listen_choose",
            "prompt": f"Chọn nghĩa đúng của '{v0['term']}'",
            "options": [
                {"id": "a", "label": v0["meaning_vi"]},
                {"id": "b", "label": v1["meaning_vi"]},
                {"id": "c", "label": v2["meaning_vi"]},
            ],
            "correct_answer": "a",
            "explanation_vi": f"'{v0['term']}' nghĩa là '{v0['meaning_vi']}'.",
            "vocabulary_ids": [v0["vocabulary_id"]],
        },
        {
            "question_id": f"{lid}-q2",
            "kind": "match_pairs",
            "prompt": "Ghép từ với nghĩa tiếng Việt",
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
            "explanation_vi": "Ôn kỹ từ vựng và nghĩa ngữ cảnh của nhóm từ trọng tâm.",
            "vocabulary_ids": [v1["vocabulary_id"], v2["vocabulary_id"], v3["vocabulary_id"]],
        },
        {
            "question_id": f"{lid}-q3",
            "kind": "fill_blank",
            "prompt": f"Gõ lại từ/cụm từ có nghĩa '{v0['meaning_vi']}': ___",
            "correct_answer": v0["term"],
            "explanation_vi": f"Đáp án đúng: '{v0['term']}'.",
            "vocabulary_ids": [v0["vocabulary_id"]],
        },
    ]

    turns = [
        {
            "turn_id": f"t{idx}",
            "speaker": speaker,
            "text": text,
            "pronunciation": pron,
            "translation_vi": vi,
        }
        for idx, (speaker, text, pron, vi) in enumerate(spec["turns"], start=1)
    ]

    lesson = {
        "lesson_id": lid,
        "version": "1.0.0",
        "schema_version": "2.0.0",
        "language_code": lang,
        "locale": "zh-CN" if is_zh else "en-US",
        "framework": "HSK" if is_zh else "CEFR",
        "framework_version": "3.0" if is_zh else "2020-companion",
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
                "payload": {"points": [spec["grammar"]]},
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
        "content_review_status": "published" if published else "draft",
        "published_at": now if published else None,
        "source": [
            {
                "name": f"Polyglot Voice Studio {lang.upper()} expansion pack (confirmed published)",
                "license": "internal-reviewed",
                "accessed_at": "2026-12-27",
            }
        ],
    }

    out_path = ROOT / "curricula" / lang / spec["folder"] / f"{lid}@1.0.0.json"
    return out_path, lesson


def main() -> int:
    total = 0
    for spec in ZH_EXPANSION:
        out_path, lesson = build_json(spec, "zh", published=True)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(lesson, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[PUBLISHED] {out_path.relative_to(ROOT)} | {lesson['level']} | vocab={len(lesson['vocabulary_set'])}")
        total += 1
    for spec in EN_EXPANSION:
        out_path, lesson = build_json(spec, "en", published=True)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(lesson, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[PUBLISHED] {out_path.relative_to(ROOT)} | {lesson['level']} | vocab={len(lesson['vocabulary_set'])}")
        total += 1
    print(f"\nGenerated and published {total} lessons (+{total * 10} words).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
