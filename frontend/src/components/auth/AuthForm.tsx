"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import { GoogleSignInButton } from "@/components/auth/GoogleSignInButton";
import { useAuth } from "@/components/auth/AuthProvider";

type AuthMode = "login" | "register";

export function AuthForm({ mode }: { mode: AuthMode }) {
  const router = useRouter();
  const { login, register } = useAuth();
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const isRegister = mode === "register";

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
      router.push("/analysis");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Không thể xác thực tài khoản.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <main className="min-h-screen px-margin-mobile md:px-margin-desktop py-24 flex items-center justify-center bg-background text-on-surface">
      <section className="w-full max-w-[1120px] grid lg:grid-cols-[1fr_460px] gap-10 items-stretch">
        <div className="hidden lg:flex relative overflow-hidden rounded-xl border border-white/10 bg-surface-container-low p-10 flex-col justify-between">
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_20%_20%,rgba(75,226,119,0.18),transparent_32%),radial-gradient(circle_at_80%_60%,rgba(76,215,246,0.14),transparent_30%)]" />
          <div className="relative">
            <Link href="/" className="font-display text-3xl text-primary">AICoaching</Link>
            <h1 className="mt-16 font-display text-display-lg leading-tight">
              Secure access for video analysis.
            </h1>
            <p className="mt-5 max-w-xl text-on-surface-variant text-body-md">
              Đăng nhập để lưu phiên làm việc, phân quyền admin/user và chuẩn bị cho dashboard cá nhân.
            </p>
          </div>
          <div className="relative grid grid-cols-3 gap-3 text-center font-data text-label-caps text-on-surface-variant">
            <div className="rounded border border-white/10 bg-surface/70 p-4">
              <div className="text-primary text-data-lg">JWT</div>
              SESSION
            </div>
            <div className="rounded border border-white/10 bg-surface/70 p-4">
              <div className="text-secondary text-data-lg">2</div>
              ROLES
            </div>
            <div className="rounded border border-white/10 bg-surface/70 p-4">
              <div className="text-primary text-data-lg">G</div>
              GOOGLE
            </div>
          </div>
        </div>

        <div className="rounded-xl border border-white/10 bg-surface-container-lowest p-6 md:p-8 shadow-2xl">
          <div className="mb-8">
            <Link href="/" className="font-display text-2xl text-primary lg:hidden">AICoaching</Link>
            <h2 className="mt-4 font-display text-headline-lg-mobile md:text-headline-lg">
              {isRegister ? "Tạo tài khoản" : "Đăng nhập"}
            </h2>
            <p className="mt-2 text-on-surface-variant">
              {isRegister ? "Đăng ký tài khoản user để bắt đầu phân tích video." : "Dùng tài khoản thường hoặc Google để tiếp tục."}
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <label className="block">
              <span className="font-data text-label-caps text-secondary">USERNAME</span>
              <input
                value={username}
                onChange={(event) => setUsername(event.target.value)}
                autoComplete="username"
                className="mt-2 w-full rounded border border-white/10 bg-surface-container px-4 py-3 text-on-surface outline-none focus:border-primary"
                placeholder="athlete01"
                required
              />
            </label>

            {isRegister && (
              <label className="block">
                <span className="font-data text-label-caps text-secondary">EMAIL</span>
                <input
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  autoComplete="email"
                  type="email"
                  className="mt-2 w-full rounded border border-white/10 bg-surface-container px-4 py-3 text-on-surface outline-none focus:border-primary"
                  placeholder="you@example.com"
                />
              </label>
            )}

            <label className="block">
              <span className="font-data text-label-caps text-secondary">PASSWORD</span>
              <input
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                autoComplete={isRegister ? "new-password" : "current-password"}
                type="password"
                className="mt-2 w-full rounded border border-white/10 bg-surface-container px-4 py-3 text-on-surface outline-none focus:border-primary"
                placeholder="••••••••"
                required
                minLength={6}
              />
            </label>

            {error && (
              <div className="rounded border border-error/40 bg-error/10 px-4 py-3 text-sm text-error">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full rounded bg-primary px-5 py-3 font-data text-label-caps text-on-primary transition-colors hover:bg-primary-fixed disabled:cursor-not-allowed disabled:opacity-60"
            >
              {isSubmitting ? "PROCESSING..." : isRegister ? "CREATE ACCOUNT" : "LOGIN"}
            </button>
          </form>

          <div className="my-6 flex items-center gap-3 text-on-surface-variant">
            <div className="h-px flex-1 bg-white/10" />
            <span className="font-data text-label-caps">OR</span>
            <div className="h-px flex-1 bg-white/10" />
          </div>

          <GoogleSignInButton />

          <p className="mt-8 text-center text-on-surface-variant">
            {isRegister ? "Đã có tài khoản?" : "Chưa có tài khoản?"}{" "}
            <Link href={isRegister ? "/login" : "/register"} className="text-primary hover:text-primary-fixed">
              {isRegister ? "Đăng nhập" : "Đăng ký"}
            </Link>
          </p>
        </div>
      </section>
    </main>
  );
}
