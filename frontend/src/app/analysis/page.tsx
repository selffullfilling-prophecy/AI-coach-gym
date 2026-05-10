"use client";

import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { useLanguage } from "@/lib/i18n";

export default function AnalysisCatalogPage() {
  const { t } = useLanguage();
  const exercises = [
    {
      href: "/analysis/pushup",
      title: t.analyze.exercisePushup,
      description: t.analyze.exercisePushupDescription,
      badge: t.analyze.exercisePushupBadge,
      icon: "fitness_center",
    },
    {
      href: "/analysis/taekwondo",
      title: t.analyze.exerciseTaekwondo,
      description: t.analyze.exerciseTaekwondoDescription,
      badge: t.analyze.exerciseTaekwondoBadge,
      icon: "sports_martial_arts",
    },
  ];

  return (
    <AppShell active="analysis">
      <section className="mx-auto max-w-6xl px-5 py-12">
        <div className="max-w-2xl">
          <span className="text-sm font-semibold text-primary">{t.analyze.title}</span>
          <h1 className="mt-3 text-3xl font-bold text-on-surface md:text-4xl">{t.analyze.catalogTitle}</h1>
          <p className="mt-4 text-lg text-on-surface-variant">
            {t.analyze.catalogSubtitle}
          </p>
        </div>

        <div className="mt-10 grid gap-5 md:grid-cols-2">
          {exercises.map((exercise) => (
            <Link
              key={exercise.href}
              href={exercise.href}
              className="group rounded-3xl border border-outline-variant bg-white p-6 shadow-sm hover:border-primary hover:shadow-lg hover:shadow-slate-200/80"
            >
              <div className="flex items-start justify-between gap-4">
                <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-primary-container text-primary">
                  <span className="material-symbols-outlined">{exercise.icon}</span>
                </div>
                <span className="rounded-full bg-surface-container px-3 py-1 text-sm font-semibold text-on-surface-variant">
                  {exercise.badge}
                </span>
              </div>
              <h2 className="mt-8 text-2xl font-bold text-on-surface">{exercise.title}</h2>
              <p className="mt-3 min-h-14 text-on-surface-variant">{exercise.description}</p>
              <div className="mt-8 inline-flex items-center gap-2 font-semibold text-primary">
                {t.analyze.startAnalysis}
                <span className="material-symbols-outlined text-base group-hover:translate-x-1">arrow_forward</span>
              </div>
            </Link>
          ))}
        </div>
      </section>
    </AppShell>
  );
}
