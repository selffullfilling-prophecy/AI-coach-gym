import { useLanguage } from "@/lib/i18n";

export function ProcessingState({ progress, progressLabel }: { progress: number; progressLabel: string }) {
  const { t } = useLanguage();
  const steps = t.analyze.progressSteps.map((label, index) => ({
    label,
    threshold: [10, 30, 50, 65, 86][index],
  }));

  return (
    <section className="rounded-3xl border border-secondary/20 bg-white p-6 shadow-lg shadow-blue-100/70">
      <div className="flex flex-col gap-5 md:flex-row md:items-start md:justify-between">
        <div>
          <span className="text-sm font-semibold text-secondary">{t.analyze.analyzing}</span>
          <h2 className="mt-2 text-2xl font-bold text-on-surface">{progressLabel}</h2>
          <p className="mt-2 max-w-xl text-on-surface-variant">
            {t.analyze.progressMicrocopy}
          </p>
        </div>
        <div className="text-5xl font-bold text-secondary">{Math.round(progress)}%</div>
      </div>

      <div className="mt-6 h-6 overflow-hidden rounded-full bg-surface-container shadow-inner">
        <div
          className="h-full rounded-full bg-gradient-to-r from-secondary to-primary shadow-[0_0_22px_rgba(37,99,235,0.35)] transition-all duration-700"
          style={{ width: `${Math.min(100, Math.max(0, progress))}%` }}
        />
      </div>

      <div className="mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
        {steps.map((step) => {
          const done = progress >= step.threshold;
          const active = !done && progress >= step.threshold - 15;
          return (
            <div
              key={step.label}
              className={`rounded-2xl border p-4 ${
                done
                  ? "border-primary/30 bg-primary-container text-on-primary-container"
                  : active
                    ? "border-secondary/30 bg-secondary-container text-on-secondary-container"
                    : "border-outline-variant bg-surface-container-low text-on-surface-variant"
              }`}
            >
              <span className="material-symbols-outlined text-lg">{done ? "check_circle" : active ? "progress_activity" : "radio_button_unchecked"}</span>
              <p className="mt-2 text-sm font-semibold">{step.label}</p>
            </div>
          );
        })}
      </div>
    </section>
  );
}
