"use client";

import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { AuthPayload, AuthSession, AuthUser } from "@/types/auth";

type AuthContextValue = {
  user: AuthUser | null;
  token: string;
  isAuthenticated: boolean;
  isReady: boolean;
  login: (payload: AuthPayload) => Promise<void>;
  register: (payload: AuthPayload) => Promise<void>;
  loginWithGoogle: (credential: string) => Promise<void>;
  loginWithGoogleAccessToken: (accessToken: string) => Promise<void>;
  logout: () => void;
};

const STORAGE_KEY = "aicoaching.auth.session";

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [session, setSession] = useState<AuthSession | null>(null);
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    const timer = window.setTimeout(() => {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      if (raw) {
        try {
          setSession(JSON.parse(raw) as AuthSession);
        } catch {
          window.localStorage.removeItem(STORAGE_KEY);
        }
      }
      setIsReady(true);
    }, 0);
    return () => window.clearTimeout(timer);
  }, []);

  const persistSession = useCallback((nextSession: AuthSession) => {
    setSession(nextSession);
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(nextSession));
  }, []);

  const requestSession = useCallback(
    async (path: string, payload: object) => {
      const response = await fetch(path, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || data.detail || "Authentication failed.");
      }
      persistSession(data as AuthSession);
    },
    [persistSession],
  );

  const login = useCallback(
    (payload: AuthPayload) => requestSession("/api/auth/login", payload),
    [requestSession],
  );

  const register = useCallback(
    (payload: AuthPayload) => requestSession("/api/auth/register", payload),
    [requestSession],
  );

  const loginWithGoogle = useCallback(
    (credential: string) => requestSession("/api/auth/google", { credential }),
    [requestSession],
  );

  const loginWithGoogleAccessToken = useCallback(
    (accessToken: string) => requestSession("/api/auth/google/access-token", { access_token: accessToken }),
    [requestSession],
  );

  const logout = useCallback(() => {
    setSession(null);
    window.localStorage.removeItem(STORAGE_KEY);
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      user: session?.user ?? null,
      token: session?.access_token ?? "",
      isAuthenticated: Boolean(session?.access_token),
      isReady,
      login,
      register,
      loginWithGoogle,
      loginWithGoogleAccessToken,
      logout,
    }),
    [isReady, login, loginWithGoogle, loginWithGoogleAccessToken, logout, register, session],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider.");
  }
  return context;
}
