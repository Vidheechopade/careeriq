import { useState, useEffect, useCallback } from "react";
import { api } from "../utils/api";

export function useUser() {
  const [user, setUser] = useState(null);
  const [showOnboarding, setShowOnboarding] = useState(false);

  useEffect(() => {
    const stored = localStorage.getItem("careeriq_user");
    if (stored) {
      try {
        const parsed = JSON.parse(stored);
        setUser(parsed);
        api.getUser(parsed.id).then((res) => {
          if (res.user) { setUser(res.user); localStorage.setItem("careeriq_user", JSON.stringify(res.user)); }
        }).catch(() => {});
      } catch { setShowOnboarding(true); }
    } else {
      setShowOnboarding(true);
    }
  }, []);

  const createUser = useCallback(async (data) => {
    try {
      const res = await api.createUser(data);
      if (res.user) {
        setUser(res.user);
        localStorage.setItem("careeriq_user", JSON.stringify(res.user));
        setShowOnboarding(false);
        return res.user;
      }
    } catch (err) { console.error("Failed to create user:", err); }
    return null;
  }, []);

  const updateUser = useCallback(async (data) => {
    if (!user) return;
    const res = await api.createUser({ ...data, id: user.id });
    if (res.user) {
      setUser(res.user);
      localStorage.setItem("careeriq_user", JSON.stringify(res.user));
    }
  }, [user]);

  return { user, showOnboarding, setShowOnboarding, createUser, updateUser };
}
