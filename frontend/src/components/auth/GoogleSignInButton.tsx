"use client";

import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { useAuth } from "@/components/auth/AuthProvider";
import { useLanguage } from "@/lib/i18n";

declare global {
  interface Window {
    google?: {
      accounts: {
        id: {
          initialize: (options: { client_id: string; callback: (response: { credential: string }) => void }) => void;
          renderButton: (element: HTMLElement, options: Record<string, string | number | boolean>) => void;
          prompt: (callback?: (notification: {
            isNotDisplayed: () => boolean;
            getNotDisplayedReason: () => string;
            isSkippedMoment: () => boolean;
            getSkippedReason: () => string;
          }) => void) => void;
        };
      };
    };
  }
}

export function GoogleSignInButton() {
  const router = useRouter();
  const containerRef = useRef<HTMLDivElement | null>(null);
  const { loginWithGoogle } = useAuth();
  const { t } = useLanguage();
  const [error, setError] = useState("");
  const [isGoogleReady, setIsGoogleReady] = useState(false);
  const [hasRenderedButton, setHasRenderedButton] = useState(false);
  const [didScriptTimeout, setDidScriptTimeout] = useState(false);
  const [isRedirecting, setIsRedirecting] = useState(false);
  const clientId = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID;

  useEffect(() => {
    if (!clientId) {
      return;
    }

    const timeoutId = window.setTimeout(() => {
      if (!window.google) {
        setDidScriptTimeout(true);
        setError(t.auth.googleScriptFallback);
      }
    }, 4000);

    const handleCredential = async (response: { credential: string }) => {
      try {
        setError("");
        await loginWithGoogle(response.credential);
        router.replace("/analysis");
        router.refresh();
      } catch (err) {
        setError(err instanceof Error ? err.message : t.auth.googleLoginFailed);
      }
    };

    const render = () => {
      if (!window.google || !containerRef.current) return;
      window.clearTimeout(timeoutId);
      setDidScriptTimeout(false);
      setIsGoogleReady(true);
      window.google.accounts.id.initialize({
        client_id: clientId,
        callback: handleCredential,
      });
      containerRef.current.innerHTML = "";
      window.google.accounts.id.renderButton(containerRef.current, {
        theme: "filled_black",
        size: "large",
        text: "continue_with",
        shape: "rectangular",
        width: 320,
      });
      window.setTimeout(() => {
        setHasRenderedButton(Boolean(containerRef.current?.childElementCount));
      }, 250);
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
    script.onerror = () => setError(t.auth.googleScriptFailed);
    document.head.appendChild(script);
    return () => window.clearTimeout(timeoutId);
  }, [clientId, loginWithGoogle, router, t]);

  if (!clientId) {
    return (
      <p className="rounded-xl border border-outline-variant bg-surface-container-low px-4 py-3 text-sm text-on-surface-variant">
        {t.auth.googleMissingConfig}
      </p>
    );
  }

  const openGooglePrompt = () => {
    if (!window.google) {
      startRedirectLogin();
      return;
    }

    setError("");
    window.google.accounts.id.prompt((notification) => {
      if (notification.isNotDisplayed()) {
        setError(`${t.auth.googlePromptNotDisplayed}: ${notification.getNotDisplayedReason()}`);
      }
      if (notification.isSkippedMoment()) {
        setError(`${t.auth.googlePromptSkipped}: ${notification.getSkippedReason()}`);
      }
    });
  };

  const startRedirectLogin = () => {
    try {
      if (!clientId) {
        setError(t.auth.googleMissingClientId);
        return;
      }

      setError("");
      setIsRedirecting(true);
      const state = createOAuthState();
      window.sessionStorage.setItem("aicoaching.google_oauth_state", state);
      const redirectUrl = buildGoogleRedirectUrl(clientId, state);
      window.location.assign(redirectUrl);
    } catch (err) {
      setIsRedirecting(false);
      setError(err instanceof Error ? err.message : t.auth.googleOpenFailed);
    }
  };

  return (
    <div className="space-y-3">
      <div className="flex justify-center">
        <div ref={containerRef} className={hasRenderedButton ? "min-h-11" : "h-0 overflow-hidden"} />
      </div>

      {!hasRenderedButton && (
        <button
          type="button"
          onClick={isGoogleReady ? openGooglePrompt : startRedirectLogin}
          aria-busy={isRedirecting}
          disabled={isRedirecting}
          className="flex w-full items-center justify-center gap-3 rounded-xl border border-outline-variant bg-white px-5 py-3 font-semibold text-on-surface hover:bg-surface-container-low disabled:cursor-wait disabled:opacity-70"
        >
          <span className="text-lg font-bold text-[#4285f4]">G</span>
          {isRedirecting
            ? t.auth.googleOpening
            : isGoogleReady
              ? t.auth.googleContinue
              : didScriptTimeout
                ? t.auth.googleOpenLogin
                : t.auth.googleContinue}
        </button>
      )}

      {error && <p className="text-sm text-error">{error}</p>}
      {didScriptTimeout && (
        <button
          type="button"
          onClick={startRedirectLogin}
          className="text-left text-xs text-on-surface-variant underline decoration-dotted underline-offset-4 hover:text-primary"
        >
          {t.auth.googleRedirectFallback}
        </button>
      )}
    </div>
  );
}

function createOAuthState() {
  if (globalThis.crypto?.randomUUID) {
    return globalThis.crypto.randomUUID();
  }
  const random = Math.random().toString(36).slice(2);
  return `${Date.now().toString(36)}-${random}`;
}

function buildGoogleRedirectUrl(clientId: string, state: string) {
  const redirectUri = `${window.location.origin}/auth/google/callback`;
  const params = new URLSearchParams({
    client_id: clientId,
    redirect_uri: redirectUri,
    response_type: "token",
    scope: "openid email profile",
    prompt: "select_account",
    state,
  });
  return `https://accounts.google.com/o/oauth2/v2/auth?${params.toString()}`;
}
