"use client";

import { useEffect, useRef, useState } from "react";
import { useAuth } from "@/components/auth/AuthProvider";

declare global {
  interface Window {
    google?: {
      accounts: {
        id: {
          initialize: (options: { client_id: string; callback: (response: { credential: string }) => void }) => void;
          renderButton: (element: HTMLElement, options: Record<string, string | number | boolean>) => void;
        };
      };
    };
  }
}

export function GoogleSignInButton() {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const { loginWithGoogle } = useAuth();
  const [error, setError] = useState("");
  const clientId = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID;

  useEffect(() => {
    if (!clientId) {
      return;
    }

    const render = () => {
      if (!window.google || !containerRef.current) return;
      window.google.accounts.id.initialize({
        client_id: clientId,
        callback: async (response) => {
          try {
            setError("");
            await loginWithGoogle(response.credential);
          } catch (err) {
            setError(err instanceof Error ? err.message : "Không thể đăng nhập bằng Google.");
          }
        },
      });
      containerRef.current.innerHTML = "";
      window.google.accounts.id.renderButton(containerRef.current, {
        theme: "filled_black",
        size: "large",
        text: "continue_with",
        shape: "rectangular",
        width: 320,
      });
    };

    if (window.google) {
      render();
      return;
    }

    const script = document.createElement("script");
    script.src = "https://accounts.google.com/gsi/client";
    script.async = true;
    script.defer = true;
    script.onload = render;
    script.onerror = () => setError("Không tải được Google Identity Services.");
    document.head.appendChild(script);
  }, [clientId, loginWithGoogle]);

  if (!clientId) {
    return (
      <p className="rounded border border-white/10 bg-surface-container px-4 py-3 text-sm text-on-surface-variant">
        Google login chưa được cấu hình. Thêm `NEXT_PUBLIC_GOOGLE_CLIENT_ID` để bật tính năng này.
      </p>
    );
  }

  return (
    <div className="space-y-2">
      <div ref={containerRef} className="min-h-11" />
      {error && <p className="text-sm text-error">{error}</p>}
    </div>
  );
}
