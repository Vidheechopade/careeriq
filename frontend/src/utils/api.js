const API_BASE = window.location.origin.includes("localhost:5173") 
  ? "http://localhost:5001/api" 
  : "/api";

async function request(endpoint, options = {}) {
  const res = await fetch(`${API_BASE}${endpoint}`, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options,
  });
  return res.json();
}

export const api = {
  chat: (message, userId) => request("/chat", { method: "POST", body: JSON.stringify({ message, user_id: userId }) }),
  createUser: (data) => request("/user", { method: "POST", body: JSON.stringify(data) }),
  getUser: (id) => request(`/user/${id}`),
  uploadResumeText: (userId, text) => request("/resume/upload", { method: "POST", body: JSON.stringify({ user_id: userId, text }) }),
  uploadResumeFile: (userId, file) => {
    const fd = new FormData();
    fd.append("file", file);
    fd.append("user_id", userId);
    return fetch(`${API_BASE}/resume/upload`, { method: "POST", body: fd }).then(r => r.json());
  },
  getResumes: (userId) => request(`/resume/${userId}`),
  searchJobs: (params) => request(`/jobs/search?${new URLSearchParams(params)}`),
  recommendJobs: (userId) => request(`/jobs/recommend/${userId}`),
  getApplications: (userId) => request(`/applications/${userId}`),
  addApplication: (userId, jobId) => request("/applications", { method: "POST", body: JSON.stringify({ user_id: userId, job_id: jobId }) }),
  updateApplication: (id, status) => request(`/applications/${id}`, { method: "PATCH", body: JSON.stringify({ status }) }),
  startInterview: (userId, role) => request("/interview/start", { method: "POST", body: JSON.stringify({ user_id: userId, role }) }),
  submitAnswer: (question, answer, modelAnswer) => request("/interview/answer", { method: "POST", body: JSON.stringify({ question, answer, model_answer: modelAnswer }) }),
  health: () => request("/health"),
};
