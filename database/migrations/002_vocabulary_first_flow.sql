-- Vocabulary-first learning flow. Existing lesson JSON remains versioned in lesson_versions.
CREATE TABLE vocabulary_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  vocabulary_id TEXT NOT NULL UNIQUE,
  language_code TEXT NOT NULL,
  term TEXT NOT NULL,
  meaning_vi TEXT NOT NULL,
  part_of_speech TEXT,
  pronunciation_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  examples_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  audio_asset_id UUID REFERENCES lesson_assets(id) ON DELETE SET NULL,
  metadata_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  review_status TEXT NOT NULL DEFAULT 'draft'
    CHECK (review_status IN ('draft','review','approved')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE lesson_vocabulary_items (
  lesson_version_id UUID NOT NULL REFERENCES lesson_versions(id) ON DELETE CASCADE,
  vocabulary_item_id UUID NOT NULL REFERENCES vocabulary_items(id) ON DELETE CASCADE,
  order_index INT NOT NULL DEFAULT 0,
  is_required BOOLEAN NOT NULL DEFAULT true,
  PRIMARY KEY (lesson_version_id, vocabulary_item_id)
);

CREATE TABLE vocabulary_progress (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  device_id UUID NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
  vocabulary_item_id UUID NOT NULL REFERENCES vocabulary_items(id) ON DELETE CASCADE,
  lesson_version_id UUID REFERENCES lesson_versions(id) ON DELETE SET NULL,
  status TEXT NOT NULL DEFAULT 'new'
    CHECK (status IN ('new','seen','practiced','mastered','needs_review')),
  seen_count INT NOT NULL DEFAULT 0,
  listen_count INT NOT NULL DEFAULT 0,
  correct_count INT NOT NULL DEFAULT 0,
  incorrect_count INT NOT NULL DEFAULT 0,
  last_reviewed_at TIMESTAMPTZ,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE(device_id, vocabulary_item_id)
);

CREATE TABLE vocabulary_checkpoints (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  device_id UUID NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
  lesson_version_id UUID NOT NULL REFERENCES lesson_versions(id) ON DELETE CASCADE,
  attempt_no INT NOT NULL,
  score NUMERIC(5,2) NOT NULL CHECK (score BETWEEN 0 AND 100),
  passed BOOLEAN NOT NULL,
  answers_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  completed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE(device_id, lesson_version_id, attempt_no)
);

CREATE TABLE lesson_step_progress (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  device_id UUID NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
  lesson_version_id UUID NOT NULL REFERENCES lesson_versions(id) ON DELETE CASCADE,
  step_id TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'locked'
    CHECK (status IN ('locked','available','in_progress','completed')),
  progress_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE(device_id, lesson_version_id, step_id)
);

CREATE INDEX idx_vocab_progress_due ON vocabulary_progress(device_id, status, updated_at);
CREATE INDEX idx_lesson_vocab_order ON lesson_vocabulary_items(lesson_version_id, order_index);
CREATE INDEX idx_lesson_step_progress ON lesson_step_progress(device_id, lesson_version_id, status);
