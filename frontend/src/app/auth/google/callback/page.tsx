"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { useAuth } from "@/components/auth/AuthProvider";

export default function GoogleCallbackPage() {
  const router = useRouter();
  const { loginWithGoogleAccessToken } = useAuth();
  const [message, setMessage] = useState("Đang xác thực Google...");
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
      fail(params.get("error_description") || params.get("error") || "Google login bị hủy.");
      return;
    }

    if (!accessToken) {
      fail("Google không trả access token.");
      return;
    }

    if (!expectedState || returnedState !== expectedState) {
      fail("OAuth state không hợp lệ. Hãy thử đăng nhập lại.");
      return;
    }

    loginWithGoogleAccessToken(accessToken)
      .then(() => {
        setMessage("Đăng nhập Google thành công. Đang chuyển trang...");
        router.replace("/analysis");
      })
      .catch((err) => {
        fail(err instanceof Error ? err.message : "Không thể xác thực Google token.");
      });
  }, [loginWithGoogleAccessToken, router]);

  return (
    <main className="min-h-screen bg-background px-margin-mobile py-24 text-on-surface md:px-margin-desktop">
      <section className="mx-auto max-w-xl rounded-xl border border-white/10 bg-surface-container-lowest p-8">
        <Link href="/" className="font-display text-2xl text-primary">AICoaching</Link>
        <h1 className="mt-8 font-display text-headline-lg-mobile md:text-headline-lg">Google login</h1>
        {error ? (
          <>
            <p className="mt-4 rounded border border-error/40 bg-error/10 p-4 text-error">{error}</p>
            <Link href="/login" className="mt-6 inline-flex rounded bg-primary px-5 py-3 font-data text-label-caps text-on-primary">
              BACK TO LOGIN
            </Link>
          </>
        ) : (
          <p className="mt-4 text-on-surface-variant">{message}</p>
        )}
      </section>
    </main>
  );
}
