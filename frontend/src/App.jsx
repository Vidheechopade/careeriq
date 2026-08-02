import { useCallback } from "react";
import Sidebar from "./components/Sidebar";
import ChatMessage from "./components/ChatMessage";
import ChatInput from "./components/ChatInput";
import OnboardingModal from "./components/OnboardingModal";
import { useChat } from "./hooks/useChat";
import { useUser } from "./hooks/useUser";
import { api } from "./utils/api";

export default function App() {
  const { user, showOnboarding, createUser } = useUser();
  const { messages, loading, sendMessage, bottomRef } = useChat(user?.id);

  const handleOnboarding = useCallback(async (data) => {
    const newUser = await createUser(data);
    if (newUser) {
      sendMessage("Hello!");
    }
  }, [createUser, sendMessage]);

  const handleSidebarAction = useCallback((action) => {
    if (action === "chat") return;
    sendMessage(action);
  }, [sendMessage]);

  const handleApplyJob = useCallback(async (job) => {
    if (!user?.id) return;
    try {
      await api.addApplication(user.id, job.id);
      sendMessage("My Applications");
    } catch (e) { console.error(e); }
  }, [user, sendMessage]);

  return (
    <div className="app-layout">
      {showOnboarding && <OnboardingModal onComplete={handleOnboarding} />}
      <Sidebar user={user} onAction={handleSidebarAction} />
      <div className="main-area">
        <div className="chat-header">
          <div className="chat-header-title">
            <div className="status-dot" />
            CareerIQ Assistant
          </div>
          <span style={{ fontSize: 12, color: "var(--text-muted)" }}>AI-Powered Career Coach</span>
        </div>
        <div className="chat-messages">
          {messages.length === 0 && (
            <div style={{ textAlign: "center", padding: "60px 20px", color: "var(--text-muted)" }}>
              <div style={{ fontSize: 48, marginBottom: 16 }}>🧠</div>
              <h2 style={{ fontSize: 22, fontWeight: 700, color: "var(--text-primary)", marginBottom: 8 }}>Welcome to CareerIQ</h2>
              <p style={{ fontSize: 14, maxWidth: 400, margin: "0 auto", lineHeight: 1.6 }}>
                Your AI career assistant. Ask me about jobs, resume tips, interview prep, salary insights, and more!
              </p>
            </div>
          )}
          {messages.map((msg) => (
            <ChatMessage key={msg.id} msg={msg} onApplyJob={handleApplyJob} />
          ))}
          {loading && (
            <div className="message bot">
              <div className="message-avatar">🤖</div>
              <div className="message-bubble">
                <div className="typing-indicator">
                  <div className="typing-dot" /><div className="typing-dot" /><div className="typing-dot" />
                </div>
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>
        <ChatInput onSend={sendMessage} loading={loading} userId={user?.id} />
      </div>
    </div>
  );
}
