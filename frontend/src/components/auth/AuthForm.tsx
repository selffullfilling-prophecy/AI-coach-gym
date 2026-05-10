"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useEffect, useState } from "react";
import { GoogleSignInButton } from "@/components/auth/GoogleSignInButton";
import { useAuth } from "@/components/auth/AuthProvider";
import { LanguageSwitcher } from "@/components/layout/LanguageSwitcher";
import { useLanguage } from "@/lib/i18n";

type AuthMode = "login" | "register";

export function AuthForm({ mode }: { mode: AuthMode }) {
  const router = useRouter();
  const { isAuthenticated, isReady, login, register } = useAuth();
  const { t } = useLanguage();
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const isRegister = mode === "register";

  useEffect(() => {
    if (isReady && isAuthenticated) {
      router.replace("/analysis");
    }
  }, [isAuthenticated, isReady, router]);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError("");
    setIsSubmitting(true);

    try {
      if (isRegister) {
        await register({ username, email, password });
      } else {
        await login({ username, password });
      }
      router.replace("/analysis");
      router.refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : t.auth.cannotAuth);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <main className="min-h-screen bg-background px-5 py-10 text-on-surface">
      <div className="mx-auto grid min-h-[calc(100vh-80px)] max-w-6xl items-center gap-8 lg:grid-cols-[0.95fr_1.05fr]">
        <section className="order-2 rounded-3xl border border-outline-variant bg-white p-8 shadow-sm lg:order-1">
          <div className="flex items-center justify-between gap-3">
            <Link href="/" className="inline-flex items-center gap-2 font-bold text-on-surface">
              <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-primary text-primary-foreground">AI</span>
              {t.common.appName}
            </Link>
            <LanguageSwitcher />
          </div>
          <h1 className="mt-10 text-3xl font-bold md:text-4xl">
            {isRegister ? t.auth.registerTitle : t.auth.loginTitle}
          </h1>
          <p className="mt-4 text-lg leading-8 text-on-surface-variant">
            {t.auth.introDescription}
          </p>
          <div className="mt-8 grid gap-3">
            {t.auth.benefits.map((item) => (
              <div key={item} className="flex items-center gap-3 rounded-2xl bg-surface-container-low p-4">
                <span className="material-symbols-outlined text-primary">check_circle</span>
                <span className="font-medium">{item}</span>
              </div>
            ))}
          </div>
        </section>

        <section className="order-1 rounded-3xl border border-outline-variant bg-white p-6 shadow-lg shadow-slate-200/70 md:p-8 lg:order-2">
          <div className="mb-8">
            <h2 className="text-2xl font-bold">{isRegister ? t.auth.registerHeading : t.auth.loginHeading}</h2>
            <p className="mt-2 text-on-surface-variant">
              {isRegister ? t.auth.registerDescription : t.auth.loginDescription}
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <label className="block">
              <span className="text-sm font-semibold text-on-surface">{isRegister ? t.auth.username : t.auth.usernameOrEmail}</span>
              <input
                value={username}
                onChange={(event) => setUsername(event.target.value)}
                autoComplete="username"
                className="mt-2 w-full rounded-xl border border-outline-variant bg-white px-4 py-3 text-on-surface outline-none focus:border-primary focus:ring-2 focus:ring-primary/20"
                placeholder={isRegister ? "athlete01" : "athlete01 / you@example.com"}
                required
              />
            </label>

            {isRegister && (
              <label className="block">
                <span className="text-sm font-semibold text-on-surface">{t.auth.email}</span>
                <input
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  autoComplete="email"
                  type="email"
                  className="mt-2 w-full rounded-xl border border-outline-variant bg-white px-4 py-3 text-on-surface outline-none focus:border-primary focus:ring-2 focus:ring-primary/20"
                  placeholder="you@example.com"
                />
              </label>
            )}

            <label className="block">
              <span className="text-sm font-semibold text-on-surface">{t.auth.password}</span>
              <input
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                autoComplete={isRegister ? "new-password" : "current-password"}
                type="password"
                className="mt-2 w-full rounded-xl border border-outline-variant bg-white px-4 py-3 text-on-surface outline-none focus:border-primary focus:ring-2 focus:ring-primary/20"
                placeholder={t.auth.passwordPlaceholder}
                required
                minLength={6}
              />
            </label>

            {error && (
              <div className="rounded-xl border border-error/30 bg-error-container px-4 py-3 text-sm text-on-error-container">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full rounded-xl bg-primary px-5 py-3 font-semibold text-primary-foreground hover:bg-primary-fixed disabled:cursor-not-allowed disabled:opacity-60"
            >
              {isSubmitting ? t.auth.submitting : isRegister ? t.auth.createAccount : t.auth.signIn}
            </button>
          </form>

          <div className="my-6 flex items-center gap-3 text-on-surface-variant">
            <div className="h-px flex-1 bg-outline-variant" />
            <span className="text-sm">{t.auth.or}</span>
            <div className="h-px flex-1 bg-outline-variant" />
          </div>

          <GoogleSignInButton />

          <p className="mt-8 text-center text-on-surface-variant">
            {isRegister ? t.auth.haveAccount : t.auth.noAccount}{" "}
            <Link href={isRegister ? "/login" : "/register"} className="font-semibold text-primary hover:text-primary-fixed">
              {isRegister ? t.auth.signIn : t.auth.signUp}
            </Link>
          </p>
        </section>
      </div>
    </main>
  );
}
