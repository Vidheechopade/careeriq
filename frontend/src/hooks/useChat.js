import { useState, useCallback, useRef, useEffect } from "react";
import { api } from "../utils/api";

export function useChat(userId) {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = useCallback(async (text) => {
    if (!text.trim()) return;
    const userMsg = { id: Date.now(), role: "user", content: text, timestamp: new Date() };
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      const res = await api.chat(text, userId);
      const botMsg = {
        id: Date.now() + 1, role: "bot", content: res.message || "I'm not sure how to respond to that.",
        timestamp: new Date(), type: res.type, ui_component: res.ui_component, data: res.data,
      };
      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      setMessages((prev) => [...prev, {
        id: Date.now() + 1, role: "bot", content: "Oops! I couldn't connect to the server. Make sure the backend is running on port 5000. 🔌",
        timestamp: new Date(), type: "error",
      }]);
    } finally {
      setLoading(false);
    }
  }, [userId]);

  return { messages, loading, sendMessage, setMessages, bottomRef };
}
