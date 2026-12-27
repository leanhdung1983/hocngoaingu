# Stage 1: Build React + Vite + TypeScript frontend
FROM node:22-alpine AS web-builder
WORKDIR /build/apps/web
COPY apps/web/package*.json ./
RUN npm ci --no-audit --no-fund
COPY apps/web ./
RUN npm run build

# Stage 2: Python FastAPI backend (Zero SQL) serving API + static PWA
FROM python:3.12-slim
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_ENV=production \
    DATA_DIR=/app/data \
    CURRICULA_DIR=/app/curricula \
    CURRICULUM_SEED_PATH=/app/database/seeds/curriculum_seed.json \
    STATIC_DIR=/app/static \
    INCLUDE_DRAFT_LESSONS=true

COPY apps/api/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY apps/api/app /app/app
COPY curricula /app/curricula
COPY database/seeds /app/database/seeds
COPY contracts /app/contracts
COPY --from=web-builder /build/apps/web/dist /app/static

RUN mkdir -p /app/data

EXPOSE 10000
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000}"]
