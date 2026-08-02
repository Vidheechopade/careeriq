import { useState, useRef } from "react";
import { api } from "../utils/api";

export default function ChatInput({ onSend, loading, userId }) {
  const [text, setText] = useState("");
  const fileRef = useRef(null);

  const handleSend = () => {
    if (!text.trim() || loading) return;
    onSend(text.trim());
    setText("");
  };

  const handleKey = (e) => {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); handleSend(); }
  };

  const handleFile = async (e) => {
    const file = e.target.files?.[0];
    if (!file || !userId) return;
    onSend(`📄 Uploading resume: ${file.name}...`);
    try {
      const res = await api.uploadResumeFile(userId, file);
      if (res.parsed) {
        const skills = res.parsed.skills?.slice(0, 8).join(", ") || "none detected";
        const score = res.feedback?.ats_score || 0;
        // Trigger a follow-up message by sending a feedback request
        onSend("resume feedback");
      }
    } catch (err) {
      console.error("Upload failed:", err);
    }
    e.target.value = "";
  };

  return (
    <div className="chat-input-area">
      <div className="quick-actions">
        {["📄 Resume Review", "🎯 Interview Prep", "💰 Salary Info", "🗺️ Career Advice"].map((label) => (
          <button key={label} className="quick-action-btn" onClick={() => onSend(label.slice(2).trim())}>{label}</button>
        ))}
      </div>
      <div className="chat-input-container" style={{ marginTop: 10 }}>
        <input type="text" className="chat-input" placeholder="Ask CareerIQ anything..." value={text}
          onChange={(e) => setText(e.target.value)} onKeyDown={handleKey} disabled={loading} />
        <div className="input-actions">
          <input type="file" ref={fileRef} hidden accept=".pdf,.txt,.doc,.docx" onChange={handleFile} />
          <button className="input-btn" onClick={() => fileRef.current?.click()} title="Upload Resume">📎</button>
          <button className="send-btn" onClick={handleSend} disabled={!text.trim() || loading}>➤</button>
        </div>
      </div>
    </div>
  );
}
