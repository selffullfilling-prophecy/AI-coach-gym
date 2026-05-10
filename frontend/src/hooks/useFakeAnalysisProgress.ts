"use client";

import { useEffect, useMemo, useState } from "react";
import { useLanguage } from "@/lib/i18n";

export function useFakeAnalysisProgress(isAnalyzing: boolean, isDone: boolean, hasError: boolean) {
  const [progress, setProgress] = useState(0);
  const { t } = useLanguage();

  useEffect(() => {
    if (!isAnalyzing) {
      const timeout = window.setTimeout(() => setProgress(isDone ? 100 : 0), 0);
      return () => window.clearTimeout(timeout);
    }
    if (hasError) return;

    const startTimeout = window.setTimeout(() => {
      setProgress((current) => Math.max(current, 8));
    }, 0);
    const interval = window.setInterval(() => {
      setProgress((current) => {
        if (current >= 92) return 92;
        const increment = current < 40 ? 4 : current < 75 ? 3 : 1;
        return Math.min(92, current + increment);
      });
    }, 1500);

    return () => {
      window.clearTimeout(startTimeout);
      window.clearInterval(interval);
    };
  }, [hasError, isAnalyzing, isDone]);

  useEffect(() => {
    if (isDone) {
      const timeout = window.setTimeout(() => setProgress(100), 0);
      return () => window.clearTimeout(timeout);
    }
  }, [isDone]);

  const label = useMemo(() => {
    const progressSteps = [
      { at: 8, label: t.analyze.progressLabels.preparing },
      { at: 15, label: t.analyze.progressLabels.checking },
      { at: 24, label: t.analyze.progressLabels.reading },
      { at: 36, label: t.analyze.progressLabels.detecting },
      { at: 50, label: t.analyze.progressLabels.segmenting },
      { at: 64, label: t.analyze.progressLabels.comparing },
      { at: 78, label: t.analyze.progressLabels.issues },
      { at: 86, label: t.analyze.progressLabels.feedback },
      { at: 92, label: t.analyze.progressLabels.finalizing },
    ];
    const active = [...progressSteps].reverse().find((step) => progress >= step.at);
    return progress === 100 ? t.analyze.progressLabels.done : active?.label || t.analyze.progressLabels.preparing;
  }, [progress, t]);

  return { progress, label };
}
