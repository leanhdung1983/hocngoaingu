# PROJECT STRUCTURE

```text
polyglot-voice-studio/
├── README.md
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Makefile
├── pyproject.toml
├── package.json
├── pnpm-lock.yaml
├── apps/
│   ├── web/
│   │   ├── public/
│   │   │   ├── manifest.webmanifest
│   │   │   ├── icons/
│   │   │   └── offline.html
│   │   ├── src/
│   │   │   ├── app/                 # router, providers
│   │   │   ├── components/          # shared UI
│   │   │   ├── features/
│   │   │   │   ├── onboarding/
│   │   │   │   ├── dashboard/
│   │   │   │   ├── lesson-player/
│   │   │   │   ├── listening/
│   │   │   │   ├── roleplay/
│   │   │   │   ├── vocabulary/
│   │   │   │   ├── progress/
│   │   │   │   ├── downloads/
│   │   │   │   └── content-studio/
│   │   │   ├── adapters/
│   │   │   │   ├── speech/
│   │   │   │   └── storage/
│   │   │   ├── offline/
│   │   │   ├── api/
│   │   │   ├── styles/
│   │   │   └── main.tsx
│   │   └── tests/
│   └── api/
│       ├── app/
│       │   ├── core/                # config, security, logging
│       │   ├── modules/
│       │   │   ├── identity/
│       │   │   ├── curriculum/
│       │   │   ├── content/
│       │   │   ├── learning/
│       │   │   ├── speech/
│       │   │   ├── conversation/
│       │   │   ├── assessment/
│       │   │   ├── srs/
│       │   │   ├── ai_gateway/
│       │   │   ├── sync/
│       │   │   └── admin/
│       │   ├── db/
│       │   └── main.py
│       └── tests/
├── packages/
│   ├── shared-types/
│   ├── lesson-schema/
│   └── design-tokens/
├── curricula/
│   ├── en/
│   ├── zh/
│   └── ja/
├── database/
│   ├── migrations/
│   └── seeds/
├── contracts/
│   ├── openapi.yaml
│   └── lesson.schema.json
├── docs/
│   ├── adr/
│   ├── runbooks/
│   └── reports/
├── infra/
│   ├── docker/
│   ├── reverse-proxy/
│   └── monitoring/
└── scripts/
    ├── validate_curriculum.py
    ├── import_content.py
    └── backup_restore.sh
```

Quy tắc:
- `apps/web` không chứa curriculum source of truth.
- `curricula/` là nội dung versioned, kiểm tra bằng schema.
- `packages/lesson-schema` là schema dùng chung hoặc codegen types.
- `apps/api` chứa business logic; không đặt logic học tập trong route handler.
- `docs/adr` lưu quyết định kiến trúc.
