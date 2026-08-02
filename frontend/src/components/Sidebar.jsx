export default function Sidebar({ user, onAction }) {
  const menuItems = [
    { icon: "💬", label: "Chat", action: "chat" },
    { icon: "📄", label: "Resume Analysis", action: "Resume Review" },
    { icon: "🎯", label: "Interview Prep", action: "Interview Prep" },
    { icon: "💰", label: "Salary Insights", action: "Salary Info" },
    { icon: "🗺️", label: "Career Roadmap", action: "Career Advice" },
    { icon: "✉️", label: "Cover Letter", action: "Write a cover letter" },
    { icon: "💼", label: "LinkedIn Tips", action: "Optimize my LinkedIn" },
  ];

  return (
    <div className="sidebar">
      <div className="sidebar-logo">
        <span className="logo-icon">🧠</span>
        <h1>CareerIQ</h1>
      </div>

      {user && (
        <div style={{ padding: "12px", background: "var(--glass-bg)", borderRadius: "var(--radius-md)", marginBottom: 8 }}>
          <div style={{ fontSize: 14, fontWeight: 600 }}>👤 {user.name}</div>
          {user.target_role && <div style={{ fontSize: 12, color: "var(--text-muted)", marginTop: 2 }}>🎯 {user.target_role}</div>}
          {user.experience_years > 0 && <div style={{ fontSize: 12, color: "var(--text-muted)" }}>📅 {user.experience_years} yrs exp</div>}
        </div>
      )}

      <div className="sidebar-section">
        <div className="sidebar-section-title">Features</div>
        {menuItems.map((item) => (
          <button key={item.label} className="sidebar-btn" onClick={() => onAction(item.action)}>
            <span className="btn-icon">{item.icon}</span>
            {item.label}
          </button>
        ))}
      </div>

      <div style={{ marginTop: "auto", padding: "12px", fontSize: 11, color: "var(--text-muted)", textAlign: "center" }}>
        CareerIQ v1.0 • AI Career Assistant
      </div>
    </div>
  );
}
