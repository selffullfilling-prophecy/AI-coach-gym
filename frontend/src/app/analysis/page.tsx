import { Metadata } from "next";
import Link from "next/link";
import Image from "next/image";

export const metadata: Metadata = {
  title: "Exercise Catalog | AICoaching",
  description: "Select an exercise drill to begin kinematic analysis.",
};

export default function AnalysisCatalogPage() {
  return (
    <div className="flex flex-col min-h-screen">
      {/* TopNavBar Component */}
      <header className="fixed top-0 w-full z-50 flex justify-between items-center px-margin-mobile md:px-margin-desktop h-20 bg-surface/70 backdrop-blur-xl border-b border-white/10">
        <div className="flex items-center gap-8">
          <span className="font-display text-display-lg tracking-tighter text-primary">
            <Link href="/">AICoaching</Link>
          </span>
          <nav className="hidden md:flex gap-6">
            <Link className="text-on-surface-variant font-body text-body-md hover:text-primary transition-colors duration-300" href="#">Dashboard</Link>
            <Link className="text-on-surface-variant font-body text-body-md text-primary font-bold border-b-2 border-primary pb-1 transition-colors duration-300" href="/analysis">Analysis</Link>
            <Link className="text-on-surface-variant font-body text-body-md hover:text-primary transition-colors duration-300" href="#">Library</Link>
          </nav>
        </div>
        <div className="flex items-center gap-6">
          <div className="hidden md:flex items-center text-on-surface-variant">
            <span className="material-symbols-outlined mr-2">search</span>
            <span className="font-data text-label-caps opacity-50">CMD+K</span>
          </div>
          <div className="flex gap-4 text-on-surface-variant">
            <Link href="/login" className="font-data text-label-caps hover:text-primary transition-colors">LOGIN</Link>
            <button className="hover:text-primary transition-colors"><span className="material-symbols-outlined">settings</span></button>
            <button className="hover:text-primary transition-colors"><span className="material-symbols-outlined">notifications</span></button>
          </div>
          <div className="w-10 h-10 rounded-full border border-secondary overflow-hidden ml-2">
            <Image alt="User profile" className="w-full h-full object-cover" src="https://lh3.googleusercontent.com/aida-public/AB6AXuAjDMLlZuJcF5_hDeuzm-0iIxPMuAYSc166bynxo4S_tHTHQsFSEfyrqDddqHCyd0Bu1JE84qcWmwIDW1SlesaaTzFZoqVuPUwrAorCp9Bk7uF5kiVDhYPmbAOhY-dCrDGLi6R6R28pHhhNT6hqxi2FyMXTrgPIRXSPN5ElKJmOMBMZ-xEgU9frPq2HjrfyYDDIFgo7A8X5MNc9JaiJsFs2yiZ6i4hWW5CfpYL-62bQzj1n5EXN5AXb8Od0qWWprAdt7keXGqjvvKvx" width={40} height={40} unoptimized />
          </div>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="flex-1 pt-32 px-margin-mobile md:px-margin-desktop pb-28 w-full max-w-7xl mx-auto text-on-surface">
        <header className="mb-12">
          <h1 className="font-display text-display-lg text-on-surface mb-2">Select Your Drill</h1>
          <p className="font-body text-body-md text-on-surface-variant text-lg">Choose a discipline to enter the AI analysis workspace.</p>
        </header>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter">
          {/* Push-up Card */}
          <Link href="/analysis/pushup" className="block relative rounded-xl overflow-hidden min-h-[400px] border border-white/10 bg-surface/40 flex items-end p-8 group hover:border-primary/50 transition-colors duration-300">
            <Image alt="Push-ups feature" className="absolute inset-0 w-full h-full object-cover opacity-50 group-hover:opacity-70 group-hover:scale-105 transition-all duration-700 mix-blend-luminosity" src="https://lh3.googleusercontent.com/aida-public/AB6AXuCob-usQX6fOypUq0h5_VFuYStpX234d0LqQuzym2pfssTNMyruuAhakHdyHPGTXxf8VX7ad1FAkIoPztRxfuCnnJylMM7jAf3Y5jNiaCWm7PF_NIu3Gsbouwi8s42-FdnOuPmMKStRSiynuj2y9HUf0udPu9AM3gxdrbOAAhZDlrgF1VkJrCHiOnyKVG4l4P5htp8hGyJMJ2IDLnETplKvD1-H7AUAY8-g__81iqOn1Z_FuMng-iFMAuyM5dASIHfdA7TeYXUYPe7U" fill unoptimized />
            <div className="absolute inset-0 bg-gradient-to-t from-background via-background/60 to-transparent"></div>
            <div className="relative z-10 w-full">
              <h3 className="font-display text-[32px] font-bold text-on-surface mb-2">Push-ups</h3>
              <p className="font-body text-body-md text-on-surface-variant max-w-sm mb-6">Analyze form, count reps, and identify lumbar hyperextension or elbow flaring.</p>
              <div className="inline-flex items-center gap-2 font-data text-label-caps text-primary border-b border-primary pb-1">
                START ANALYSIS <span className="material-symbols-outlined text-[14px] group-hover:translate-x-1 transition-transform">arrow_forward</span>
              </div>
            </div>
          </Link>

          {/* Taekwondo Card */}
          <Link href="/analysis/taekwondo" className="block relative rounded-xl overflow-hidden min-h-[400px] border border-white/10 bg-surface/40 p-8 flex flex-col justify-end group hover:border-secondary/50 transition-colors duration-300">
            <Image alt="Taekwondo feature" className="absolute inset-0 w-full h-full object-cover opacity-40 group-hover:opacity-60 group-hover:scale-105 transition-all duration-700 mix-blend-luminosity" src="https://lh3.googleusercontent.com/aida-public/AB6AXuDU6LKS5NX7QlaP_SWGydFRiuN_LTN6se_6FetzMyED63EEnnG2cPuu6eyP4avRY6DZbGQLv05dlZUU5k2uD2wTmaekG0vclmMlonrU4CeaCmx6Ll-OERZqiflh-YioqqA_SETFabc4UZI1Mp3wVjcIaGo8DkgHCN3IiQACyeuHW4KL0q2k91A75_DwzoxHkTdDi0n1toOWNUSEhqrl6uS6j50N4BQl4hyYYIbFXXo4OQ5arOoYOmL4ZJ1KooGINEKuWLibVYI5ygnb" fill unoptimized />
            <div className="absolute inset-0 bg-gradient-to-t from-background/90 to-background/20"></div>
            <div className="relative z-10">
              <h3 className="font-display text-[32px] font-bold text-on-surface mb-2">Taekwondo</h3>
              <p className="font-body text-body-md text-on-surface-variant max-w-sm mb-6">Compare strike velocity, stance posture, and hip rotation dynamics against expert baselines.</p>
              <div className="inline-flex items-center gap-2 font-data text-label-caps text-secondary border-b border-secondary pb-1">
                START ANALYSIS <span className="material-symbols-outlined text-[14px] group-hover:translate-x-1 transition-transform">arrow_forward</span>
              </div>
            </div>
          </Link>
        </div>
      </main>
    </div>
  );
}
