import type { Curriculum, FlowStepState, LanguageCode, LessonDetail, LessonSummary } from "./types";

const OWNER_ID_KEY = "polyglot_owner_id";
let inMemoryToken: string | null = null;
let signedInUserId: string | null = null;

function makeUuid(): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return crypto.randomUUID();
  }
  return `${Date.now().toString(16)}-${Math.random().toString(16).slice(2, 10)}`;
}

export function getAnonymousOwnerId(): string {
  try {
    let id = localStorage.getItem(OWNER_ID_KEY);
    if (!id) {
      id = `anon-${makeUuid()}`;
      localStorage.setItem(OWNER_ID_KEY, id);
    }
    return id;
  } catch {
    return `anon-${makeUuid()}`;
  }
}

export function setAuthSession(token: string | null, userId: string | null) {
  inMemoryToken = token;
  signedInUserId = userId;
}

export interface AuthUser {
  user_id: string;
  email: string;
  display_name: string;
  roles: string[];
}

export interface SrsDueItem {
  key: string;
  language_code: LanguageCode;
  prompt: string;
  pronunciation: string;
  answer_vi: string;
  interval_days: number;
  repetitions: number;
  state: string;
}

async function apiFetch<T>(url: string, init?: RequestInit): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    "X-Owner-Id": signedInUserId ?? getAnonymousOwnerId(),
  };
  if (inMemoryToken) {
    headers.Authorization = `Bearer ${inMemoryToken}`;
  }
  const res = await fetch(url, {
    ...init,
    headers: {
      ...headers,
      ...(init?.headers as Record<string, string> | undefined),
    },
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }
  const body = await res.json();
  return body.data as T;
}

export const api = {
  listCurricula: () => apiFetch<Curriculum[]>("/api/v1/curricula"),
  listLessons: (languageCode: LanguageCode) =>
    apiFetch<LessonSummary[]>(`/api/v1/lessons?language_code=${languageCode}`),
  getLesson: (lessonId: string) => apiFetch<LessonDetail>(`/api/v1/lessons/${lessonId}`),
  getFlow: (lessonId: string) =>
    apiFetch<{ current_step_id: string; steps: FlowStepState[] }>(
      `/api/v1/lessons/${lessonId}/learning-flow`
    ),
  markVocab: (
    vocabularyId: string,
    lessonId: string,
    status: "seen" | "practiced" | "mastered" | "needs_review",
    listenDelta = 0
  ) =>
    apiFetch(`/api/v1/vocabulary/${vocabularyId}/progress`, {
      method: "PUT",
      body: JSON.stringify({
        event_id: crypto.randomUUID(),
        lesson_id: lessonId,
        status,
        seen_delta: 1,
        listen_delta: listenDelta,
      }),
    }),
  submitCheckpoint: (lessonId: string, answers: Array<{ question_id: string; answer: unknown }>) =>
    apiFetch<{
      checkpoint: {
        score: number;
        passed: boolean;
        verified_by: string;
        results: Array<{ question_id: string; correct: boolean; explanation_vi: string }>;
      };
      unlocked_step_ids: string[];
    }>(`/api/v1/lessons/${lessonId}/vocabulary-checkpoints`, {
      method: "POST",
      body: JSON.stringify({
        event_id: crypto.randomUUID(),
        answers,
      }),
    }),
  enqueueSrs: (lessonId: string) =>
    apiFetch<{ added: number; total: number }>("/api/v1/srs/enqueue", {
      method: "POST",
      body: JSON.stringify({ lesson_id: lessonId }),
    }),
  getSrsDue: (languageCode: LanguageCode) =>
    apiFetch<SrsDueItem[]>(`/api/v1/srs/due?language_code=${languageCode}`),
  reviewSrs: (key: string, rating: number) =>
    apiFetch("/api/v1/srs/reviews", {
      method: "POST",
      body: JSON.stringify({ key, rating }),
    }),
  exportBackup: () => apiFetch<Record<string, unknown>>("/api/v1/me/export"),
  importBackup: (bundle: { lessons?: unknown[]; srs_items?: Record<string, unknown> }) =>
    apiFetch<{ lessons_imported: number; srs_imported: number }>("/api/v1/me/import", {
      method: "POST",
      body: JSON.stringify(bundle),
    }),
  register: (email: string, password: string, displayName: string) =>
    apiFetch<{ user: AuthUser; access_token: string }>("/api/v1/auth/register", {
      method: "POST",
      body: JSON.stringify({
        email,
        password,
        display_name: displayName,
        anonymous_owner_id: getAnonymousOwnerId(),
      }),
    }),
  login: (email: string, password: string) =>
    apiFetch<{ user: AuthUser; access_token: string }>("/api/v1/auth/login", {
      method: "POST",
      body: JSON.stringify({
        email,
        password,
        anonymous_owner_id: getAnonymousOwnerId(),
      }),
    }),
  logout: () =>
    apiFetch("/api/v1/auth/logout", {
      method: "POST",
    }),
};
