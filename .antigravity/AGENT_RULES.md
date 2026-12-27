# ANTIGRAVITY AGENT RULES — MUST FOLLOW

1. Read `README.md` and all `docs/*.md` before implementation.
2. Do not start by generating the entire app. First create implementation plan, task breakdown, ADRs and a runnable skeleton.
3. Use modular monolith boundaries from `02_SYSTEM_ARCHITECTURE.md`.
4. Keep curriculum content outside UI components. Validate every lesson against `contracts/lesson.schema.json`.
5. Keep EN/CEFR, ZH/HSK, JA/JLPT taxonomies separate. Never invent equivalences.
6. All speech and AI providers must be accessed through backend adapters; no provider API secrets in frontend.
7. Audio upload requires explicit consent and must obey retention policy.
8. Text input fallback is mandatory whenever microphone/STT is unavailable or denied.
9. Do not claim offline capability for cloud STT/AI. Use the matrix in `08_OFFLINE_PWA_SPEC.md`.
10. Roleplay must use a tested state machine; never speak the learner's role automatically.
11. Every schema change needs Alembic migration and tests.
12. Every feature needs loading, empty, error, offline and permission states as applicable.
13. Add tests with each implementation task. Never remove tests to get a green build.
14. AI-generated educational content stays draft until expert review.
15. No pronunciation score unless a language-appropriate, validated assessment provider is configured.
16. Do not log raw audio, access tokens, passwords or full transcripts by default.
17. Use lockfiles and pinned compatible versions; do not use floating `latest` in production.
18. After each milestone update `STATUS.md`, `CHANGELOG.md`, test report and known limitations.
19. If a requirement is ambiguous and materially affects architecture, record it in `OPEN_QUESTIONS.md`; do not silently guess.
20. Demonstrate working behavior with automated tests or reproducible manual steps before declaring done.

21. Every lesson MUST implement Vocabulary-first: vocabulary preview is the first learning step; later core activities are gated by its configurable checkpoint. See `docs/12_REFERENCE_PAGE_GAP_ANALYSIS_AND_VOCAB_FLOW.md`.
22. Implement the reference HTML's useful capabilities (language switch, level filters, lesson progress, vocabulary cards/audio, pronunciation/transcript/translation toggles, roleplay A/B, text fallback, tutor, listening quiz) as production modules; do not copy its heuristic scoring or treat browser speech APIs as universal.
23. Do not call scripted sample dialogue an AI Tutor. AI Tutor requires backend provider integration, guardrails, quota, error handling and clear offline fallback.
24. Never label JLPT as N6. Use N5–N1; Pre-N5 may exist only as an internal pre-course label. Version the selected HSK curriculum explicitly.
25. After completing each design/implementation task and verifying that all relevant checks/tests/builds pass, automatically commit and push the changes to GitHub (`origin main`) without waiting for a separate push request (never force-push or commit secrets/temp `data/`).
