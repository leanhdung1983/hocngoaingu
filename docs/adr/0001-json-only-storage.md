# ADR-0001: JSON-Only Storage Strategy (No SQL Database)

**Status:** Proposed (Aligned with user requirement: no SQL)  
**Date:** 2026-12-27

## Context
The project owner explicitly prefers **not** to use SQL / PostgreSQL. At the same time, Polyglot Voice Studio 4.0 must store:
1. Curriculum & immutable versioned lessons (`en`/`zh`/`ja`).
2. Learner profiles, preferences, consents, and device records.
3. Lesson progress, per-word vocabulary mastery, checkpoint attempts, SRS review state, learning events, bookmarks, and notes.

## Decision
Use **JSON-only storage behind abstract Repository interfaces** (`CurriculumRepository`, `UserRepository`, `ProgressRepository`, `SRSRepository`, `EventLogRepository`):

### 1. Static / Versioned Content (`curricula/`)
- Stored as immutable JSON files in Git (`curricula/<lang>/<level>/<lesson_id>@<version>.json`).
- Validated against `contracts/lesson.schema.json` in CI and before publish.
- Served directly and bundled into PWA offline packages.

### 2. Mutable Learner Data (`data/users/<owner_id>/` on Backend + IndexedDB on Client)
```text
data/
  users/
    <owner_id>/
      profile.json                 # user_profile.schema.json
      progress/
        <lesson_id>@<version>.json # progress_store.schema.json
      srs/
        items.json                 # keyed by "<lang>:<item_type>:<item_ref>"
      bookmarks_notes.json
      roleplay_sessions/
        <session_id>.json
      events/
        2026-12.jsonl              # append-only learning events (idempotent by event_id)
  index/
    users_by_email.json            # email -> owner_id lookup
    processed_event_ids.json       # rolling dedup index per owner
  backups/
    snapshots/                     # scheduled tar/zip backups
```

### 3. Safety Guarantees (Mandatory for JSON File Store)
- **Atomic writes:** write to `<file>.tmp.<pid>` → `fsync` → `os.replace()` to prevent corrupted JSON on crash.
- **Concurrency control:** per-`owner_id` lock (`asyncio.Lock` + optional OS file lock) so concurrent requests do not overwrite each other.
- **Append-only JSONL:** `learning_events` are appended line-by-line rather than rewriting a growing array.
- **Idempotency:** dedup `event_id` before applying progress updates.
- **Portable backup:** learners can export/import their own JSON bundle (`GET /api/v1/me/export`).
- **Schema validation:** validate on write using Pydantic models derived from `contracts/*.schema.json`.

### 4. Client Offline Storage (PWA)
- Uses **IndexedDB** (JSON object stores) mirroring the same schema shapes + Service Worker Cache Storage for audio/assets.

## Trade-offs & When to Revisit
| Aspect | JSON File Store (This ADR) | Upgrade Path (Document DB, still No-SQL) |
|---|---|---|
| Setup & Maintenance | Zero DB server, super simple | Requires MongoDB / Firestore / CouchDB |
| Backup & Inspection | Copy folder / Git / human-readable | DB dump / managed snapshots |
| Best Scale | 1–100 concurrent learners, single API instance | Multi-instance, serverless, 1,000+ concurrent users |
| Multi-file Transactions | Not ACID across multiple JSON files | Document/session transactions |
| Cross-user Analytics | Slow full scan; cache aggregates in `analytics_summary.json` | Native aggregation pipeline |

## Consequences
- `database/migrations/*.sql` is retained only as **legacy/optional reference** and is **not required** to run the app.
- The backend **must never** bypass the Repository interfaces to read/write raw files in route handlers, so swapping to a Document DB later (e.g., MongoDB/Firestore) requires changing only the repository adapter.
- Docker Compose no longer needs a PostgreSQL container for MVP.
