"use client";

import Link from "next/link";
import { useAuth } from "@/components/auth/AuthProvider";
import { LanguageSwitcher } from "@/components/layout/LanguageSwitcher";
import { useLanguage } from "@/lib/i18n";

type AppShellProps = {
  children?: React.ReactNode;
  active?: "home" | "analysis";
  className?: string;
};

export function AppShell({ children, active, className = "" }: AppShellProps) {
  const { user, isAuthenticated, logout } = useAuth();
  const { t } = useLanguage();

  return (
    <div className="min-h-screen bg-background text-on-surface">
      <header className="sticky top-0 z-50 border-b border-outline-variant bg-white/95 backdrop-blur">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-5">
          <Link href="/" className="flex items-center gap-2 font-bold text-on-surface">
            <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-primary text-primary-foreground">
              AI
            </span>
            <span>{t.common.appName}</span>
          </Link>

          <nav className="hidden items-center gap-6 text-sm font-medium text-on-surface-variant md:flex">
            <Link className={active === "home" ? "text-primary" : "hover:text-primary"} href="/">
              {t.nav.home}
            </Link>
            <Link className={active === "analysis" ? "text-primary" : "hover:text-primary"} href="/analysis">
              {t.nav.analyze}
            </Link>
          </nav>

          <div className="flex items-center gap-3">
            <LanguageSwitcher />
            {isAuthenticated ? (
              <>
                <div className="hidden text-right sm:block">
                  <div className="text-sm font-semibold text-on-surface">{user?.display_name || user?.username}</div>
                  <div className="text-xs text-on-surface-variant">{user?.role}</div>
                </div>
                <button
                  type="button"
                  onClick={logout}
                  className="rounded-xl border border-outline-variant bg-white px-3 py-2 text-sm font-semibold text-on-surface-variant hover:border-primary hover:text-primary"
                >
                  {t.nav.logout}
                </button>
              </>
            ) : (
              <>
                <Link href="/login" className="text-sm font-semibold text-on-surface-variant hover:text-primary">
                  {t.nav.login}
                </Link>
                <Link href="/register" className="rounded-xl bg-primary px-4 py-2 text-sm font-semibold text-primary-foreground hover:bg-primary-fixed">
                  {t.nav.register}
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      <main className={className}>{children}</main>

      <footer className="border-t border-outline-variant bg-white">
        <div className="mx-auto flex max-w-6xl flex-col gap-2 px-5 py-6 text-sm text-on-surface-variant sm:flex-row sm:items-center sm:justify-between">
          <span className="font-semibold text-on-surface">{t.common.appName}</span>
          <span>{t.home.eyebrow}</span>
        </div>
      </footer>
    </div>
  );
}
