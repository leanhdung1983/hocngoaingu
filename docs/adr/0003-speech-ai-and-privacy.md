# ADR-0003: Speech Providers, AI Tutor Routing & Privacy

**Status:** Proposed  
**Date:** 2026-12-27

## Decision
- All external TTS, STT, and LLM calls go exclusively through backend adapters (`TTSProvider`, `STTProvider`, `LLMProvider`). No API keys in frontend.
- **TTS priority:** pre-recorded lesson audio → backend cached TTS → native browser SpeechSynthesis (with locale notice) → text-only fallback.
- **STT & Pronunciation:** text input fallback is mandatory everywhere. Do **not** display a pronunciation score derived from transcript string similarity. Only expose pronunciation scores when a calibrated, locale-appropriate assessment provider is enabled.
- **Consent:** audio upload requires an explicit `consent_id` recorded in `profile.json`. Raw audio is ephemeral by default and deleted after processing.
- **AI Tutor:** strictly context-bound to the active lesson/level; logs `prompt_version` and token/cost estimate (without raw audio/PII). On provider outage or offline, clearly notify the learner and fall back to scripted roleplay.
