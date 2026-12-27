# ADR-0002: Local-First Sync & Anonymous-to-Account Merge

**Status:** Proposed  
**Date:** 2026-12-27

## Context
Learners can start studying immediately without signing in (device-local anonymous mode), study offline, and later sign in across multiple devices.

## Decision
- **Owner key:** local data uses `device_id` when anonymous and `user_id` once signed in.
- **Offline checkpoint verification:** client grades `vocabulary_checkpoint` locally using the lesson JSON package to unlock UX immediately, marking `verified_by: "client_offline"`. When online, the client sends `answers[]` to `POST /api/v1/lessons/{lesson_id}/vocabulary-checkpoints`; the server re-grades and sets `verified_by: "server"`.
- **Event merge:** append-only `learning_events` deduplicated by `event_id`.
- **Progress merge (monotonic):** `unlocked_step_ids` and `completed_step_ids` are unioned; `seen_count`/`listen_count` take max or summed delta by unique `event_id`; `completed_at` keeps earliest valid timestamp.
- **Anonymous → Account merge:** on login/register with `anonymous_device_id`, server merges device progress into the user's JSON directory inside the user's lock, then client clears anonymous store.
- **Shared device logout:** clear account-private IndexedDB stores on logout to protect privacy.
