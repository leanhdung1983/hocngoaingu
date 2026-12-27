# ADR-0004: Authentication, Session & Content Versioning

**Status:** Proposed  
**Date:** 2026-12-27

## Decision
- **Auth:** short-lived JWT access token kept in memory only; refresh token in `Secure`, `HttpOnly`, `SameSite=Lax` cookie with `X-CSRF-Token` header on refresh/state-changing cookie endpoints. Password hashed with Argon2id (never plaintext).
- **Content versioning:** every published lesson is an immutable JSON file `<lesson_id>@<version>.json`. Edits create a new version (`draft` → `expert_review` → `approved` → `published`).
- **SRS algorithm:** use **SM-2** initially (`ease_factor`, `interval_days`, `repetitions`, `lapses`) inside `srs/items.json` with a `scheduler_version` field so we can migrate individual items to FSRS later without breaking history.
- **Object storage (audio/images):** local filesystem adapter (`data/media/`) in MVP/self-host with checksum verification; S3-compatible adapter optional for production CDN.
