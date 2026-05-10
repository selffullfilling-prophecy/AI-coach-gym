"use client";

import Link from "next/link";
import { AppShell } from "@/components/layout/AppShell";
import { useLanguage } from "@/lib/i18n";

export default function Home() {
  const { t } = useLanguage();
  const benefits = [
    { title: t.home.benefitMistakesTitle, text: t.home.benefitMistakesText },
    { title: t.home.benefitScoreTitle, text: t.home.benefitScoreText },
    { title: t.home.benefitFeedbackTitle, text: t.home.benefitFeedbackText },
  ];

  return (
    <AppShell active="home">
      <section className="mx-auto grid max-w-6xl gap-10 px-5 py-14 lg:grid-cols-[1.1fr_0.9fr] lg:items-center lg:py-20">
        <div>
          <span className="inline-flex rounded-full bg-primary-container px-4 py-2 text-sm font-semibold text-on-primary-container">
            {t.home.eyebrow}
          </span>
          <h1 className="mt-6 max-w-2xl text-4xl font-bold leading-tight text-on-surface md:text-5xl">
            {t.home.title}
          </h1>
          <p className="mt-5 max-w-xl text-lg leading-8 text-on-surface-variant">
            {t.home.description}
          </p>
          <div className="mt-8 flex flex-col gap-3 sm:flex-row">
            <Link href="/analysis" className="rounded-xl bg-primary px-6 py-3 text-center font-semibold text-primary-foreground hover:bg-primary-fixed">
              {t.home.primaryCta}
            </Link>
            <a href="#how-it-works" className="rounded-xl border border-outline-variant bg-white px-6 py-3 text-center font-semibold text-on-surface hover:border-primary hover:text-primary">
              {t.home.secondaryCta}
            </a>
          </div>
        </div>

        <div className="rounded-3xl border border-outline-variant bg-white p-6 shadow-lg shadow-slate-200/70">
          <div className="flex items-center justify-between border-b border-outline-variant pb-4">
            <div>
              <p className="text-sm font-semibold text-on-surface-variant">{t.home.previewLabel}</p>
              <h2 className="mt-1 text-2xl font-bold">{t.home.previewTitle}</h2>
            </div>
            <span className="rounded-full bg-primary-container px-3 py-1 text-sm font-bold text-on-primary-container">82/100</span>
          </div>
          <div className="mt-6 grid gap-3 sm:grid-cols-3">
            {[
              ["12", t.home.reps],
              ["8", t.home.goodReps],
              ["4", t.home.needFix],
            ].map(([value, label]) => (
              <div key={label} className="rounded-2xl bg-surface-container-low p-4">
                <div className="text-2xl font-bold text-on-surface">{value}</div>
                <div className="text-sm text-on-surface-variant">{label}</div>
              </div>
            ))}
          </div>
          <div className="mt-6 rounded-2xl border border-warning/30 bg-warning/10 p-4">
            <p className="text-sm font-semibold text-on-surface">{t.home.mainIssue}</p>
            <p className="mt-1 text-sm text-on-surface-variant">
              {t.home.issueGuidance}
            </p>
          </div>
          <div className="mt-5 flex gap-2">
            {[82, 76, 88, 64, 91, 79].map((score, index) => (
              <div key={index} className="flex-1">
                <div className="mb-2 h-2 rounded-full bg-surface-container">
                  <div className="h-2 rounded-full bg-primary" style={{ width: `${score}%` }} />
                </div>
                <div className="text-center text-xs text-on-surface-variant">{index + 1}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="bg-white py-14">
        <div className="mx-auto max-w-6xl px-5">
          <div className="grid gap-4 md:grid-cols-3">
            {benefits.map((benefit) => (
              <div key={benefit.title} className="rounded-2xl border border-outline-variant bg-white p-6 shadow-sm">
                <h3 className="text-lg font-bold">{benefit.title}</h3>
                <p className="mt-3 text-on-surface-variant">{benefit.text}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section id="how-it-works" className="mx-auto max-w-6xl px-5 py-14">
        <h2 className="text-3xl font-bold">{t.home.howTitle}</h2>
        <div className="mt-8 grid gap-4 md:grid-cols-4">
          {t.home.steps.map((step, index) => (
            <div key={step} className="rounded-2xl border border-outline-variant bg-white p-5">
              <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-full bg-secondary-container font-bold text-on-secondary-container">
                {index + 1}
              </div>
              <p className="font-semibold">{step}</p>
            </div>
          ))}
        </div>
        <div className="mt-10 rounded-3xl bg-primary px-6 py-8 text-primary-foreground sm:flex sm:items-center sm:justify-between">
          <div>
            <h3 className="text-2xl font-bold">{t.home.finalCtaTitle}</h3>
            <p className="mt-2 text-primary-foreground/90">{t.home.finalCtaText}</p>
          </div>
          <Link href="/analysis" className="mt-5 inline-flex rounded-xl bg-white px-5 py-3 font-semibold text-primary sm:mt-0">
            {t.home.finalCtaButton}
          </Link>
        </div>
      </section>
    </AppShell>
  );
}
