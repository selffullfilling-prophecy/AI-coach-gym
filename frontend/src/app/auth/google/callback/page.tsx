"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { useAuth } from "@/components/auth/AuthProvider";
import { useLanguage } from "@/lib/i18n";

export default function GoogleCallbackPage() {
  const router = useRouter();
  const { loginWithGoogleAccessToken } = useAuth();
  const { t } = useLanguage();
  const [message, setMessage] = useState<string>(t.auth.googleVerifying);
  const [error, setError] = useState("");

  useEffect(() => {
    const fail = (nextError: string) => {
      window.setTimeout(() => setError(nextError), 0);
    };

    const params = new URLSearchParams(window.location.hash.replace(/^#/, ""));
    const accessToken = params.get("access_token");
    const returnedState = params.get("state");
    const expectedState = window.sessionStorage.getItem("aicoaching.google_oauth_state");
    window.sessionStorage.removeItem("aicoaching.google_oauth_state");

    if (params.get("error")) {
      fail(params.get("error_description") || params.get("error") || t.auth.googleCanceled);
      return;
    }

    if (!accessToken) {
      fail(t.auth.googleNoAccessToken);
      return;
    }

    if (!expectedState || returnedState !== expectedState) {
      fail(t.auth.googleInvalidState);
      return;
    }

    loginWithGoogleAccessToken(accessToken)
      .then(() => {
        setMessage(t.auth.googleSuccess);
        router.replace("/analysis");
        router.refresh();
      })
      .catch((err) => {
        fail(err instanceof Error ? err.message : t.auth.googleTokenFailed);
      });
  }, [loginWithGoogleAccessToken, router, t]);

  return (
    <main className="min-h-screen bg-background px-5 py-24 text-on-surface">
      <section className="mx-auto max-w-xl rounded-3xl border border-outline-variant bg-white p-8 shadow-sm">
        <Link href="/" className="font-bold text-primary">{t.common.appName}</Link>
        <h1 className="mt-8 text-3xl font-bold">Google login</h1>
        {error ? (
          <>
            <p className="mt-4 rounded-xl border border-error/30 bg-error-container p-4 text-on-error-container">{error}</p>
            <Link href="/login" className="mt-6 inline-flex rounded-xl bg-primary px-5 py-3 font-semibold text-primary-foreground">
              {t.auth.backToLogin}
            </Link>
          </>
        ) : (
          <p className="mt-4 text-on-surface-variant">{message}</p>
        )}
      </section>
    </main>
  );
}
