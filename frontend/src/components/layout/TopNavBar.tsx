"use client";

import Image from "next/image";
import Link from "next/link";
import { useAuth } from "@/components/auth/AuthProvider";

export function TopNavBar() {
  const { user, isAuthenticated, logout } = useAuth();

  return (
    <nav className="fixed top-0 left-0 w-full z-40 flex justify-between items-center px-margin-mobile md:px-margin-desktop h-20 bg-surface/70 backdrop-blur-xl text-primary font-headline-lg border-b border-white/10 lg:pl-[calc(16rem+40px)]">
      <div className="flex items-center gap-gutter">
        <Link href="/" className="font-display-lg text-2xl tracking-tighter text-primary lg:hidden">AICoaching</Link>
      </div>
      <div className="flex items-center gap-gutter">
        {isAuthenticated ? (
          <>
            <div className="hidden sm:block text-right">
              <div className="text-sm font-bold text-on-surface">{user?.display_name || user?.username}</div>
              <div className="font-data text-label-caps text-secondary">{user?.role}</div>
            </div>
            <button
              type="button"
              onClick={logout}
              className="rounded border border-white/10 px-3 py-2 font-data text-label-caps text-on-surface-variant hover:border-primary hover:text-primary"
            >
              LOGOUT
            </button>
            <div className="w-10 h-10 rounded-full border border-primary ml-1 bg-surface-container-high flex items-center justify-center overflow-hidden">
              {user?.avatar_url ? (
                <Image src={user.avatar_url} alt={user.display_name || user.username} width={40} height={40} className="h-full w-full object-cover" unoptimized />
              ) : (
                <span className="material-symbols-outlined text-on-surface-variant">person</span>
              )}
            </div>
          </>
        ) : (
          <div className="flex items-center gap-3">
            <Link href="/login" className="font-data text-label-caps text-on-surface-variant hover:text-primary">LOGIN</Link>
            <Link href="/register" className="rounded bg-primary px-4 py-2 font-data text-label-caps text-on-primary hover:bg-primary-fixed">REGISTER</Link>
          </div>
        )}
      </div>
    </nav>
  );
}
