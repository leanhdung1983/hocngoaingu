export type LanguageCode = "en" | "zh" | "ja";

export interface Curriculum {
  language_code: LanguageCode;
  default_locale: string;
  code: string;
  name: string;
  framework_version: string;
  level_count: number;
}

export interface LessonSummary {
  lesson_id: string;
  version: string;
  language_code: LanguageCode;
  locale: string;
  framework: string;
  framework_version: string;
  level: string;
  topic: string;
  title: string;
  estimated_minutes?: number;
  vocabulary_count: number;
  step_count: number;
  content_review_status: string;
}

export interface VocabItem {
  vocabulary_id: string;
  term: string;
  meaning_vi: string;
  part_of_speech?: string;
  pronunciation?: {
    ipa?: string;
    pinyin?: string;
    tone_pattern?: string;
    kana?: string;
    romaji?: string;
    notes?: string;
  };
  examples: Array<{
    text: string;
    pronunciation?: string;
    translation_vi: string;
  }>;
  usage_notes?: string;
}

export interface QuizQuestion {
  question_id: string;
  kind: "listen_choose" | "match_pairs" | "fill_blank" | "multiple_choice" | "recall" | "dictation";
  prompt: string;
  options?: Array<{ id: string; label: string }>;
  correct_answer: unknown;
  explanation_vi?: string;
}

export interface RoleplayTurn {
  turn_id: string;
  speaker: "A" | "B";
  text: string;
  pronunciation?: string;
  translation_vi: string;
  intent?: string;
  accepted_responses?: string[];
}

export interface LearningStep {
  step_id: string;
  title?: string;
  type: string;
  order: number;
  required_for_unlock: boolean;
  payload?: {
    pass_score?: number;
    questions?: QuizQuestion[];
    points?: Array<{ title: string; pattern: string; note_vi: string }>;
    scenario?: string;
    roles?: { A: string; B: string };
    turns?: RoleplayTurn[];
  };
}

export interface LessonDetail extends LessonSummary {
  can_do: string[];
  vocabulary_set: VocabItem[];
  learning_flow: LearningStep[];
}

export interface FlowStepState {
  step_id: string;
  title?: string;
  type: string;
  order: number;
  required_for_unlock: boolean;
  status: "locked" | "available" | "in_progress" | "completed";
  unlocked: boolean;
}
