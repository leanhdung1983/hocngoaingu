#!/usr/bin/env python3
"""Import all 19 reference topics from index.html into 57 valid v2.0.0 lesson JSONs (JA, EN, ZH).

Taxonomy rules strictly enforced:
- JA: tier 1 -> Pre-N5 (internal, NEVER N6), tier 2 -> N5, tier 3 -> N4, tier 4 -> N3, tier 5 -> N2, tier 6 -> N1
- EN: tier 1 -> A1, tier 2 -> A2, tier 3 -> B1, tier 4 -> B2, tier 5 -> C1, tier 6 -> C2
- ZH: tier 1 -> HSK1, tier 2 -> HSK2, tier 3 -> HSK3, tier 4 -> HSK4, tier 5 -> HSK5, tier 6 -> HSK6 (HSK 3.0)
All generated lessons remain content_review_status='draft' pending human review.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX_HTML = ROOT / "index.html"
CURRICULA_DIR = ROOT / "curricula"

TIER_MAP = {
    "ja": {
        "locale": "ja-JP",
        "framework": "JLPT",
        "framework_version": "current",
        "levels": {1: ("Pre-N5", True, "jlpt-pre-n5"), 2: ("N5", False, "jlpt-n5"), 3: ("N4", False, "jlpt-n4"), 4: ("N3", False, "jlpt-n3"), 5: ("N2", False, "jlpt-n2"), 6: ("N1", False, "jlpt-n1")},
    },
    "en": {
        "locale": "en-US",
        "framework": "CEFR",
        "framework_version": "2020-companion",
        "levels": {1: ("A1", False, "cefr-a1"), 2: ("A2", False, "cefr-a2"), 3: ("B1", False, "cefr-b1"), 4: ("B2", False, "cefr-b2"), 5: ("C1", False, "cefr-c1"), 6: ("C2", False, "cefr-c2")},
    },
    "zh": {
        "locale": "zh-CN",
        "framework": "HSK",
        "framework_version": "3.0",
        "levels": {1: ("HSK1", False, "hsk3-hsk1"), 2: ("HSK2", False, "hsk3-hsk2"), 3: ("HSK3", False, "hsk3-hsk3"), 4: ("HSK4", False, "hsk3-hsk4"), 5: ("HSK5", False, "hsk3-hsk5"), 6: ("HSK6", False, "hsk3-hsk6")},
    },
}


def extract_lessons_from_html() -> list[dict]:
    if INDEX_HTML.exists():
        html = INDEX_HTML.read_text(encoding="utf-8")
    else:
        git_proc = subprocess.run(
            ["git", "show", "d528664:index.html"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        html = git_proc.stdout
    m = re.search(r"(const LESSONS = \[.*?\n\];)", html, re.S)
    if not m:
        raise RuntimeError("Could not locate 'const LESSONS = [...];' in index.html")
    js_code = m.group(1) + "\nconsole.log(JSON.stringify(LESSONS));"
    proc = subprocess.run(
        ["node"],
        input=js_code,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return json.loads(proc.stdout)


def build_pronunciation(lang: str, read: str, note: str) -> dict:
    if lang == "en":
        return {"ipa": read, "notes": note}
    if lang == "zh":
        return {"pinyin": read, "notes": note}
    return {"romaji": read, "notes": note}


def convert_lesson(raw: dict, lang: str) -> tuple[Path, dict]:
    cfg = TIER_MAP[lang]
    tier = int(raw["tier"])
    level, is_internal, folder = cfg["levels"][tier]
    raw_id = raw["id"].replace("_", "-")
    lesson_id = f"{lang}-{level.lower()}-{raw_id}"
    version = "1.0.0"

    pron_note = raw.get("plan", {}).get("pronunciation", {}).get(lang, "")
    ex_key = "exJa" if lang == "ja" else "exEn" if lang == "en" else "exZh"

    vocab_set = []
    for idx, w in enumerate(raw["words"], start=1):
        term, read = w[lang]
        ex_text = w.get(ex_key) or term
        vocab_set.append(
            {
                "vocabulary_id": f"{lesson_id}-v{idx:02d}",
                "term": term,
                "meaning_vi": w["vi"],
                "is_required": True,
                "pronunciation": build_pronunciation(lang, read, pron_note if idx == 1 else ""),
                "examples": [
                    {
                        "text": ex_text,
                        "translation_vi": f"Ví dụ với '{w['vi']}'",
                    }
                ],
                "review_status": "draft",
            }
        )

    # Remove empty note strings cleanly
    for v in vocab_set:
        if not v["pronunciation"].get("notes"):
            v["pronunciation"].pop("notes", None)

    # Build 3 required checkpoint question kinds (listen_choose, match_pairs, fill_blank)
    v0 = vocab_set[0]
    v1 = vocab_set[1] if len(vocab_set) > 1 else v0
    v2 = vocab_set[2] if len(vocab_set) > 2 else v0
    v3 = vocab_set[3] if len(vocab_set) > 3 else v0

    # Unique distractors for listen_choose
    opts = [
        {"id": "a", "label": v0["meaning_vi"]},
        {"id": "b", "label": v1["meaning_vi"] if v1["meaning_vi"] != v0["meaning_vi"] else "khác (1)"},
        {"id": "c", "label": v2["meaning_vi"] if v2["meaning_vi"] not in {v0["meaning_vi"], v1["meaning_vi"]} else "khác (2)"},
    ]

    match_items = [v1, v2, v3]
    match_options = [{"id": f"p{i+1}", "label": it["term"]} for i, it in enumerate(match_items)]
    match_answer = {it["term"]: it["meaning_vi"] for it in match_items}

    questions = [
        {
            "question_id": f"{lesson_id}-q1",
            "kind": "listen_choose",
            "prompt": f"Chọn nghĩa đúng của '{v0['term']}'",
            "options": opts,
            "correct_answer": "a",
            "explanation_vi": f"'{v0['term']}' nghĩa là '{v0['meaning_vi']}'.",
            "vocabulary_ids": [v0["vocabulary_id"]],
        },
        {
            "question_id": f"{lesson_id}-q2",
            "kind": "match_pairs",
            "prompt": "Ghép từ với nghĩa tiếng Việt",
            "options": match_options,
            "correct_answer": match_answer,
            "explanation_vi": "Ghi nhớ các từ khóa trọng tâm của bài.",
            "vocabulary_ids": [it["vocabulary_id"] for it in match_items],
        },
        {
            "question_id": f"{lesson_id}-q3",
            "kind": "fill_blank",
            "prompt": f"Gõ lại từ/cụm từ có nghĩa '{v0['meaning_vi']}': ___",
            "correct_answer": v0["term"],
            "explanation_vi": f"Từ đúng là '{v0['term']}'.",
            "vocabulary_ids": [v0["vocabulary_id"]],
        },
    ]

    turns = []
    for idx, d in enumerate(raw["dialogue"], start=1):
        text, read = d[lang]
        turns.append(
            {
                "turn_id": f"t{idx}",
                "speaker": d["role"],
                "text": text,
                "pronunciation": read,
                "translation_vi": d["vi"],
            }
        )

    objectives = raw.get("plan", {}).get("objectives") or [f"Giao tiếp chủ đề: {raw['title'][lang]}"]
    grammar_text = raw.get("grammar", {}).get(lang, "")

    lesson = {
        "lesson_id": lesson_id,
        "version": version,
        "schema_version": "2.0.0",
        "language_code": lang,
        "locale": cfg["locale"],
        "framework": cfg["framework"],
        "framework_version": cfg["framework_version"],
        "level": level,
        "is_internal_level": is_internal,
        "topic": raw["title"][lang],
        "title": raw["title"][lang],
        "estimated_minutes": 25 if tier >= 3 else 18,
        "can_do": objectives,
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
                    "checkpoint_min_score": 80,
                },
                "payload": {
                    "pass_score": 80,
                    "shuffle_seed_supported": True,
                    "questions": questions,
                },
            },
            {
                "step_id": "step-grammar",
                "title": "Ngữ pháp & Phát âm",
                "type": "grammar",
                "order": 2,
                "required_for_unlock": False,
                "unlock_rule": {
                    "requires_step_ids": ["step-vocab-checkpoint"],
                    "checkpoint_min_score": 80,
                },
                "payload": {
                    "points": [
                        {
                            "title": "Ngữ pháp trọng tâm",
                            "pattern": grammar_text,
                            "note_vi": pron_note or "Luyện nghe chậm 0.7x và đọc theo rõ nhịp.",
                        }
                    ]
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
                    "scenario": f"Hội thoại giao tiếp chủ đề: {raw['title'][lang]}",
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
        "content_review_status": "draft",
        "source": [
            {
                "name": "Reference index.html curriculum import (requires human review before publish)",
                "license": "internal-draft",
                "accessed_at": "2026-12-27",
            }
        ],
    }

    out_path = CURRICULA_DIR / lang / folder / f"{lesson_id}@{version}.json"
    return out_path, lesson


def main() -> int:
    raw_lessons = extract_lessons_from_html()
    print(f"Extracted {len(raw_lessons)} reference topics from index.html")
    created = 0
    for raw in raw_lessons:
        for lang in ("ja", "en", "zh"):
            out_path, lesson = convert_lesson(raw, lang)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(lesson, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            created += 1
    print(f"Generated {created} lesson JSON files across ja, en, zh.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
