import { useEffect, useState, type ChangeEvent } from "react";
import { api, setAuthSession, type AuthUser, type SrsDueItem } from "./api";
import {
  IconBook,
  IconBrand,
  IconCheck,
  IconClock,
  IconDownload,
  IconEye,
  IconLayers,
  IconLock,
  IconMic,
  IconSend,
  IconSparkle,
  IconSwap,
  IconUpload,
  IconUser,
  IconVolume,
} from "./components/Icons";
import type {
  Curriculum,
  FlowStepState,
  LanguageCode,
  LessonDetail,
  LessonSummary,
  VocabItem,
} from "./types";

const LANG_META: Record<LanguageCode, { label: string; short: string; color: string }> = {
  en: { label: "English", short: "CEFR", color: "var(--lang-en)" },
  zh: { label: "中文", short: "HSK 3.0", color: "var(--lang-zh)" },
  ja: { label: "日本語", short: "JLPT", color: "var(--lang-ja)" },
};

type ViewTab = "learn" | "srs" | "account";

function speakText(text: string, locale: string, rate: number) {
  if (!("speechSynthesis" in window)) return false;
  window.speechSynthesis.cancel();
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = locale;
  utter.rate = rate;
  window.speechSynthesis.speak(utter);
  return true;
}

function formatPronunciation(item: VocabItem): string {
  const p = item.pronunciation;
  if (!p) return "";
  return [p.ipa, p.pinyin, p.tone_pattern ? `Thanh ${p.tone_pattern}` : "", p.kana, p.romaji]
    .filter(Boolean)
    .join(" · ");
}

function normalizeSpoken(text: string): string {
  return text
    .toLowerCase()
    .replace(/[.,!?。，！？、〜～"'`\-_]/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

interface SpeechCheckResult {
  status: "ok" | "retry" | "info";
  message: string;
}

interface BrowserSpeechRecognition {
  lang: string;
  interimResults: boolean;
  maxAlternatives: number;
  start: () => void;
  stop: () => void;
  onresult: ((ev: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void) | null;
  onerror: ((ev: { error: string }) => void) | null;
  onend: (() => void) | null;
}

function getSpeechRecognitionCtor(): (new () => BrowserSpeechRecognition) | null {
  const w = window as unknown as {
    SpeechRecognition?: new () => BrowserSpeechRecognition;
    webkitSpeechRecognition?: new () => BrowserSpeechRecognition;
  };
  return w.SpeechRecognition || w.webkitSpeechRecognition || null;
}

export function App() {
  const [view, setView] = useState<ViewTab>("learn");
  const [curricula, setCurricula] = useState<Curriculum[]>([]);
  const [lang, setLang] = useState<LanguageCode>("en");
  const [selectedLevel, setSelectedLevel] = useState<string>("ALL");
  const [lessons, setLessons] = useState<LessonSummary[]>([]);
  const [lesson, setLesson] = useState<LessonDetail | null>(null);
  const [flow, setFlow] = useState<FlowStepState[]>([]);
  const [activeStepId, setActiveStepId] = useState<string>("step-vocab-preview");
  const [seenIds, setSeenIds] = useState<Set<string>>(new Set());
  const [listeningVocabId, setListeningVocabId] = useState<string | null>(null);
  const [speechFeedback, setSpeechFeedback] = useState<Record<string, SpeechCheckResult>>({});
  const [showPron, setShowPron] = useState(true);
  const [showVi, setShowVi] = useState(true);
  const [rate, setRate] = useState(0.9);
  const [learnerRole, setLearnerRole] = useState<"A" | "B">("B");
  const [roleplayInput, setRoleplayInput] = useState("");
  const [roleplayLog, setRoleplayLog] = useState<string[]>([]);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [cpAnswers, setCpAnswers] = useState<Record<string, unknown>>({});
  const [cpResult, setCpResult] = useState<{
    score: number;
    passed: boolean;
    verified_by: string;
    results: Array<{ question_id: string; correct: boolean; explanation_vi: string }>;
  } | null>(null);

  const [srsDue, setSrsDue] = useState<SrsDueItem[]>([]);
  const [srsRevealed, setSrsRevealed] = useState(false);

  const [user, setUser] = useState<AuthUser | null>(null);
  const [authMode, setAuthMode] = useState<"login" | "register">("register");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");

  useEffect(() => {
    api.listCurricula().then(setCurricula).catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    setError(null);
    setStatusMsg(null);
    setSelectedLevel("ALL");
    api
      .listLessons(lang)
      .then((list) => {
        setLessons(list);
        if (list.length > 0) return loadLesson(list[0].lesson_id);
        setLesson(null);
      })
      .catch((e) => setError(e.message));
    if (view === "srs") refreshSrs(lang);
  }, [lang]);

  useEffect(() => {
    if (view === "srs") refreshSrs(lang);
  }, [view]);

  async function loadLesson(lessonId: string) {
    setCpResult(null);
    setCpAnswers({});
    setSeenIds(new Set());
    setSpeechFeedback({});
    setListeningVocabId(null);
    setRoleplayLog([]);
    const [detail, flowData] = await Promise.all([api.getLesson(lessonId), api.getFlow(lessonId)]);
    setLesson(detail);
    setFlow(flowData.steps);
    setActiveStepId(flowData.steps[0]?.step_id ?? "step-vocab-preview");
  }

  function handleSpeakCheck(item: VocabItem) {
    if (!lesson) return;
    const Ctor = getSpeechRecognitionCtor();
    if (!Ctor) {
      setSpeechFeedback((prev) => ({
        ...prev,
        [item.vocabulary_id]: {
          status: "info",
          message:
            "Trình duyệt này chưa hỗ trợ nhận diện giọng nói (SpeechRecognition). Bạn vẫn có thể nghe mẫu và tự luyện nói.",
        },
      }));
      return;
    }

    const recognition = new Ctor();
    recognition.lang = lesson.locale;
    recognition.interimResults = false;
    recognition.maxAlternatives = 3;
    setListeningVocabId(item.vocabulary_id);
    setSpeechFeedback((prev) => ({
      ...prev,
      [item.vocabulary_id]: { status: "info", message: `Đang nghe (${lesson.locale})... hãy nói "${item.term}".` },
    }));

    recognition.onresult = (event) => {
      const candidates: string[] = [];
      for (let i = 0; i < event.results[0].length; i++) {
        candidates.push(event.results[0][i].transcript);
      }
      const heardRaw = candidates[0] || "";
      const targets = [item.term, item.pronunciation?.kana || ""]
        .filter(Boolean)
        .map(normalizeSpoken);
      const matched = candidates.some((c) => {
        const norm = normalizeSpoken(c);
        return targets.some((t) => norm === t || (t.length >= 2 && norm.includes(t)));
      });

      if (matched) {
        setSpeechFeedback((prev) => ({
          ...prev,
          [item.vocabulary_id]: {
            status: "ok",
            message: `Khớp từ nhận diện: "${heardRaw}". (Gợi ý STT trình duyệt, không phải điểm âm vị chứng chỉ.)`,
          },
        }));
        handleMarkSeen(item, true);
      } else {
        setSpeechFeedback((prev) => ({
          ...prev,
          [item.vocabulary_id]: {
            status: "retry",
            message: `Nghe được: "${heardRaw || "(không rõ)"}". Hãy nghe lại mẫu và thử đọc chậm rõ hơn.`,
          },
        }));
      }
    };

    recognition.onerror = (event) => {
      const msg =
        event.error === "not-allowed" || event.error === "service-not-allowed"
          ? "Bạn chưa cấp quyền micro. Vui lòng bật quyền micro hoặc tiếp tục học bằng văn bản."
          : "Không nghe rõ âm thanh. Hãy thử lại ở nơi yên tĩnh hơn.";
      setSpeechFeedback((prev) => ({
        ...prev,
        [item.vocabulary_id]: { status: "info", message: msg },
      }));
      setListeningVocabId(null);
    };

    recognition.onend = () => {
      setListeningVocabId((curr) => (curr === item.vocabulary_id ? null : curr));
    };

    try {
      recognition.start();
    } catch {
      setListeningVocabId(null);
    }
  }

  async function refreshSrs(languageCode: LanguageCode) {
    setSrsRevealed(false);
    try {
      setSrsDue(await api.getSrsDue(languageCode));
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function handleMarkSeen(item: VocabItem, listened = false) {
    if (!lesson) return;
    try {
      await api.markVocab(item.vocabulary_id, lesson.lesson_id, "seen", listened ? 1 : 0);
      const nextSeen = new Set(seenIds).add(item.vocabulary_id);
      setSeenIds(nextSeen);
      const flowData = await api.getFlow(lesson.lesson_id);
      setFlow(flowData.steps);
      if (nextSeen.size >= lesson.vocabulary_set.length) {
        setStatusMsg("Hoàn thành từ vựng! Bước Kiểm tra nhanh từ vựng đã được mở khóa.");
      }
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function handleMarkAllSeen() {
    if (!lesson) return;
    try {
      const remaining = lesson.vocabulary_set.filter((v) => !seenIds.has(v.vocabulary_id));
      for (const item of remaining) {
        await api.markVocab(item.vocabulary_id, lesson.lesson_id, "seen", 0);
      }
      setSeenIds(new Set(lesson.vocabulary_set.map((v) => v.vocabulary_id)));
      const flowData = await api.getFlow(lesson.lesson_id);
      setFlow(flowData.steps);
      const cpStep = flowData.steps.find((s) => s.type === "vocabulary_checkpoint" && s.unlocked);
      if (cpStep) {
        setActiveStepId(cpStep.step_id);
      }
      setStatusMsg("Đã hoàn thành xem từ vựng và tự động mở Kiểm tra nhanh từ vựng!");
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function handleSubmitCheckpoint() {
    if (!lesson) return;
    const step = lesson.learning_flow.find((s) => s.type === "vocabulary_checkpoint");
    const questions = step?.payload?.questions ?? [];
    const formatted = questions.map((q) => ({
      question_id: q.question_id,
      answer: cpAnswers[q.question_id] ?? "",
    }));
    try {
      const res = await api.submitCheckpoint(lesson.lesson_id, formatted);
      setCpResult(res.checkpoint);
      const flowData = await api.getFlow(lesson.lesson_id);
      setFlow(flowData.steps);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function handleEnqueueSrs() {
    if (!lesson) return;
    try {
      const res = await api.enqueueSrs(lesson.lesson_id);
      setStatusMsg(`Đã thêm ${res.added} từ mới vào lịch ôn SM-2 (tổng ${res.total} mục).`);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function handleRateSrs(key: string, rating: number) {
    try {
      await api.reviewSrs(key, rating);
      await refreshSrs(lang);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function handleExportJson() {
    try {
      const bundle = await api.exportBackup();
      const blob = new Blob([JSON.stringify(bundle, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `polyglot-backup-${lang}.json`;
      a.click();
      URL.revokeObjectURL(url);
      setStatusMsg("Đã tải xuống bản sao lưu JSON.");
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function handleImportJson(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const parsed = JSON.parse(await file.text());
      const res = await api.importBackup(parsed);
      setStatusMsg(`Đã khôi phục ${res.lessons_imported} bài học và ${res.srs_imported} mục SRS.`);
      if (lesson) await loadLesson(lesson.lesson_id);
      if (view === "srs") await refreshSrs(lang);
    } catch (err) {
      setError((err as Error).message);
    }
  }

  async function handleAuthSubmit() {
    setError(null);
    try {
      const res =
        authMode === "register"
          ? await api.register(email, password, displayName)
          : await api.login(email, password);
      setAuthSession(res.access_token, res.user.user_id);
      setUser(res.user);
      setPassword("");
      setStatusMsg(`Xin chào ${res.user.display_name}! Tiến trình học ẩn danh đã được gộp vào tài khoản.`);
      if (lesson) await loadLesson(lesson.lesson_id);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function handleLogout() {
    await api.logout().catch(() => {});
    setAuthSession(null, null);
    setUser(null);
    setStatusMsg("Đã đăng xuất — quay về chế độ cục bộ ẩn danh.");
  }

  const activeStep = lesson?.learning_flow.find((s) => s.step_id === activeStepId);
  const currentCurriculum = curricula.find((c) => c.language_code === lang);
  const levelsAvailable = Array.from(new Set(lessons.map((l) => l.level)));
  const filteredLessons =
    selectedLevel === "ALL" ? lessons : lessons.filter((l) => l.level === selectedLevel);
  const totalVocab = lesson?.vocabulary_set.length ?? 0;
  const vocabPercent = totalVocab > 0 ? Math.round((seenIds.size / totalVocab) * 100) : 0;
  const checkpointUnlocked = flow.some((s) => s.type === "vocabulary_checkpoint" && s.unlocked);
  const currentDue = srsDue[0];

  return (
    <div className="app-shell">
      {/* Sticky Header */}
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">
            <IconBrand size={22} />
          </div>
          <div>
            <h1>Polyglot Voice Studio</h1>
            <p className="brand-sub">
              <span>
                {currentCurriculum
                  ? `${currentCurriculum.code} (${currentCurriculum.framework_version})`
                  : "Đang tải chương trình"}
              </span>
              <span>·</span>
              <span>{user ? user.display_name : "Học cục bộ ẩn danh"}</span>
            </p>
          </div>
        </div>

        <div className="lang-switcher" role="tablist" aria-label="Chọn ngôn ngữ học">
          {(["en", "zh", "ja"] as LanguageCode[]).map((code) => (
            <button
              key={code}
              role="tab"
              aria-selected={lang === code}
              className={`lang-pill ${lang === code ? "active" : ""}`}
              onClick={() => setLang(code)}
            >
              <span className="lang-dot" style={{ background: LANG_META[code].color }} />
              <span>{LANG_META[code].label}</span>
            </button>
          ))}
        </div>
      </header>

      {/* Primary Navigation */}
      <nav className="main-nav" aria-label="Điều hướng chính">
        <button className={`nav-tab ${view === "learn" ? "active" : ""}`} onClick={() => setView("learn")}>
          <IconBook size={17} /> Học bài
        </button>
        <button className={`nav-tab ${view === "srs" ? "active" : ""}`} onClick={() => setView("srs")}>
          <IconLayers size={17} /> Ôn tập SRS
        </button>
        <button className={`nav-tab ${view === "account" ? "active" : ""}`} onClick={() => setView("account")}>
          <IconUser size={17} /> Tài khoản & Sao lưu
        </button>
      </nav>

      {error && (
        <div className="alert alert-error" role="alert">
          Lỗi: {error}
        </div>
      )}
      {statusMsg && (
        <div className="alert alert-success" role="status">
          {statusMsg}
        </div>
      )}

      {/* VIEW: LEARN — EMPTY STATE */}
      {view === "learn" && lessons.length === 0 && !error && (
        <section className="card" style={{ textAlign: "center", padding: "36px 22px" }}>
          <h2 className="card-title">Chưa có bài học chính thức nào được xuất bản</h2>
          <p className="muted" style={{ maxWidth: 560, margin: "8px auto 0" }}>
            Máy chủ đang chạy ở chế độ chỉ hiển thị bài đã duyệt (<code>INCLUDE_DRAFT_LESSONS=false</code>), nhưng các bài học trong kho vẫn đang ở trạng thái <code>draft</code>. Hãy chạy <code>python scripts/publish_lesson.py --all --confirm-reviewed</code> rồi đẩy lên GitHub, hoặc tạm đặt <code>INCLUDE_DRAFT_LESSONS=true</code> để xem bản mẫu.
          </p>
        </section>
      )}

      {/* VIEW: LEARN */}
      {view === "learn" && lessons.length > 0 && (
        <>
          <div className="level-filter-bar" role="group" aria-label="Lọc theo cấp độ">
            <button
              className={`level-pill ${selectedLevel === "ALL" ? "active" : ""}`}
              onClick={() => setSelectedLevel("ALL")}
            >
              Tất cả ({lessons.length})
            </button>
            {levelsAvailable.map((lv) => {
              const count = lessons.filter((l) => l.level === lv).length;
              return (
                <button
                  key={lv}
                  className={`level-pill ${selectedLevel === lv ? "active" : ""}`}
                  onClick={() => {
                    setSelectedLevel(lv);
                    const first = lessons.find((l) => l.level === lv);
                    if (first && first.lesson_id !== lesson?.lesson_id) loadLesson(first.lesson_id);
                  }}
                >
                  {lv} ({count})
                </button>
              );
            })}
          </div>

          <div className="learn-layout">
            <aside className="lesson-sidebar" aria-label="Danh sách bài học">
              <div className="sidebar-heading">
                {LANG_META[lang].label} — {filteredLessons.length} bài
              </div>
              {filteredLessons.map((l) => (
                <button
                  key={l.lesson_id}
                  className={`lesson-item ${lesson?.lesson_id === l.lesson_id ? "active" : ""}`}
                  onClick={() => loadLesson(l.lesson_id)}
                >
                  <div className="lesson-item-meta">
                    <span className="badge" style={{ padding: "2px 8px", fontSize: "0.7rem" }}>
                      {l.level}
                    </span>
                    <span>{l.vocabulary_count} từ</span>
                    {l.content_review_status === "published" && (
                      <span className="badge badge-ok" style={{ padding: "2px 7px", fontSize: "0.68rem" }}>
                        Chính thức
                      </span>
                    )}
                  </div>
                  <div className="lesson-item-title">{l.title}</div>
                </button>
              ))}
            </aside>

            <div>
              <section className="card hero-card">
                <div className="hero-top">
                  <div>
                    <h2 className="card-title" style={{ marginBottom: 2 }}>
                      {lesson?.title}
                    </h2>
                    <span className="muted">{lesson?.topic}</span>
                  </div>
                  {lesson && (
                    <div className="meta-badges">
                      <span className="badge">
                        {lesson.framework} {lesson.level}
                      </span>
                      {lesson.estimated_minutes && (
                        <span className="badge">
                          <IconClock size={13} /> {lesson.estimated_minutes} phút
                        </span>
                      )}
                      <span className={`badge ${lesson.content_review_status === "published" ? "badge-ok" : "badge-warn"}`}>
                        {lesson.content_review_status === "published" ? "Chính thức" : "Bản mẫu (draft)"}
                      </span>
                    </div>
                  )}
                </div>

                {lesson && (
                  <ul className="can-do-list">
                    {lesson.can_do.map((c, i) => (
                      <li key={i} className="can-do-chip">
                        <IconSparkle size={14} /> {c}
                      </li>
                    ))}
                  </ul>
                )}

                <div className="progress-wrap">
                  <div className="progress-label">
                    <span>Tiến độ từ vựng bài này</span>
                    <span>
                      {seenIds.size}/{totalVocab} từ ({vocabPercent}%)
                    </span>
                  </div>
                  <div className="progress-track" role="progressbar" aria-valuenow={vocabPercent} aria-valuemin={0} aria-valuemax={100}>
                    <div className="progress-fill" style={{ width: `${vocabPercent}%` }} />
                  </div>
                </div>

                {!checkpointUnlocked && totalVocab > 0 && (
                  <div className="unlock-hint">
                    <span>
                      Cách mở khóa <strong>Kiểm tra nhanh</strong> &amp; <strong>Đóng vai A/B</strong>: xem đủ {seenIds.size}/{totalVocab} từ vựng, rồi đạt ≥ 80% bài kiểm tra.
                    </span>
                    <button className="btn btn-soft" style={{ minHeight: 36, padding: "5px 12px" }} onClick={handleMarkAllSeen}>
                      Đã biết — đánh dấu đã xem tất cả
                    </button>
                  </div>
                )}

                {checkpointUnlocked && activeStep?.type === "vocabulary_preview" && (
                  <div className="unlock-hint" style={{ background: "var(--color-accent-soft)", borderColor: "#86efac", color: "#166534" }}>
                    <span>Đã mở khóa <strong>Kiểm tra nhanh từ vựng</strong>!</span>
                    <button
                      className="btn btn-success"
                      style={{ minHeight: 36, padding: "5px 14px" }}
                      onClick={() => {
                        const cp = flow.find((s) => s.type === "vocabulary_checkpoint");
                        if (cp) setActiveStepId(cp.step_id);
                      }}
                    >
                      Làm Kiểm tra nhanh ngay →
                    </button>
                  </div>
                )}

                <div className="stepper" role="tablist" aria-label="Các bước học">
              {flow.map((st, idx) => {
                const stateClass =
                  activeStepId === st.step_id
                    ? "active"
                    : st.status === "completed"
                      ? "completed"
                      : st.unlocked
                        ? "unlocked"
                        : "";
                return (
                  <button
                    key={st.step_id}
                    className={`step-btn ${stateClass}`}
                    disabled={!st.unlocked}
                    onClick={() => setActiveStepId(st.step_id)}
                    title={st.unlocked ? "" : "Hoàn thành bước trước và checkpoint từ vựng để mở"}
                  >
                    <span className="step-num">
                      {!st.unlocked ? (
                        <IconLock size={11} />
                      ) : st.status === "completed" ? (
                        <IconCheck size={12} />
                      ) : (
                        idx + 1
                      )}
                    </span>
                    <span>{st.title || st.type}</span>
                  </button>
                );
              })}
            </div>

            <div className="controls-bar">
              <label className="switch-label">
                <input type="checkbox" checked={showPron} onChange={(e) => setShowPron(e.target.checked)} />
                Hiện phiên âm
              </label>
              <label className="switch-label">
                <input type="checkbox" checked={showVi} onChange={(e) => setShowVi(e.target.checked)} />
                Hiện nghĩa Việt
              </label>
              <label className="row" style={{ gap: 6 }}>
                <span>Tốc độ nghe</span>
                <select value={rate} onChange={(e) => setRate(Number(e.target.value))}>
                  <option value={0.7}>0.7x (Chậm)</option>
                  <option value={0.9}>0.9x (Vừa)</option>
                  <option value={1.0}>1.0x (Chuẩn)</option>
                </select>
              </label>
            </div>
          </section>

          {/* STEP: VOCABULARY PREVIEW */}
          {lesson && activeStep?.type === "vocabulary_preview" && (
            <section className="card">
              <h2 className="card-title">Học từ vựng trước khi vào hội thoại</h2>
              <p className="section-sub">
                Chạm nút loa để nghe phát âm, bấm <strong>Nói thử</strong> để kiểm tra khớp từ bằng nhận diện giọng nói trình duyệt (không thay thế điểm âm vị chuyên biệt), và đánh dấu đủ {totalVocab} từ để mở checkpoint.
              </p>
              <div className="vocab-grid">
                {lesson.vocabulary_set.map((item) => {
                  const isSeen = seenIds.has(item.vocabulary_id);
                  return (
                    <article key={item.vocabulary_id} className={`vocab-card ${isSeen ? "seen" : ""}`}>
                      <div>
                        <div className="vocab-head">
                          <div className="vocab-term">{item.term}</div>
                          <button
                            className="audio-btn"
                            aria-label={`Nghe phát âm ${item.term}`}
                            onClick={() => {
                              speakText(item.term, lesson.locale, rate);
                              handleMarkSeen(item, true);
                            }}
                          >
                            <IconVolume size={18} />
                          </button>
                        </div>

                        {showPron && <div className="pron-pill">{formatPronunciation(item)}</div>}
                        {showVi && <div className="meaning-vi">{item.meaning_vi}</div>}
                        {item.pronunciation?.notes && (
                          <div className="phonetic-note">{item.pronunciation.notes}</div>
                        )}
                        {item.examples[0] && (
                          <div className="example-box">
                            <div>{item.examples[0].text}</div>
                            {showVi && <div className="ex-vi">{item.examples[0].translation_vi}</div>}
                          </div>
                        )}
                        {speechFeedback[item.vocabulary_id] && (
                          <div className={`speech-feedback ${speechFeedback[item.vocabulary_id].status}`} role="status">
                            {speechFeedback[item.vocabulary_id].message}
                          </div>
                        )}
                      </div>

                      <div className="vocab-footer">
                        <button
                          className={`mic-btn ${listeningVocabId === item.vocabulary_id ? "listening" : ""}`}
                          aria-label={`Luyện nói từ ${item.term}`}
                          disabled={listeningVocabId !== null && listeningVocabId !== item.vocabulary_id}
                          onClick={() => handleSpeakCheck(item)}
                        >
                          <IconMic size={16} />
                          {listeningVocabId === item.vocabulary_id ? "Đang nghe..." : "Nói thử"}
                        </button>
                        <button
                          className={`btn ${isSeen ? "btn-success" : "btn-soft"}`}
                          onClick={() => handleMarkSeen(item, false)}
                        >
                          {isSeen ? (
                            <>
                              <IconCheck size={15} /> Đã xem
                            </>
                          ) : (
                            "Đã xem"
                          )}
                        </button>
                      </div>
                    </article>
                  );
                })}
              </div>
            </section>
          )}

          {/* STEP: CHECKPOINT */}
          {lesson && activeStep?.type === "vocabulary_checkpoint" && (
            <section className="card">
              <h2 className="card-title">Kiểm tra nhanh từ vựng</h2>
              <p className="section-sub">
                Đạt tối thiểu <strong>{activeStep.payload?.pass_score ?? 80}%</strong> để mở khóa ngữ pháp và hội thoại đóng vai A/B.
              </p>

              {(activeStep.payload?.questions ?? []).map((q, idx) => (
                <div key={q.question_id} className="quiz-item">
                  <div className="quiz-prompt">
                    Câu {idx + 1}. {q.prompt}
                  </div>
                  {q.kind === "listen_choose" && q.options && (
                    <div className="row">
                      {q.options.map((opt) => (
                        <button
                          key={opt.id}
                          className={`btn ${cpAnswers[q.question_id] === opt.id ? "btn-primary" : ""}`}
                          onClick={() => setCpAnswers((prev) => ({ ...prev, [q.question_id]: opt.id }))}
                        >
                          {opt.label}
                        </button>
                      ))}
                    </div>
                  )}
                  {q.kind === "fill_blank" && (
                    <input
                      type="text"
                      placeholder="Nhập từ còn thiếu..."
                      value={String(cpAnswers[q.question_id] ?? "")}
                      onChange={(e) => setCpAnswers((prev) => ({ ...prev, [q.question_id]: e.target.value }))}
                    />
                  )}
                  {q.kind === "match_pairs" && q.options && (
                    <div style={{ display: "grid", gap: 8 }}>
                      {q.options.map((opt) => {
                        const currentMap = (cpAnswers[q.question_id] as Record<string, string>) ?? {};
                        const possibleValues = Object.values((q.correct_answer as Record<string, string>) ?? {});
                        return (
                          <div key={opt.id} className="row">
                            <span style={{ minWidth: 110, fontWeight: 700 }}>{opt.label}</span>
                            <select
                              value={currentMap[opt.label] ?? ""}
                              onChange={(e) =>
                                setCpAnswers((prev) => ({
                                  ...prev,
                                  [q.question_id]: { ...currentMap, [opt.label]: e.target.value },
                                }))
                              }
                            >
                              <option value="">-- Chọn nghĩa --</option>
                              {possibleValues.map((val) => (
                                <option key={val} value={val}>
                                  {val}
                                </option>
                              ))}
                            </select>
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              ))}

              <button className="btn btn-primary" onClick={handleSubmitCheckpoint}>
                <IconCheck size={17} /> Nộp bài kiểm tra
              </button>

              {cpResult && (
                <div className={`result-banner ${cpResult.passed ? "" : "fail"}`}>
                  <strong>
                    Điểm: {cpResult.score}% ·{" "}
                    {cpResult.passed ? "Đạt! Đã mở khóa các bước tiếp theo." : "Chưa đạt — hãy xem lại và thử lại."}
                  </strong>
                  <ul style={{ margin: "8px 0 0", paddingLeft: 18 }}>
                    {cpResult.results.map((r) => (
                      <li key={r.question_id}>
                        {r.correct ? "Đúng: " : "Cần xem lại: "}
                        {r.explanation_vi}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </section>
          )}

          {/* STEP: GRAMMAR */}
          {lesson && activeStep?.type === "grammar" && (
            <section className="card">
              <h2 className="card-title">Mẫu câu & Ngữ pháp trọng tâm</h2>
              <p className="section-sub">Lưu ý các điểm người học Việt Nam dễ nhầm lẫn.</p>
              {(activeStep.payload?.points ?? []).map((pt, i) => (
                <div key={i} className="quiz-item">
                  <strong>{pt.title}</strong>
                  <div className="pron-pill" style={{ display: "table", marginTop: 8 }}>
                    {pt.pattern}
                  </div>
                  <p className="muted" style={{ marginBottom: 0 }}>
                    {pt.note_vi}
                  </p>
                </div>
              ))}
            </section>
          )}

          {/* STEP: ROLEPLAY */}
          {lesson && activeStep?.type === "roleplay" && (
            <section className="card">
              <div className="hero-top">
                <div>
                  <h2 className="card-title">Đóng vai A/B</h2>
                  <p className="section-sub" style={{ marginBottom: 0 }}>
                    {activeStep.payload?.scenario}
                  </p>
                </div>
                <button
                  className="btn btn-soft"
                  onClick={() => setLearnerRole((r) => (r === "A" ? "B" : "A"))}
                >
                  <IconSwap size={16} /> Đổi vai (Bạn là vai {learnerRole})
                </button>
              </div>

              <div className="chat-list">
                {(activeStep.payload?.turns ?? []).map((t) => {
                  const isMine = t.speaker === learnerRole;
                  return (
                    <div key={t.turn_id} className={`bubble-row ${isMine ? "mine" : ""}`}>
                      <div className="avatar">{t.speaker}</div>
                      <div className="bubble">
                        <div className="muted" style={{ fontSize: "0.75rem", fontWeight: 700, marginBottom: 4 }}>
                          {isMine ? "Lượt của bạn" : "Hệ thống"}
                        </div>
                        <div className="bubble-text">{t.text}</div>
                        {showPron && t.pronunciation && <div className="pron-pill">{t.pronunciation}</div>}
                        {showVi && (
                          <div className="muted" style={{ marginTop: 6 }}>
                            {t.translation_vi}
                          </div>
                        )}
                        {!isMine && (
                          <div className="row" style={{ marginTop: 10 }}>
                            <button className="btn" onClick={() => speakText(t.text, lesson.locale, rate)}>
                              <IconVolume size={16} /> Nghe lượt này
                            </button>
                          </div>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>

              <div className="composer">
                <input
                  type="text"
                  style={{ flex: 1, minWidth: 220 }}
                  placeholder="Nhập câu trả lời của bạn (text fallback khi không dùng micro)..."
                  value={roleplayInput}
                  onChange={(e) => setRoleplayInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" && roleplayInput.trim()) {
                      setRoleplayLog((prev) => [...prev, roleplayInput.trim()]);
                      setRoleplayInput("");
                    }
                  }}
                />
                <button
                  className="btn btn-primary"
                  onClick={() => {
                    if (!roleplayInput.trim()) return;
                    setRoleplayLog((prev) => [...prev, roleplayInput.trim()]);
                    setRoleplayInput("");
                  }}
                >
                  <IconSend size={16} /> Gửi phản hồi
                </button>
              </div>

              {roleplayLog.length > 0 && (
                <div className="example-box">
                  <strong>Lịch sử phản hồi bạn đã luyện:</strong>
                  <ul style={{ margin: "6px 0 0", paddingLeft: 18 }}>
                    {roleplayLog.map((line, i) => (
                      <li key={i}>{line}</li>
                    ))}
                  </ul>
                </div>
              )}
            </section>
          )}

          {/* STEP: SUMMARY */}
          {lesson && activeStep?.type === "summary" && (
            <section className="card" style={{ textAlign: "center", padding: "34px 22px" }}>
              <h2 className="card-title">Hoàn thành bài học</h2>
              <p className="section-sub">
                Tuyệt vời! Bạn đã đi qua trọn vẹn luồng Vocabulary-first của bài <strong>{lesson.title}</strong>.
              </p>
              <div className="row" style={{ justifyContent: "center" }}>
                <button className="btn btn-success" onClick={handleEnqueueSrs}>
                  <IconLayers size={17} /> Thêm từ vựng vào lịch ôn SRS (SM-2)
                </button>
                <button className="btn btn-primary" onClick={() => setView("srs")}>
                  Đi tới Ôn tập SRS
                </button>
              </div>
            </section>
          )}
            </div>
          </div>
        </>
      )}

      {/* VIEW: SRS */}
      {view === "srs" && (
        <section className="card">
          <div className="hero-top">
            <div>
              <h2 className="card-title">Ôn tập SRS (SM-2) — {LANG_META[lang].label}</h2>
              <p className="section-sub" style={{ marginBottom: 0 }}>
                Hệ thống tự tính lịch nhắc lại theo mức độ ghi nhớ của bạn.
              </p>
            </div>
            <span className="badge badge-warn">Đến hạn: {srsDue.length} mục</span>
          </div>

          {!currentDue ? (
            <div className="srs-card">
              <p className="muted" style={{ margin: 0 }}>
                Chưa có từ nào đến hạn ôn cho ngôn ngữ này. Hãy hoàn thành một bài học và thêm từ vào lịch ôn SRS.
              </p>
              <div className="row" style={{ justifyContent: "center", marginTop: 18 }}>
                <button className="btn btn-primary" onClick={() => setView("learn")}>
                  <IconBook size={17} /> Quay lại học bài
                </button>
              </div>
            </div>
          ) : (
            <div className="srs-card">
              <div className="srs-term">{currentDue.prompt}</div>
              {srsRevealed ? (
                <>
                  {currentDue.pronunciation && (
                    <div className="pron-pill" style={{ marginTop: 14, fontSize: "1.05rem" }}>
                      {currentDue.pronunciation}
                    </div>
                  )}
                  <div className="meaning-vi" style={{ fontSize: "1.3rem", marginTop: 12 }}>
                    {currentDue.answer_vi}
                  </div>
                  <div className="srs-ratings">
                    <button className="btn rate-1" onClick={() => handleRateSrs(currentDue.key, 1)}>
                      Quên (1)
                    </button>
                    <button className="btn rate-3" onClick={() => handleRateSrs(currentDue.key, 3)}>
                      Khó (3)
                    </button>
                    <button className="btn rate-4" onClick={() => handleRateSrs(currentDue.key, 4)}>
                      Nhớ (4)
                    </button>
                    <button className="btn rate-5" onClick={() => handleRateSrs(currentDue.key, 5)}>
                      Rất dễ (5)
                    </button>
                  </div>
                </>
              ) : (
                <div className="row" style={{ justifyContent: "center", marginTop: 24 }}>
                  <button className="btn btn-primary" onClick={() => setSrsRevealed(true)}>
                    <IconEye size={17} /> Hiện phiên âm & nghĩa
                  </button>
                </div>
              )}
            </div>
          )}
        </section>
      )}

      {/* VIEW: ACCOUNT & BACKUP */}
      {view === "account" && (
        <section className="card">
          <h2 className="card-title">Tài khoản & Sao lưu JSON</h2>
          <p className="section-sub">
            Dữ liệu lưu gọn nhẹ dạng JSON (không SQL). Bạn có thể xuất hoặc khôi phục file `.json` bất cứ lúc nào.
          </p>

          <div className="two-col">
            <div className="sub-card">
              <h3 style={{ margin: "0 0 10px", fontSize: "1.02rem" }}>Tài khoản đồng bộ</h3>
              {user ? (
                <>
                  <p style={{ margin: "0 0 12px" }}>
                    Đang đăng nhập: <strong>{user.display_name}</strong> ({user.email})
                  </p>
                  <button className="btn" onClick={handleLogout}>
                    Đăng xuất
                  </button>
                </>
              ) : (
                <>
                  <div className="row" style={{ marginBottom: 12 }}>
                    <button
                      className={`btn ${authMode === "register" ? "btn-primary" : ""}`}
                      onClick={() => setAuthMode("register")}
                    >
                      Đăng ký
                    </button>
                    <button
                      className={`btn ${authMode === "login" ? "btn-primary" : ""}`}
                      onClick={() => setAuthMode("login")}
                    >
                      Đăng nhập
                    </button>
                  </div>
                  <div style={{ display: "grid", gap: 10 }}>
                    {authMode === "register" && (
                      <input
                        type="text"
                        placeholder="Tên hiển thị"
                        value={displayName}
                        onChange={(e) => setDisplayName(e.target.value)}
                      />
                    )}
                    <input
                      type="email"
                      placeholder="Email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                    />
                    <input
                      type="password"
                      placeholder="Mật khẩu (tối thiểu 8 ký tự)"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                    />
                    <button className="btn btn-primary" onClick={handleAuthSubmit}>
                      {authMode === "register" ? "Tạo tài khoản" : "Đăng nhập"}
                    </button>
                  </div>
                  <p className="muted" style={{ marginTop: 10, marginBottom: 0 }}>
                    Tiến trình ẩn danh trên máy sẽ tự động gộp vào tài khoản khi đăng ký/đăng nhập.
                  </p>
                </>
              )}
            </div>

            <div className="sub-card">
              <h3 style={{ margin: "0 0 10px", fontSize: "1.02rem" }}>Sao lưu / Khôi phục ngoại tuyến</h3>
              <p className="muted" style={{ marginTop: 0 }}>
                Đặc biệt hữu ích khi triển khai trên Render Free: tải bản `.json` về máy để giữ vĩnh viễn lịch sử học và SRS.
              </p>
              <div className="row">
                <button className="btn btn-primary" onClick={handleExportJson}>
                  <IconDownload size={17} /> Xuất sao lưu .json
                </button>
                <label className="btn btn-soft" style={{ cursor: "pointer" }}>
                  <IconUpload size={17} /> Nhập sao lưu .json
                  <input
                    type="file"
                    accept="application/json,.json"
                    style={{ display: "none" }}
                    onChange={handleImportJson}
                  />
                </label>
              </div>
            </div>
          </div>
        </section>
      )}
    </div>
  );
}
