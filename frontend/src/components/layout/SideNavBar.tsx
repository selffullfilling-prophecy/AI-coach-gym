"use client";

import Image from "next/image";
import Link from "next/link";
import { useAuth } from "@/components/auth/AuthProvider";

export function SideNavBar() {
  const { user, isAuthenticated } = useAuth();

  return (
    <aside className="hidden lg:flex flex-col fixed left-0 top-0 h-full py-8 bg-surface-container-lowest/80 backdrop-blur-2xl text-secondary font-label-caps text-label-caps w-64 border-r border-white/5 z-50">
      <div className="px-6 mb-8">
        <span className="font-headline-lg text-primary text-2xl">AICoaching</span>
      </div>
      <div className="px-6 mb-8 flex flex-col items-center">
        <div className="w-20 h-20 rounded-full border-2 border-surface-variant mb-4 bg-surface-container-high overflow-hidden relative">
          {user?.avatar_url ? (
            <Image src={user.avatar_url} alt={user.display_name || user.username} width={80} height={80} className="h-full w-full object-cover" unoptimized />
          ) : (
            <span className="material-symbols-outlined absolute inset-0 flex items-center justify-center text-4xl text-on-surface-variant">person</span>
          )}
        </div>
        <span className="text-on-surface font-body-md font-bold">{isAuthenticated ? user?.display_name || user?.username : "Guest"}</span>
        <span className="text-primary font-data-sm text-data-sm mt-1">{isAuthenticated ? `${user?.role} access` : "Login required"}</span>
      </div>
      <nav className="flex-1 flex flex-col gap-2">
        <Link className="flex items-center gap-4 px-6 py-3 text-on-tertiary-fixed-variant hover:bg-surface-container-highest/50 transition-all duration-200 ease-in-out" href="/"><span className="material-symbols-outlined">home</span>Home</Link>
        <Link className="flex items-center gap-4 px-6 py-3 bg-secondary-container text-on-secondary-container border-l-4 border-secondary transition-all duration-200 ease-in-out" href="/analysis"><span className="material-symbols-outlined">precision_manufacturing</span>AI Analysis</Link>
      </nav>
    </aside>
  );
}
