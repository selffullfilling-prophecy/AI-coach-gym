"use client";

import { Language, useLanguage } from "@/lib/i18n";

const options: Array<{ value: Language; label: string }> = [
  { value: "vi", label: "VI" },
  { value: "en", label: "EN" },
];

export function LanguageSwitcher() {
  const { language, setLanguage, t } = useLanguage();

  return (
    <div className="flex items-center gap-1 rounded-xl border border-outline-variant bg-white p-1" aria-label={t.common.language}>
      {options.map((option) => (
        <button
          key={option.value}
          type="button"
          onClick={() => setLanguage(option.value)}
          className={`rounded-lg px-2.5 py-1.5 text-xs font-bold ${
            language === option.value
              ? "bg-primary text-primary-foreground"
              : "text-on-surface-variant hover:bg-surface-container-low hover:text-on-surface"
          }`}
          aria-pressed={language === option.value}
        >
          {option.label}
        </button>
      ))}
    </div>
  );
}
