import { useEffect, useState, type ChangeEvent } from "react";
import { api, setAuthSession, type AuthUser, type SrsDueItem } from "./api";
import type {
  Curriculum,
  FlowStepState,
  LanguageCode,
  LessonDetail,
  LessonSummary,
  VocabItem,
} from "./types";

const LANG_LABEL: Record<LanguageCode, string> = {
  en: "English (CEFR)",
  zh: "中文 (HSK 3.0)",
  ja: "日本語 (JLPT)",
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
  return [p.ipa, p.pinyin, p.tone_pattern ? `[thanh ${p.tone_pattern}]` : "", p.kana, p.romaji]
    .filter(Boolean)
    .join(" · ");
}

export function App() {
  const [view, setView] = useState<ViewTab>("learn");
  const [curricula, setCurricula] = useState<Curriculum[]>([]);
  const [lang, setLang] = useState<LanguageCode>("en");
  const [lessons, setLessons] = useState<LessonSummary[]>([]);
  const [lesson, setLesson] = useState<LessonDetail | null>(null);
  const [flow, setFlow] = useState<FlowStepState[]>([]);
  const [activeStepId, setActiveStepId] = useState<string>("step-vocab-preview");
  const [seenIds, setSeenIds] = useState<Set<string>>(new Set());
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

  // SRS state
  const [srsDue, setSrsDue] = useState<SrsDueItem[]>([]);
  const [srsRevealed, setSrsRevealed] = useState(false);

  // Auth state (token kept in memory only per ADR-0004)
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
    api
      .listLessons(lang)
      .then((list) => {
        setLessons(list);
        if (list.length > 0) {
          return loadLesson(list[0].lesson_id);
        }
        setLesson(null);
      })
      .catch((e) => setError(e.message));
    if (view === "srs") {
      refreshSrs(lang);
    }
  }, [lang]);

  useEffect(() => {
    if (view === "srs") {
      refreshSrs(lang);
    }
  }, [view]);

  async function loadLesson(lessonId: string) {
    setCpResult(null);
    setCpAnswers({});
    setSeenIds(new Set());
    setRoleplayLog([]);
    const [detail, flowData] = await Promise.all([api.getLesson(lessonId), api.getFlow(lessonId)]);
    setLesson(detail);
    setFlow(flowData.steps);
    setActiveStepId(flowData.steps[0]?.step_id ?? "step-vocab-preview");
  }

  async function refreshSrs(languageCode: LanguageCode) {
    setSrsRevealed(false);
    try {
      const items = await api.getSrsDue(languageCode);
      setSrsDue(items);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function handleMarkSeen(item: VocabItem, listened = false) {
    if (!lesson) return;
    try {
      await api.markVocab(item.vocabulary_id, lesson.lesson_id, "seen", listened ? 1 : 0);
      setSeenIds((prev) => new Set(prev).add(item.vocabulary_id));
      const flowData = await api.getFlow(lesson.lesson_id);
      setFlow(flowData.steps);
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
      setStatusMsg(`Xin chào ${res.user.display_name}! Dữ liệu học cục bộ đã được gộp vào tài khoản JSON.`);
      if (lesson) await loadLesson(lesson.lesson_id);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  async function handleLogout() {
    await api.logout().catch(() => {});
    setAuthSession(null, null);
    setUser(null);
    setStatusMsg("Đã đăng xuất (quay về chế độ cục bộ ẩn danh).");
  }

  const activeStep = lesson?.learning_flow.find((s) => s.step_id === activeStepId);
  const currentCurriculum = curricula.find((c) => c.language_code === lang);
  const currentDue = srsDue[0];

  return (
    <div className="app">
      <header className="header">
        <div className="brand">
          <h1>Polyglot Voice Studio 4.0</h1>
          <p>
            JSON-only (không SQL) · Vocabulary-first ·{" "}
            {currentCurriculum
              ? `${currentCurriculum.code} (${currentCurriculum.framework_version})`
              : "Đang tải..."}
            {user ? ` · ${user.display_name}` : " · Chế độ ẩn danh"}
          </p>
        </div>
        <div className="lang-tabs" role="tablist" aria-label="Chọn ngôn ngữ">
          {(["en", "zh", "ja"] as LanguageCode[]).map((code) => (
            <button
              key={code}
              className={`btn ${lang === code ? "btn-active" : ""}`}
              onClick={() => setLang(code)}
            >
              {LANG_LABEL[code]}
            </button>
          ))}
        </div>
      </header>

      <nav className="row" style={{ marginBottom: 14, marginTop: 0 }}>
        <button className={`btn ${view === "learn" ? "btn-primary" : ""}`} onClick={() => setView("learn")}>
          Học bài
        </button>
        <button className={`btn ${view === "srs" ? "btn-primary" : ""}`} onClick={() => setView("srs")}>
          Ôn tập SRS
        </button>
        <button className={`btn ${view === "account" ? "btn-primary" : ""}`} onClick={() => setView("account")}>
          Tài khoản & Sao lưu JSON
        </button>
      </nav>

      {error && <div className="error-box">Lỗi: {error}</div>}
      {statusMsg && (
        <div className="card" style={{ borderColor: "var(--success)", background: "var(--success-soft)", padding: "10px 14px" }}>
          {statusMsg}
        </div>
      )}

      {view === "learn" && lessons.length > 0 && (
        <>
          <div className="card">
            <div className="row" style={{ justifyContent: "space-between", marginTop: 0 }}>
              <div className="row" style={{ marginTop: 0 }}>
                <select
                  aria-label="Chọn bài học"
                  value={lesson?.lesson_id ?? ""}
                  onChange={(e) => loadLesson(e.target.value)}
                >
                  {lessons.map((l) => (
                    <option key={l.lesson_id} value={l.lesson_id}>
                      [{l.level}] {l.title}
                    </option>
                  ))}
                </select>
                {lesson && (
                  <span className="badge">
                    {lesson.framework} {lesson.level} · {lesson.content_review_status}
                  </span>
                )}
              </div>
              <span className="note">
                Đã xem từ vựng: {seenIds.size}/{lesson?.vocabulary_set.length ?? 0}
              </span>
            </div>

            {lesson && (
              <ul style={{ margin: "8px 0 0", paddingLeft: 18, fontSize: "0.9rem" }}>
                {lesson.can_do.map((c, i) => (
                  <li key={i}>{c}</li>
                ))}
              </ul>
            )}

            <div className="step-bar">
              {flow.map((st) => (
                <button
                  key={st.step_id}
                  className={`btn ${activeStepId === st.step_id ? "btn-primary" : ""}`}
                  disabled={!st.unlocked}
                  onClick={() => setActiveStepId(st.step_id)}
                  title={st.unlocked ? "" : "Hoàn thành bước trước và checkpoint từ vựng để mở"}
                >
                  {st.unlocked ? (st.status === "completed" ? "✓ " : "") : "🔒 "}
                  {st.title || st.type}
                </button>
              ))}
            </div>

            <div className="toggles">
              <label>
                <input type="checkbox" checked={showPron} onChange={(e) => setShowPron(e.target.checked)} />{" "}
                Hiện phiên âm
              </label>
              <label>
                <input type="checkbox" checked={showVi} onChange={(e) => setShowVi(e.target.checked)} />{" "}
                Hiện nghĩa Việt
              </label>
              <label>
                Tốc độ nghe:{" "}
                <select value={rate} onChange={(e) => setRate(Number(e.target.value))}>
                  <option value={0.7}>0.7x</option>
                  <option value={0.9}>0.9x</option>
                  <option value={1.0}>1.0x</option>
                </select>
              </label>
            </div>
          </div>

          {lesson && activeStep?.type === "vocabulary_preview" && (
            <div className="card">
              <h2>Bước 1: Học từ vựng (bắt buộc trước hội thoại)</h2>
              <div className="vocab-grid">
                {lesson.vocabulary_set.map((item) => {
                  const isSeen = seenIds.has(item.vocabulary_id);
                  return (
                    <div key={item.vocabulary_id} className={`vocab-card ${isSeen ? "seen" : ""}`}>
                      <div className="vocab-term">{item.term}</div>
                      {showPron && <div className="pron">{formatPronunciation(item)}</div>}
                      {showVi && <div className="meaning">{item.meaning_vi}</div>}
                      {item.pronunciation?.notes && <div className="note">{item.pronunciation.notes}</div>}
                      {item.examples[0] && (
                        <div className="note" style={{ marginTop: 8 }}>
                          <div>Ví dụ: {item.examples[0].text}</div>
                          {showVi && <div>→ {item.examples[0].translation_vi}</div>}
                        </div>
                      )}
                      <div className="row">
                        <button
                          className="btn"
                          onClick={() => {
                            speakText(item.term, lesson.locale, rate);
                            handleMarkSeen(item, true);
                          }}
                        >
                          Nghe từ
                        </button>
                        <button className="btn" onClick={() => handleMarkSeen(item, false)}>
                          {isSeen ? "✓ Đã xem" : "Đánh dấu đã xem"}
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {lesson && activeStep?.type === "vocabulary_checkpoint" && (
            <div className="card">
              <h2>Kiểm tra nhanh từ vựng (ngưỡng mở khóa: {activeStep.payload?.pass_score ?? 80}%)</h2>
              {(activeStep.payload?.questions ?? []).map((q) => (
                <div key={q.question_id} className="turn-box">
                  <strong>{q.prompt}</strong>
                  {q.kind === "listen_choose" && q.options && (
                    <div className="row">
                      {q.options.map((opt) => (
                        <button
                          key={opt.id}
                          className={`btn ${cpAnswers[q.question_id] === opt.id ? "btn-active" : ""}`}
                          onClick={() => setCpAnswers((prev) => ({ ...prev, [q.question_id]: opt.id }))}
                        >
                          {opt.label}
                        </button>
                      ))}
                    </div>
                  )}
                  {q.kind === "fill_blank" && (
                    <div className="row">
                      <input
                        type="text"
                        placeholder="Nhập từ còn thiếu..."
                        value={String(cpAnswers[q.question_id] ?? "")}
                        onChange={(e) => setCpAnswers((prev) => ({ ...prev, [q.question_id]: e.target.value }))}
                      />
                    </div>
                  )}
                  {q.kind === "match_pairs" && q.options && (
                    <div style={{ marginTop: 8 }}>
                      {q.options.map((opt) => {
                        const currentMap = (cpAnswers[q.question_id] as Record<string, string>) ?? {};
                        const possibleValues = Object.values((q.correct_answer as Record<string, string>) ?? {});
                        return (
                          <div key={opt.id} className="row">
                            <span style={{ minWidth: 90, fontWeight: 600 }}>{opt.label}</span>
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
                Nộp bài kiểm tra
              </button>
              {cpResult && (
                <div style={{ marginTop: 12 }}>
                  <span className={`badge ${cpResult.passed ? "badge-ok" : ""}`}>
                    Điểm: {cpResult.score}% · {cpResult.passed ? "ĐẠT — Đã mở khóa bước tiếp theo" : "CHƯA ĐẠT — Thử lại"} ({cpResult.verified_by})
                  </span>
                  <ul>
                    {cpResult.results.map((r) => (
                      <li key={r.question_id}>
                        {r.correct ? "✓" : "✗"} {r.explanation_vi}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

          {lesson && activeStep?.type === "grammar" && (
            <div className="card">
              <h2>Mẫu câu & ngữ pháp</h2>
              {(activeStep.payload?.points ?? []).map((pt, i) => (
                <div key={i} className="turn-box">
                  <strong>{pt.title}</strong>
                  <div className="pron">{pt.pattern}</div>
                  <div className="note">{pt.note_vi}</div>
                </div>
              ))}
            </div>
          )}

          {lesson && activeStep?.type === "roleplay" && (
            <div className="card">
              <div className="row" style={{ justifyContent: "space-between", marginTop: 0 }}>
                <h2>Đóng vai A/B — {activeStep.payload?.scenario}</h2>
                <button className="btn" onClick={() => setLearnerRole((r) => (r === "A" ? "B" : "A"))}>
                  Đổi vai (Bạn đang là vai {learnerRole})
                </button>
              </div>
              <p className="note">
                Hệ thống chỉ phát lượt của vai {learnerRole === "A" ? "B" : "A"}, không tự đọc thay lượt của bạn.
              </p>
              {(activeStep.payload?.turns ?? []).map((t) => {
                const isMine = t.speaker === learnerRole;
                return (
                  <div key={t.turn_id} className={`turn-box ${isMine ? "mine" : ""}`}>
                    <strong>
                      Vai {t.speaker} {isMine ? "(Lượt của bạn)" : "(Hệ thống)"}
                    </strong>
                    <div style={{ fontSize: "1.08rem", marginTop: 4 }}>{t.text}</div>
                    {showPron && t.pronunciation && <div className="pron">{t.pronunciation}</div>}
                    {showVi && <div className="note">{t.translation_vi}</div>}
                    {!isMine && (
                      <div className="row">
                        <button className="btn" onClick={() => speakText(t.text, lesson.locale, rate)}>
                          Nghe lượt hệ thống
                        </button>
                      </div>
                    )}
                  </div>
                );
              })}
              <div className="row">
                <input
                  type="text"
                  style={{ flex: 1, minWidth: 220 }}
                  placeholder="Nhập câu trả lời bằng văn bản (text fallback)..."
                  value={roleplayInput}
                  onChange={(e) => setRoleplayInput(e.target.value)}
                />
                <button
                  className="btn btn-primary"
                  onClick={() => {
                    if (!roleplayInput.trim()) return;
                    setRoleplayLog((prev) => [...prev, roleplayInput.trim()]);
                    setRoleplayInput("");
                  }}
                >
                  Gửi phản hồi
                </button>
              </div>
              {roleplayLog.length > 0 && (
                <div className="note" style={{ marginTop: 10 }}>
                  <strong>Lịch sử phản hồi bạn đã nhập:</strong>
                  <ul>
                    {roleplayLog.map((line, i) => (
                      <li key={i}>{line}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

          {lesson && activeStep?.type === "summary" && (
            <div className="card">
              <h2>Tổng kết bài học</h2>
              <p>
                Bạn đã đi qua luồng Vocabulary-first của bài <strong>{lesson.title}</strong>.
              </p>
              <div className="row">
                <button className="btn btn-primary" onClick={handleEnqueueSrs}>
                  Thêm từ vựng bài này vào lịch ôn SRS (SM-2)
                </button>
                <button className="btn" onClick={() => setView("srs")}>
                  Đi tới Ôn tập SRS
                </button>
              </div>
            </div>
          )}
        </>
      )}

      {view === "srs" && (
        <div className="card">
          <div className="row" style={{ justifyContent: "space-between", marginTop: 0 }}>
            <h2>Ôn tập SRS (SM-2) — {LANG_LABEL[lang]}</h2>
            <span className="badge">Đến hạn: {srsDue.length} mục</span>
          </div>
          {!currentDue ? (
            <p className="note">
              Không có mục nào đến hạn ôn cho ngôn ngữ này. Hãy học một bài và bấm "Thêm từ vựng vào lịch ôn SRS".
            </p>
          ) : (
            <div className="turn-box" style={{ textAlign: "center", padding: 28 }}>
              <div style={{ fontSize: "2rem", fontWeight: 700 }}>{currentDue.prompt}</div>
              {srsRevealed ? (
                <>
                  <div className="pron" style={{ fontSize: "1.1rem", marginTop: 8 }}>
                    {currentDue.pronunciation}
                  </div>
                  <div className="meaning" style={{ fontSize: "1.2rem", marginTop: 8 }}>
                    {currentDue.answer_vi}
                  </div>
                  <div className="row" style={{ justifyContent: "center", marginTop: 18 }}>
                    <button className="btn" onClick={() => handleRateSrs(currentDue.key, 1)}>
                      Quên (1)
                    </button>
                    <button className="btn" onClick={() => handleRateSrs(currentDue.key, 3)}>
                      Khó (3)
                    </button>
                    <button className="btn btn-primary" onClick={() => handleRateSrs(currentDue.key, 4)}>
                      Nhớ (4)
                    </button>
                    <button className="btn" onClick={() => handleRateSrs(currentDue.key, 5)}>
                      Rất dễ (5)
                    </button>
                  </div>
                </>
              ) : (
                <div className="row" style={{ justifyContent: "center", marginTop: 18 }}>
                  <button className="btn btn-primary" onClick={() => setSrsRevealed(true)}>
                    Hiện phiên âm & nghĩa
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {view === "account" && (
        <div className="card">
          <h2>Tài khoản & Sao lưu JSON (Zero SQL)</h2>
          {user ? (
            <div>
              <p>
                Đang đăng nhập: <strong>{user.display_name}</strong> ({user.email})
              </p>
              <button className="btn" onClick={handleLogout}>
                Đăng xuất
              </button>
            </div>
          ) : (
            <div className="turn-box">
              <div className="row" style={{ marginTop: 0 }}>
                <button
                  className={`btn ${authMode === "register" ? "btn-active" : ""}`}
                  onClick={() => setAuthMode("register")}
                >
                  Đăng ký
                </button>
                <button
                  className={`btn ${authMode === "login" ? "btn-active" : ""}`}
                  onClick={() => setAuthMode("login")}
                >
                  Đăng nhập
                </button>
              </div>
              <div className="row">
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
                  placeholder="Mật khẩu (>= 8 ký tự)"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
                <button className="btn btn-primary" onClick={handleAuthSubmit}>
                  {authMode === "register" ? "Tạo tài khoản" : "Đăng nhập"}
                </button>
              </div>
              <p className="note">
                Khi đăng ký/đăng nhập, tiến trình học ẩn danh hiện tại sẽ tự động gộp vào tài khoản JSON của bạn.
              </p>
            </div>
          )}

          <div className="turn-box">
            <strong>Sao lưu / Khôi phục bằng file JSON</strong>
            <div className="row">
              <button className="btn btn-primary" onClick={handleExportJson}>
                Xuất sao lưu .json
              </button>
              <label className="btn" style={{ display: "inline-flex", alignItems: "center" }}>
                Nhập sao lưu .json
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
      )}
    </div>
  );
}
