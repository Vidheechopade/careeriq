import { useState } from "react";

export default function OnboardingModal({ onComplete }) {
  const [name, setName] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (name.trim()) {
      onComplete({ name: name.trim() });
    }
  };

  return (
    <div className="modal-overlay">
      <div className="modal">
        <h2>Welcome to CareerIQ! 🧠</h2>
        <p className="subtitle">Let's get started. Please enter your name to begin.</p>
        <form onSubmit={handleSubmit}>
          <div className="modal-field">
            <label>Your Name *</label>
            <input
              className="modal-input"
              placeholder="e.g. Alex Johnson"
              value={name}
              onChange={(e) => setName(e.target.value)}
              autoFocus
              required
            />
          </div>
          <button type="submit" className="modal-btn" disabled={!name.trim()}>
            🚀 Let's Go!
          </button>
        </form>
      </div>
    </div>
  );
}

