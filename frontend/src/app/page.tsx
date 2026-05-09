import Image from "next/image";
import Link from "next/link";

export default function Home() {
  return (
    <>
      {/* TopNavBar Component */}
      <header className="fixed top-0 w-full z-50 flex justify-between items-center px-margin-mobile md:px-margin-desktop h-20 bg-surface/70 backdrop-blur-xl border-b border-white/10">
        <div className="flex items-center gap-8">
          <span className="font-display text-display-lg tracking-tighter text-primary">
            <Link href="/">AICoaching</Link>
          </span>
          <nav className="hidden md:flex gap-6">
            <Link className="text-on-surface-variant font-body text-body-md hover:text-primary transition-colors duration-300" href="#">Dashboard</Link>
            <Link className="text-on-surface-variant font-body text-body-md hover:text-primary transition-colors duration-300" href="/analysis">Analysis</Link>
            <Link className="text-on-surface-variant font-body text-body-md hover:text-primary transition-colors duration-300" href="#">Library</Link>
          </nav>
        </div>
        <div className="flex items-center gap-6">
          <div className="hidden md:flex items-center text-on-surface-variant">
            <span className="material-symbols-outlined mr-2">search</span>
            <span className="font-data text-label-caps opacity-50">CMD+K</span>
          </div>
          <Link href="/analysis" className="bg-primary text-on-primary font-data text-label-caps px-6 py-3 rounded hover:bg-primary-fixed transition-colors">START DRILL</Link>
          <Link href="/login" className="font-data text-label-caps text-on-surface-variant hover:text-primary transition-colors">LOGIN</Link>
          <Link href="/register" className="hidden sm:inline-flex border border-white/10 text-on-surface-variant font-data text-label-caps px-4 py-3 rounded hover:border-primary hover:text-primary transition-colors">REGISTER</Link>
          <div className="flex gap-4 text-on-surface-variant">
            <button className="hover:text-primary transition-colors"><span className="material-symbols-outlined">settings</span></button>
            <button className="hover:text-primary transition-colors"><span className="material-symbols-outlined">notifications</span></button>
          </div>
          <div className="w-10 h-10 rounded-full border border-secondary overflow-hidden ml-2">
            <Image alt="User profile" className="w-full h-full object-cover" src="https://lh3.googleusercontent.com/aida-public/AB6AXuAjDMLlZuJcF5_hDeuzm-0iIxPMuAYSc166bynxo4S_tHTHQsFSEfyrqDddqHCyd0Bu1JE84qcWmwIDW1SlesaaTzFZoqVuPUwrAorCp9Bk7uF5kiVDhYPmbAOhY-dCrDGLi6R6R28pHhhNT6hqxi2FyMXTrgPIRXSPN5ElKJmOMBMZ-xEgU9frPq2HjrfyYDDIFgo7A8X5MNc9JaiJsFs2yiZ6i4hWW5CfpYL-62bQzj1n5EXN5AXb8Od0qWWprAdt7keXGqjvvKvx" width={40} height={40} unoptimized />
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-grow pt-20">
        {/* Hero Section */}
        <section className="relative min-h-[921px] flex items-center justify-center px-margin-mobile md:px-margin-desktop overflow-hidden border-b border-white/5">
          {/* Background Image with Overlay */}
          <div className="absolute inset-0 z-0">
            <Image alt="Hero background" className="w-full h-full object-cover opacity-30 mix-blend-luminosity" src="https://lh3.googleusercontent.com/aida-public/AB6AXuCNuV31taerq96tbsiTUIyotrNKeFF-XqAQ_zaFJzwgUPnFRlwV5IRDlW-4A7Pvlr5mSBopyzMHOTqQ4IQQetdLkYstROZ0vVj5AztJgLqj64e7wpBNRrPn18D2B4pmiyPLX6GONQHxh9zVi_OBphITPen_aZF7jhZMSeYEIACvnXi1DJEnk5MP2fF5fAtxBYWYioA9UyuHSYkBsmTe-RCYq8MVNRTpQnC1L8-XGEEjuut8rREqlxMSkoRWi12v8ZfGxzpNSUpWfWLZ" fill unoptimized />
            <div className="absolute inset-0 bg-gradient-to-t from-background via-background/80 to-transparent"></div>
          </div>

          <div className="relative z-10 w-full max-w-7xl mx-auto flex flex-col md:flex-row items-center gap-12">
            {/* Text Content */}
            <div className="flex-1 text-center md:text-left space-y-6">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-surface-container-highest/50 border border-secondary/30 backdrop-blur-md">
                <div className="w-2 h-2 rounded-full bg-primary shadow-[0_0_8px_#4be277]"></div>
                <span className="font-data text-label-caps text-secondary">MATCH-POSE TECH V2.0 ONLINE</span>
              </div>
              <h1 className="font-display text-display-lg text-on-surface">
                Your AI <br />
                <span className="text-primary">Personal Trainer</span>
              </h1>
              <p className="font-body text-body-md text-on-surface-variant max-w-xl mx-auto md:mx-0">
                Experience edge-to-edge biomechanical analysis in real-time. Our glassmorphic HUD overlays skeletal tracking onto your live drills, turning pure data into elite performance.
              </p>
              <div className="pt-4 flex flex-col sm:flex-row items-center gap-4 justify-center md:justify-start">
                <Link href="/analysis" className="bg-primary text-on-primary font-display text-[20px] font-bold px-8 py-4 rounded shadow-[0_0_20px_rgba(75,226,119,0.3)] hover:shadow-[0_0_30px_rgba(75,226,119,0.5)] transition-shadow inline-block text-center">
                  Start Your Transformation
                </Link>
              </div>
            </div>

            {/* Hero HUD Graphic */}
            <div className="flex-1 relative w-full aspect-square max-w-lg mx-auto hidden md:block">
              {/* Central Reticle/Focus Area */}
              <div className="absolute inset-8 border border-secondary/20 rounded-full flex items-center justify-center">
                <div className="absolute inset-4 border border-secondary/10 rounded-full border-dashed animate-[spin_60s_linear_infinite] hidden"></div>
                <Image alt="HUD Graphic" className="w-3/4 h-3/4 object-cover rounded-full mix-blend-screen opacity-80" src="https://lh3.googleusercontent.com/aida-public/AB6AXuBJ_MrHyrOUyytdqLtHP-YvW69M0fG3wIdbRogRKLvkJC_FxONhXkuZE7EYLnzsc3Nyr20sXXPUzPjklrt77ZMziX_SOQFhbWPR0X8b0Tc8KJ9HySJ4ss73BQDQbjj2_GzSJHaQcqne9IfLVdNr379H1_XbiXNv7yHm1Neb0uxa3PGTpSVhks_szKGBvwqaatO1ftz0qSAqx9bWpEhyb9-zwT9Cqta8ISqlfBbDH0P2XMvVeCzU8lMM7tbJKtO7EOy4iH9NcTcPEkoe" fill unoptimized />
              </div>
              
              {/* Floating Data Cards */}
              <div className="absolute top-10 left-0 glass-panel rounded-lg p-4 shadow-[0_4px_20px_rgba(0,0,0,0.5)]">
                <div className="font-data text-label-caps text-secondary mb-1">SPINE ALIGNMENT</div>
                <div className="font-data text-data-lg text-primary">98.4%</div>
                <div className="w-full bg-surface-container-highest h-1 mt-2 rounded">
                  <div className="bg-primary h-full rounded w-[98%]"></div>
                </div>
              </div>
              
              <div className="absolute bottom-20 right-0 glass-panel rounded-lg p-4">
                <div className="font-data text-label-caps text-on-surface-variant mb-1">FORCE VECTOR</div>
                <div className="flex items-end gap-2">
                  <span className="font-data text-data-lg text-on-surface">4.2</span>
                  <span className="font-data text-data-sm text-secondary pb-1">kN</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Features Grid (Bento Style) */}
        <section className="py-32 px-margin-mobile md:px-margin-desktop bg-surface-container-lowest">
          <div className="max-w-7xl mx-auto">
            <div className="mb-16">
              <h2 className="font-display text-headline-lg-mobile md:text-headline-lg text-on-surface">Precision Across Disciplines</h2>
              <p className="font-body text-body-md text-on-surface-variant mt-2">Real-time telemetrics for every movement vector.</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-12 gap-gutter">
              {/* Feature 1: Push-ups */}
              <div className="md:col-span-8 relative rounded-xl overflow-hidden min-h-[400px] border border-white/10 bg-surface/40 flex items-end p-8 group">
                <Image alt="Push-ups feature" className="absolute inset-0 w-full h-full object-cover opacity-50 group-hover:opacity-60 transition-opacity mix-blend-luminosity" src="https://lh3.googleusercontent.com/aida-public/AB6AXuCob-usQX6fOypUq0h5_VFuYStpX234d0LqQuzym2pfssTNMyruuAhakHdyHPGTXxf8VX7ad1FAkIoPztRxfuCnnJylMM7jAf3Y5jNiaCWm7PF_NIu3Gsbouwi8s42-FdnOuPmMKStRSiynuj2y9HUf0udPu9AM3gxdrbOAAhZDlrgF1VkJrCHiOnyKVG4l4P5htp8hGyJMJ2IDLnETplKvD1-H7AUAY8-g__81iqOn1Z_FuMng-iFMAuyM5dASIHfdA7TeYXUYPe7U" fill unoptimized />
                <div className="absolute inset-0 bg-gradient-to-t from-background via-background/40 to-transparent"></div>
                <div className="relative z-10 w-full flex flex-col md:flex-row justify-between items-end gap-6">
                  <div>
                    <h3 className="font-display text-[24px] font-bold text-on-surface mb-2">Form Corrector: Push-ups</h3>
                    <p className="font-body text-body-md text-on-surface-variant max-w-md">Instantly identifies lumbar hyperextension and elbow flaring using depth-map AI processing.</p>
                  </div>
                  <div className="bg-surface-container/80 backdrop-blur-xl border border-secondary p-4 rounded-lg flex gap-6 w-full md:w-auto">
                    <div>
                      <div className="font-data text-label-caps text-secondary">ELBOW ANGLE</div>
                      <div className="font-data text-data-lg text-primary mt-1">45°</div>
                    </div>
                    <div className="w-[1px] bg-white/10"></div>
                    <div>
                      <div className="font-data text-label-caps text-secondary">REP COUNT</div>
                      <div className="font-data text-data-lg text-on-surface mt-1">24</div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Feature 2: Taekwondo */}
              <div className="md:col-span-4 relative rounded-xl overflow-hidden min-h-[400px] border border-white/10 bg-surface/40 p-8 flex flex-col justify-between group">
                <Image alt="Taekwondo feature" className="absolute inset-0 w-full h-full object-cover opacity-40 group-hover:opacity-50 transition-opacity mix-blend-luminosity" src="https://lh3.googleusercontent.com/aida-public/AB6AXuDU6LKS5NX7QlaP_SWGydFRiuN_LTN6se_6FetzMyED63EEnnG2cPuu6eyP4avRY6DZbGQLv05dlZUU5k2uD2wTmaekG0vclmMlonrU4CeaCmx6Ll-OERZqiflh-YioqqA_SETFabc4UZI1Mp3wVjcIaGo8DkgHCN3IiQACyeuHW4KL0q2k91A75_DwzoxHkTdDi0n1toOWNUSEhqrl6uS6j50N4BQl4hyYYIbFXXo4OQ5arOoYOmL4ZJ1KooGINEKuWLibVYI5ygnb" fill unoptimized />
                <div className="absolute inset-0 bg-gradient-to-t from-background/90 to-background/20"></div>
                <div className="relative z-10 flex justify-end">
                  <div className="w-12 h-12 rounded-full bg-surface-container flex items-center justify-center border border-white/10">
                    <span className="material-symbols-outlined text-secondary">speed</span>
                  </div>
                </div>
                <div className="relative z-10">
                  <h3 className="font-display text-[24px] font-bold text-on-surface mb-2">Kinematic Flow: Taekwondo</h3>
                  <p className="font-body text-body-md text-on-surface-variant">Measure strike velocity and hip rotation dynamics frame-by-frame.</p>
                  <Link href="/analysis" className="mt-4 inline-flex items-center gap-2 font-data text-label-caps text-primary border-b border-primary pb-1 hover:text-primary-fixed transition-colors">
                    VIEW ANALYSIS <span className="material-symbols-outlined text-[14px]">arrow_forward</span>
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Social Proof */}
        <section className="py-20 px-margin-mobile md:px-margin-desktop bg-surface border-t border-white/5 relative overflow-hidden">
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-primary/5 rounded-full blur-[100px] pointer-events-none"></div>
          <div className="max-w-7xl mx-auto relative z-10 flex flex-col md:flex-row items-center gap-16">
            <div className="flex-1 space-y-6">
              <span className="font-data text-label-caps text-secondary">ELITE VALIDATION</span>
              <h2 className="font-display text-headline-lg-mobile md:text-headline-lg text-on-surface">&quot;The HUD changes everything.&quot;</h2>
              <p className="font-body text-body-md text-on-surface-variant text-lg">
                &quot;I&apos;ve trained with national squads, but AICoaching sees things my coaches missed. The real-time skeletal overlay feels like a literal cheat code for biomechanics.&quot;
              </p>
              <div className="flex items-center gap-4 pt-4">
                <div className="w-14 h-14 rounded-lg bg-surface-container border border-white/10 overflow-hidden relative">
                  <Image alt="Athlete" className="w-full h-full object-cover" src="https://lh3.googleusercontent.com/aida-public/AB6AXuBBuHEBIs3MTcGTn4enA7lN1n49qWSgs49YHVtBMHH2yW447R7Xkb8_LpelX-OwEWn9v5D7yZga1Z2I5hpsgsBFU01ucyy68SKQzsjtb48zEoZ1mRrQav9lQ_eH6QpGVzEXddfyqwu1qyMiv66pH_wSqan4ZCC3Gpa0_UhmAknwZYMA-mWcwwUVk2QOJ1CqtNofu6YCbkuJSQNNsvfxnTEO5KqJxDxJvQ_poQOzZLUm45LIbAxfaclZh7uHlFCnefFyYaRCMrvrGC6h" fill unoptimized />
                </div>
                <div>
                  <div className="font-data text-data-lg text-[16px] text-on-surface">Marcus T.</div>
                  <div className="font-data text-label-caps text-on-surface-variant">PRO DECATHLETE</div>
                </div>
              </div>
            </div>

            {/* Abstract Data Viz acting as decoration */}
            <div className="flex-1 flex justify-center w-full">
              <div className="grid grid-cols-3 gap-unit w-full max-w-sm opacity-60">
                <div className="h-24 bg-surface-container border border-white/5 rounded relative overflow-hidden">
                  <div className="absolute bottom-0 left-0 w-full bg-secondary h-1/3 blur-sm opacity-50"></div>
                </div>
                <div className="h-24 bg-surface-container border border-white/5 rounded relative overflow-hidden">
                  <div className="absolute bottom-0 left-0 w-full bg-primary h-2/3 blur-sm opacity-50"></div>
                </div>
                <div className="h-24 bg-surface-container border border-white/5 rounded relative overflow-hidden">
                  <div className="absolute bottom-0 left-0 w-full bg-secondary h-1/2 blur-sm opacity-50"></div>
                </div>
                <div className="h-24 bg-surface-container border border-white/5 rounded"></div>
                <div className="h-24 bg-surface-container border border-white/5 rounded relative overflow-hidden">
                  <div className="absolute bottom-0 left-0 w-full bg-primary h-full blur-sm opacity-30"></div>
                </div>
                <div className="h-24 bg-surface-container border border-white/5 rounded"></div>
              </div>
            </div>
          </div>
        </section>
      </main>

      {/* Footer Component */}
      <footer className="w-full flex flex-col md:flex-row justify-between items-center gap-gutter bg-surface-container-lowest text-on-surface font-body text-body-md p-margin-desktop border-t border-outline-variant transition-opacity duration-300">
        <div className="font-display text-[24px] text-primary">AICoaching</div>
        <div className="flex gap-6">
          <Link className="text-on-surface-variant hover:text-secondary-fixed-dim transition-colors" href="#">Privacy</Link>
          <Link className="text-on-surface-variant hover:text-secondary-fixed-dim transition-colors" href="#">Terms</Link>
          <Link className="text-on-surface-variant hover:text-secondary-fixed-dim transition-colors" href="#">API</Link>
          <Link className="text-on-surface-variant hover:text-secondary-fixed-dim transition-colors" href="#">Careers</Link>
        </div>
        <div className="text-on-surface-variant text-sm text-center md:text-right">
          © 2026 AICoaching. Performance Redefined by AI.
        </div>
      </footer>
    </>
  );
}
