import { useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from "recharts";

export default function ChatMessage({ msg, onApplyJob }) {
  return (
    <div className={`message ${msg.role}`}>
      <div className="message-avatar">{msg.role === "bot" ? "🤖" : "👤"}</div>
      <div className="message-bubble">
        <MessageContent msg={msg} onApplyJob={onApplyJob} />
      </div>
    </div>
  );
}

function MessageContent({ msg, onApplyJob }) {
  const text = msg.content || "";
  const lines = text.split("\n").map((line, i) => {
    if (line.startsWith("**") && line.endsWith("**"))
      return <strong key={i}>{line.slice(2, -2)}</strong>;
    const parts = line.split(/(\*\*[^*]+\*\*)/g).map((p, j) =>
      p.startsWith("**") && p.endsWith("**") ? <strong key={j}>{p.slice(2, -2)}</strong> : p
    );
    return <div key={i}>{parts}</div>;
  });

  return (
    <>
      <div>{lines}</div>
      {msg.ui_component === "job_cards" && <JobCards data={msg.data} onApply={onApplyJob} />}
      {msg.ui_component === "ats_score" && <ATSScore data={msg.data} />}
      {msg.ui_component === "interview_questions" && <InterviewQuestions data={msg.data} />}
      {msg.ui_component === "career_roadmap" && <CareerRoadmap data={msg.data} />}
      {msg.ui_component === "salary_chart" && <SalaryChart data={msg.data} />}
      {msg.ui_component === "kanban" && <KanbanBoard data={msg.data} />}
      {msg.ui_component === "cover_letter" && <CoverLetter data={msg.data} />}
      {msg.ui_component === "linkedin_tips" && <LinkedInTips data={msg.data} />}
      {msg.ui_component === "upload_prompt" && <UploadPrompt />}
    </>
  );
}

function JobCards({ data, onApply }) {
  if (!data?.length) return null;
  return (
    <div className="job-cards">
      {data.map((item, i) => {
        const job = item.job;
        const score = Math.round(item.match_score || 0);
        const cls = score >= 70 ? "match-high" : score >= 50 ? "match-mid" : "match-low";
        return (
          <div className="job-card" key={i}>
            <div className="job-card-header">
              <div>
                <div className="job-card-title">{job.title}</div>
                <div className="job-card-company">{job.company}</div>
              </div>
              <span className={`job-card-match ${cls}`}>{score}% match</span>
            </div>
            <div className="job-card-meta">
              <span>📍 {job.location}</span>
              {job.salary_min && <span>💰 ₹{(job.salary_min/100000).toFixed(1)}L – ₹{(job.salary_max/100000).toFixed(1)}L</span>}
              <span>📅 {job.experience_min}+ yrs</span>
            </div>
            <div className="job-card-skills">
              {(item.breakdown?.matched_skills || []).slice(0, 4).map((s, j) => (
                <span className="skill-tag matched" key={j}>✓ {s}</span>
              ))}
              {(item.breakdown?.missing_skills || []).slice(0, 3).map((s, j) => (
                <span className="skill-tag missing" key={`m${j}`}>✗ {s}</span>
              ))}
            </div>
            {item.breakdown?.why_this_job && <div className="job-card-reason">💡 {item.breakdown.why_this_job}</div>}
            <div className="job-card-actions">
              <button className="job-action-btn primary" onClick={() => { window.open(`https://www.linkedin.com/jobs/search/?keywords=${encodeURIComponent(job.title)}&location=${encodeURIComponent(job.location)}`, '_blank'); onApply?.(job); }}>Quick Apply</button>
              <button className="job-action-btn">💾 Save</button>
            </div>
          </div>
        );
      })}
    </div>
  );
}

function ATSScore({ data }) {
  if (!data) return null;
  const score = data.ats_score || 0;
  const r = 52, c = 2 * Math.PI * r, offset = c - (score / 100) * c;
  const color = score >= 80 ? "var(--success)" : score >= 60 ? "var(--warning)" : "var(--danger)";

  return (
    <div className="ats-card">
      <div className="ats-score-circle">
        <svg width="120" height="120"><circle cx="60" cy="60" r={r} fill="none" stroke="var(--glass-bg)" strokeWidth="8" />
          <circle cx="60" cy="60" r={r} fill="none" stroke={color} strokeWidth="8" strokeLinecap="round" strokeDasharray={c} strokeDashoffset={offset} style={{ transition: "stroke-dashoffset 1.5s ease" }} /></svg>
        <span className="ats-score-value" style={{ color }}>{score}</span>
        <span className="ats-score-label">ATS Score</span>
      </div>
      <div className="ats-recommendation" style={{ background: score >= 70 ? "var(--success-bg)" : "var(--warning-bg)", color: score >= 70 ? "var(--success)" : "var(--warning)" }}>
        {data.strength || "Average"}
      </div>
      <div className="score-breakdown">
        {[{ label: "Skills", value: data.skills_count ? Math.min(100, data.skills_count * 10) : 0 },
          { label: "Format", value: data.word_count > 200 ? 80 : 50 },
          { label: "Sections", value: Object.values(data.sections_found || {}).filter(Boolean).length * 25 }
        ].map((item, i) => (
          <div className="score-bar-item" key={i}>
            <span className="score-bar-label">{item.label}</span>
            <div className="score-bar-track"><div className="score-bar-fill" style={{ width: `${item.value}%`, background: "var(--accent-gradient)" }} /></div>
            <span className="score-bar-value">{item.value}%</span>
          </div>
        ))}
      </div>
      {data.feedback && (
        <div className="ats-improvements">
          {data.feedback.map((f, i) => (
            <div className="improvement-item" key={i}>
              <span>{f.type === "success" ? "✅" : f.type === "warning" ? "⚠️" : "💡"}</span>
              <span>{f.message}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function InterviewQuestions({ data }) {
  const [revealed, setRevealed] = useState({});
  if (!data?.questions) return null;
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 10, marginTop: 12 }}>
      {data.questions.map((q, i) => (
        <div className="interview-card" key={i}>
          <span className="interview-q-num">Question {i + 1}</span>
          <span className={`interview-difficulty difficulty-${q.difficulty}`} style={{ marginLeft: 8 }}>{q.difficulty}</span>
          <div className="interview-question">{q.question}</div>
          <button className="toggle-answer" onClick={() => setRevealed((p) => ({ ...p, [i]: !p[i] }))}>
            {revealed[i] ? "Hide Answer ▲" : "Show Model Answer ▼"}
          </button>
          {revealed[i] && <div className="interview-answer">💡 {q.model_answer}</div>}
        </div>
      ))}
    </div>
  );
}

function CareerRoadmap({ data }) {
  if (!data) return null;
  const readinessColor = data.readiness_pct >= 70 ? "var(--success)" : data.readiness_pct >= 40 ? "var(--warning)" : "var(--danger)";
  return (
    <div className="roadmap-card">
      <div className="roadmap-header">
        <div><strong>{data.target_role}</strong><div style={{ fontSize: 12, color: "var(--text-muted)", marginTop: 2 }}>{data.career_stage} • {data.timeline} to ready</div></div>
        <span className="readiness-badge" style={{ background: readinessColor + "22", color: readinessColor }}>{data.readiness_pct}% ready</span>
      </div>
      <p style={{ fontSize: 13, color: "var(--text-secondary)", marginBottom: 16 }}>{data.stage_advice}</p>
      {data.core_skills_missing?.length > 0 && (
        <div style={{ marginBottom: 16 }}>
          <div style={{ fontSize: 12, color: "var(--text-muted)", marginBottom: 6 }}>Skills to learn:</div>
          <div className="job-card-skills">{data.core_skills_missing.map((s, i) => <span className="skill-tag missing" key={i}>{s}</span>)}</div>
        </div>
      )}
      {data.milestones?.map((m, i) => (
        <div className="milestone" key={i}>
          <div className="milestone-step">{m.step}</div>
          <div className="milestone-content">
            <div className="milestone-title">{m.title}</div>
            <div className="milestone-desc">{m.description}</div>
            <div className="milestone-duration">⏱️ {m.duration}</div>
          </div>
        </div>
      ))}
      {data.recommended_courses?.length > 0 && (
        <div className="course-list" style={{ marginTop: 16 }}>
          <div style={{ fontSize: 12, color: "var(--text-muted)", marginBottom: 4 }}>📚 Recommended Courses:</div>
          {data.recommended_courses.map((c, i) => (
            <div className="course-item" key={i}>
              <span className="course-name">{c.name}</span>
              <span className="course-platform">{c.platform}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function SalaryChart({ data }) {
  if (!data?.chart_data) return null;
  const colors = ["var(--info)", "var(--warning)", "var(--success)"];
  return (
    <div className="salary-card">
      <h3>💰 {data.role} Salary Range</h3>
      {data.results?.map((r, i) => (
        <div key={i} style={{ display: "flex", justifyContent: "space-between", padding: "8px 0", borderBottom: "1px solid var(--glass-border)", fontSize: 13 }}>
          <span>📍 {r.location}</span>
          <span style={{ color: "var(--text-secondary)" }}>{r.level}</span>
          <strong>₹{(r.min / 100000).toFixed(1)}L – ₹{(r.max / 100000).toFixed(1)}L</strong>
          <span style={{ color: "var(--success)" }}>Median: ₹{(r.median / 100000).toFixed(1)}L</span>
        </div>
      ))}
      <div style={{ height: 200, marginTop: 20 }}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data.chart_data}><XAxis dataKey="level" tick={{ fill: "#9d9db5", fontSize: 12 }} axisLine={false} />
            <YAxis tick={{ fill: "#9d9db5", fontSize: 11 }} axisLine={false} tickFormatter={(v) => `₹${v/100000}L`} />
            <Tooltip contentStyle={{ background: "#141428", border: "1px solid rgba(255,255,255,0.1)", borderRadius: 8, color: "#f0f0f5" }} formatter={(v) => [`₹${(v/100000).toFixed(1)}L`]} />
            <Bar dataKey="min" name="Min" radius={[4,4,0,0]}>{data.chart_data.map((_, i) => <Cell key={i} fill={colors[i] || colors[0]} opacity={0.5} />)}</Bar>
            <Bar dataKey="median" name="Median" radius={[4,4,0,0]}>{data.chart_data.map((_, i) => <Cell key={i} fill={colors[i] || colors[0]} opacity={0.8} />)}</Bar>
            <Bar dataKey="max" name="Max" radius={[4,4,0,0]}>{data.chart_data.map((_, i) => <Cell key={i} fill={colors[i] || colors[0]} />)}</Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

function KanbanBoard({ data }) {
  if (!data?.kanban) return null;
  const cols = [
    { key: "applied", label: "Applied", cls: "column-applied", icon: "📨" },
    { key: "interview", label: "Interview", cls: "column-interview", icon: "🎤" },
    { key: "offer", label: "Offer", cls: "column-offer", icon: "🎉" },
    { key: "rejected", label: "Rejected", cls: "column-rejected", icon: "❌" },
  ];
  return (
    <div className="kanban-board">
      {cols.map((col) => (
        <div className={`kanban-column ${col.cls}`} key={col.key}>
          <div className="kanban-header">{col.icon} {col.label} <span className="kanban-count">{(data.kanban[col.key] || []).length}</span></div>
          {(data.kanban[col.key] || []).map((app, i) => (
            <div className="kanban-card" key={i}>
              <div className="kanban-card-title">{app.job?.title || "Job"}</div>
              <div className="kanban-card-company">{app.job?.company || ""}</div>
            </div>
          ))}
          {(data.kanban[col.key] || []).length === 0 && <div style={{ fontSize: 12, color: "var(--text-muted)", textAlign: "center", padding: 20 }}>No items</div>}
        </div>
      ))}
    </div>
  );
}

function CoverLetter({ data }) {
  if (!data?.cover_letter) return null;
  const [copied, setCopied] = useState(false);
  const copy = () => { navigator.clipboard.writeText(data.cover_letter); setCopied(true); setTimeout(() => setCopied(false), 2000); };
  return (
    <div>
      <div className="cover-letter-card">{data.cover_letter}</div>
      <button className="copy-btn" onClick={copy}>{copied ? "✅ Copied!" : "📋 Copy to Clipboard"}</button>
    </div>
  );
}

function LinkedInTips({ data }) {
  if (!data) return null;
  return (
    <div className="linkedin-card">
      <h4>✨ Headline Options</h4>
      {data.headlines?.map((h, i) => <div className="headline-option" key={i}>{h}</div>)}
      <h4>📝 Optimized Summary</h4>
      <div className="linkedin-summary">{data.summary}</div>
      <h4>💡 Profile Tips</h4>
      <ul className="linkedin-tips">{data.tips?.map((t, i) => <li key={i}>{t}</li>)}</ul>
    </div>
  );
}

function UploadPrompt() {
  return (
    <div className="upload-area">
      <div className="upload-icon">📄</div>
      <p>Use the attachment button below to upload your resume</p>
      <div className="upload-hint">Supports PDF files or paste text directly</div>
    </div>
  );
}
