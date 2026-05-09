import Link from "next/link";

export function TopNavBar() {
  return (
    <nav className="fixed top-0 left-0 w-full z-40 flex justify-between items-center px-margin-mobile md:px-margin-desktop h-20 bg-surface/70 backdrop-blur-xl text-primary font-headline-lg border-b border-white/10 lg:pl-[calc(16rem+40px)]">
      <div className="flex items-center gap-gutter">
        <Link href="/" className="font-display-lg text-2xl tracking-tighter text-primary lg:hidden">AICoaching</Link>
      </div>
      <div className="flex items-center gap-gutter">
        <div className="w-10 h-10 rounded-full border border-primary ml-4 bg-surface-container-high flex items-center justify-center">
          <span className="material-symbols-outlined text-on-surface-variant">person</span>
        </div>
      </div>
    </nav>
  );
}
