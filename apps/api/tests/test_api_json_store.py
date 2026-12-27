"""Unit and integration tests for Polyglot Voice Studio JSON-only backend."""

from __future__ import annotations

import sys
import tempfile
import unittest
import uuid
from pathlib import Path

API_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = API_DIR.parents[1]
if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from app.storage.json_store import sanitize_key


class TestJsonOnlyApi(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.data_dir = Path(self._tmp.name)
        cfg = Settings(
            app_env="test",
            data_dir=self.data_dir,
            curricula_dir=REPO_ROOT / "curricula",
            curriculum_seed_path=REPO_ROOT / "database" / "seeds" / "curriculum_seed.json",
            include_draft_lessons=True,
            cors_origins=("http://localhost:5173",),
        )
        self.client = TestClient(create_app(cfg))
        self.headers = {"X-Owner-Id": "learner-test-01"}

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_sanitize_key_blocks_traversal(self) -> None:
        with self.assertRaises(ValueError):
            sanitize_key("../secret")
        with self.assertRaises(ValueError):
            sanitize_key("a/b")
        self.assertEqual(sanitize_key("en-a1-shopping-01@1.0.0"), "en-a1-shopping-01@1.0.0")

    def test_health_and_curricula_taxonomy(self) -> None:
        r = self.client.get("/api/v1/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["data"]["storage"], "json-only")

        curricula = self.client.get("/api/v1/curricula").json()["data"]
        codes = {c["language_code"]: c["code"] for c in curricula}
        self.assertEqual(codes, {"en": "CEFR", "zh": "HSK", "ja": "JLPT"})

        zh_levels = [l["code"] for l in self.client.get("/api/v1/curricula/zh/levels").json()["data"]]
        self.assertIn("Pre-HSK1", zh_levels)
        self.assertIn("HSK7", zh_levels)
        self.assertIn("HSK9", zh_levels)

        ja_levels = [l["code"] for l in self.client.get("/api/v1/curricula/ja/levels").json()["data"]]
        self.assertIn("Pre-N5", ja_levels)
        self.assertNotIn("N6", ja_levels)

    def test_draft_lessons_hidden_in_production_mode(self) -> None:
        temp_curricula = self.data_dir / "temp_curricula"
        temp_curricula.mkdir(parents=True, exist_ok=True)
        sample_draft = (
            REPO_ROOT / "curricula" / "en" / "cefr-a1" / "en-a1-shopping-01@1.0.0.json"
        ).read_text(encoding="utf-8")
        draft_data = sample_draft.replace('"content_review_status": "published"', '"content_review_status": "draft"')
        (temp_curricula / "draft-lesson@1.0.0.json").write_text(draft_data, encoding="utf-8")

        cfg = Settings(
            app_env="production",
            data_dir=self.data_dir,
            curricula_dir=temp_curricula,
            curriculum_seed_path=REPO_ROOT / "database" / "seeds" / "curriculum_seed.json",
            include_draft_lessons=False,
            cors_origins=(),
        )
        prod_client = TestClient(create_app(cfg))
        r = prod_client.get("/api/v1/lessons")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["data"], [])

    def test_vocabulary_first_unlock_and_checkpoint_grading(self) -> None:
        lesson_id = "en-a1-shopping-01"

        # 1. Initially roleplay is locked -> 403
        flow = self.client.get(f"/api/v1/lessons/{lesson_id}/learning-flow", headers=self.headers).json()["data"]
        self.assertEqual(flow["steps"][0]["type"], "vocabulary_preview")
        self.assertTrue(flow["steps"][0]["unlocked"])
        self.assertFalse(flow["steps"][3]["unlocked"])

        locked_resp = self.client.put(
            f"/api/v1/lessons/{lesson_id}/steps/step-roleplay/progress",
            headers=self.headers,
            json={"status": "in_progress"},
        )
        self.assertEqual(locked_resp.status_code, 403)

        # 2. Mark all 8 vocab items as seen (test idempotency on first item)
        vocab_items = self.client.get(f"/api/v1/lessons/{lesson_id}/vocabulary", headers=self.headers).json()["data"]["items"]
        self.assertEqual(len(vocab_items), 8)
        first_event = str(uuid.uuid4())
        for idx, item in enumerate(vocab_items):
            eid = first_event if idx == 0 else str(uuid.uuid4())
            resp = self.client.put(
                f"/api/v1/vocabulary/{item['vocabulary_id']}/progress",
                headers=self.headers,
                json={"event_id": eid, "lesson_id": lesson_id, "status": "seen", "seen_delta": 1},
            )
            self.assertEqual(resp.status_code, 200)

        dup = self.client.put(
            f"/api/v1/vocabulary/{vocab_items[0]['vocabulary_id']}/progress",
            headers=self.headers,
            json={"event_id": first_event, "lesson_id": lesson_id, "status": "seen", "seen_delta": 1},
        )
        self.assertTrue(dup.json()["data"]["duplicate"])

        # After seeing all vocab, checkpoint MUST be automatically unlocked (before grading!)
        flow_after_vocab = self.client.get(
            f"/api/v1/lessons/{lesson_id}/learning-flow", headers=self.headers
        ).json()["data"]
        cp_step_state = next(s for s in flow_after_vocab["steps"] if s["type"] == "vocabulary_checkpoint")
        self.assertTrue(cp_step_state["unlocked"])

        # 3. Submit correct checkpoint answers -> unlocks grammar, roleplay, and summary
        cp_resp = self.client.post(
            f"/api/v1/lessons/{lesson_id}/vocabulary-checkpoints",
            headers=self.headers,
            json={
                "event_id": str(uuid.uuid4()),
                "answers": [
                    {"question_id": "en-q1", "answer": "a"},
                    {
                        "question_id": "en-q2",
                        "answer": {"shirt": "áo sơ mi", "receipt": "hóa đơn", "expensive": "đắt"},
                    },
                    {"question_id": "en-q3", "answer": "try"},
                ],
            },
        )
        self.assertEqual(cp_resp.status_code, 200)
        cp_data = cp_resp.json()["data"]
        self.assertEqual(cp_data["checkpoint"]["score"], 100.0)
        self.assertTrue(cp_data["checkpoint"]["passed"])
        self.assertEqual(cp_data["checkpoint"]["verified_by"], "server")
        self.assertIn("step-roleplay", cp_data["unlocked_step_ids"])
        self.assertIn("step-summary", cp_data["unlocked_step_ids"])

        # 4. Now roleplay step accepts updates
        ok_resp = self.client.put(
            f"/api/v1/lessons/{lesson_id}/steps/step-roleplay/progress",
            headers=self.headers,
            json={"status": "in_progress"},
        )
        self.assertEqual(ok_resp.status_code, 200)

    def test_jsonl_events_idempotency(self) -> None:
        eid = str(uuid.uuid4())
        payload = {
            "device_id": str(uuid.uuid4()),
            "events": [
                {
                    "event_id": eid,
                    "event_type": "lesson.started",
                    "occurred_at": "2026-12-27T10:00:00Z",
                    "payload": {"lesson_id": "zh-hsk1-ordering-01"},
                }
            ],
        }
        r1 = self.client.post(
            "/api/v1/progress/events",
            headers={**self.headers, "Idempotency-Key": eid},
            json=payload,
        )
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r1.json()["data"], {"accepted": 1, "duplicates": 0})

        r2 = self.client.post(
            "/api/v1/progress/events",
            headers={**self.headers, "Idempotency-Key": eid},
            json=payload,
        )
        self.assertEqual(r2.json()["data"], {"accepted": 0, "duplicates": 1})

    def test_srs_enqueue_review_and_json_export_import(self) -> None:
        # Enqueue zh lesson vocab into SRS
        enq = self.client.post(
            "/api/v1/srs/enqueue",
            headers=self.headers,
            json={"lesson_id": "zh-hsk1-ordering-01"},
        )
        self.assertEqual(enq.status_code, 200)
        self.assertEqual(enq.json()["data"]["added"], 8)

        # Idempotent enqueue
        enq2 = self.client.post(
            "/api/v1/srs/enqueue",
            headers=self.headers,
            json={"lesson_id": "zh-hsk1-ordering-01"},
        )
        self.assertEqual(enq2.json()["data"]["added"], 0)

        due = self.client.get("/api/v1/srs/due?language_code=zh", headers=self.headers).json()["data"]
        self.assertEqual(len(due), 8)
        first_key = due[0]["key"]

        # Good recall (rating=4) schedules +1 day so item leaves due list
        rev = self.client.post(
            "/api/v1/srs/reviews",
            headers=self.headers,
            json={"key": first_key, "rating": 4},
        )
        self.assertEqual(rev.status_code, 200)
        self.assertEqual(rev.json()["data"]["repetitions"], 1)
        self.assertEqual(rev.json()["data"]["interval_days"], 1.0)

        due_after = self.client.get("/api/v1/srs/due?language_code=zh", headers=self.headers).json()["data"]
        self.assertEqual(len(due_after), 7)

        # Export bundle and import into a second user
        exported = self.client.get("/api/v1/me/export", headers=self.headers).json()["data"]
        self.assertEqual(len(exported["srs_items"]), 8)

        imp = self.client.post(
            "/api/v1/me/import",
            headers={"X-Owner-Id": "learner-restored-02"},
            json={
                "lessons": exported["lessons"],
                "srs_items": exported["srs_items"],
            },
        )
        self.assertEqual(imp.status_code, 200)
        self.assertEqual(imp.json()["data"]["srs_imported"], 8)

    def test_auth_register_login_merge_and_delete(self) -> None:
        # Seed anonymous SRS data first
        anon_id = "anon-merge-01"
        self.client.post(
            "/api/v1/srs/enqueue",
            headers={"X-Owner-Id": anon_id},
            json={"lesson_id": "ja-pre-n5-kana-01"},
        )

        # Register account and merge anonymous data
        reg = self.client.post(
            "/api/v1/auth/register",
            json={
                "email": "learner@example.com",
                "password": "StrongPassword123",
                "display_name": "Minh",
                "anonymous_owner_id": anon_id,
            },
        )
        self.assertEqual(reg.status_code, 201)
        token = reg.json()["data"]["access_token"]
        user_id = reg.json()["data"]["user"]["user_id"]
        self.assertNotIn("password_hash", reg.json()["data"]["user"])

        # Merged SRS should be present on user account
        due = self.client.get(
            "/api/v1/srs/due?language_code=ja",
            headers={"X-Owner-Id": user_id},
        ).json()["data"]
        self.assertEqual(len(due), 6)

        # /me works with bearer token
        me = self.client.get("/api/v1/me", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json()["data"]["email"], "learner@example.com")

        # Login with wrong password fails
        bad = self.client.post(
            "/api/v1/auth/login",
            json={"email": "learner@example.com", "password": "wrongpassword"},
        )
        self.assertEqual(bad.status_code, 401)

        # Delete account removes profile & invalidates token
        deleted = self.client.delete("/api/v1/me", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(deleted.status_code, 200)
        me_after = self.client.get("/api/v1/me", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(me_after.status_code, 401)


if __name__ == "__main__":
    unittest.main(verbosity=2)
