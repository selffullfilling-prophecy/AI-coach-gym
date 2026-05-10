"use client";

import Link from "next/link";
import { useCallback, useState } from "react";
import { AnalysisResult } from "@/types/analysis";
import { AppShell } from "@/components/layout/AppShell";
import { VideoSetup } from "@/components/workspace/VideoSetup";
import { ProcessingState } from "@/components/workspace/ProcessingState";
import { PushupResults } from "@/components/pushup/PushupResults";
import { TaekwondoResults } from "@/components/taekwondo/TaekwondoResults";
import { useAuth } from "@/components/auth/AuthProvider";
import { useFakeAnalysisProgress } from "@/hooks/useFakeAnalysisProgress";
import { useLanguage } from "@/lib/i18n";

export default function AnalysisWorkspaceClient({ exerciseType }: { exerciseType: "pushup" | "taekwondo" }) {
  const { isAuthenticated, isReady } = useAuth();
  const { language, t } = useLanguage();
  const [file, setFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [jobId, setJobId] = useState<string | null>(null);
  const [error, setError] = useState("");
  const isAnalyzing = isUploading || isProcessing;
  const { progress, label: progressLabel } = useFakeAnalysisProgress(isAnalyzing, Boolean(result), Boolean(error));

  const startAnalysis = useCallback(async () => {
    if (!file) return;

    setIsUploading(true);
    setError("");
    setResult(null);

    try {
      const formData = new FormData();
      formData.append("file", file);
      formData.append("exercise", exerciseType);
      formData.append("save_artifacts", "true");
      formData.append("enable_vlm_feedback", "false");
      formData.append("language", language);

      const uploadRes = await fetch("/api/analyses", {
        method: "POST",
        body: formData,
      });

      if (!uploadRes.ok) {
        const data = await uploadRes.json().catch(() => ({}));
        throw new Error(data.error || t.analyze.startError);
      }

      const jobData = await uploadRes.json();
      const newJobId = jobData.job_id;
      setJobId(newJobId);

      setIsUploading(false);
      setIsProcessing(true);

      const pollInterval = window.setInterval(async () => {
        try {
          const pollRes = await fetch(`/api/analyses/${newJobId}`);
          if (!pollRes.ok) throw new Error(t.analyze.pollError);

          const pollData = await pollRes.json();

          if (pollData.status === "succeeded") {
            window.clearInterval(pollInterval);
            setResult(pollData.result);
            setIsProcessing(false);
          } else if (pollData.status === "failed") {
            window.clearInterval(pollInterval);
            setIsProcessing(false);
            throw new Error(pollData.error || t.analyze.backendFailed);
          }
        } catch (err: unknown) {
          window.clearInterval(pollInterval);
          setIsProcessing(false);
          setError(err instanceof Error ? err.message : t.analyze.trackingError);
        }
      }, 1000);
    } catch (err: unknown) {
      setIsUploading(false);
      setIsProcessing(false);
      setError(err instanceof Error ? err.message : t.analyze.genericError);
    }
  }, [file, exerciseType, language, t]);

  const resetVideo = (nextFile: File | null) => {
    setFile(nextFile);
    setResult(null);
    setJobId(null);
    setError("");
  };

  if (!isReady) {
    return (
      <AppShell active="analysis">
        <section className="mx-auto max-w-6xl px-5 py-12">
          <div className="rounded-3xl border border-outline-variant bg-white p-8 text-on-surface-variant">
            {t.auth.checkingSession}
          </div>
        </section>
      </AppShell>
    );
  }

  if (!isAuthenticated) {
    return (
      <AppShell active="analysis">
        <section className="mx-auto flex min-h-[calc(100vh-220px)] max-w-6xl items-center justify-center px-5 py-12">
          <div className="max-w-2xl rounded-3xl border border-outline-variant bg-white p-8 text-center shadow-sm">
            <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-secondary-container text-secondary">
              <span className="material-symbols-outlined">lock</span>
            </div>
            <h1 className="mt-5 text-3xl font-bold text-on-surface">{t.auth.loginRequiredTitle}</h1>
            <p className="mt-3 text-on-surface-variant">
              {t.auth.loginRequiredDescription}
            </p>
            <div className="mt-6 flex flex-col justify-center gap-3 sm:flex-row">
              <Link href="/login" className="rounded-xl bg-primary px-5 py-3 text-center font-semibold text-primary-foreground hover:bg-primary-fixed">
                {t.auth.signIn}
              </Link>
              <Link href="/register" className="rounded-xl border border-outline-variant px-5 py-3 text-center font-semibold text-on-surface hover:border-primary hover:text-primary">
                {t.auth.signUp}
              </Link>
            </div>
          </div>
        </section>
      </AppShell>
    );
  }

  return (
    <AppShell active="analysis">
      <section className="mx-auto max-w-6xl space-y-8 px-5 py-10">
        <header>
          <Link href="/analysis" className="text-sm font-semibold text-primary hover:text-primary-fixed">
            {t.analyze.backToCatalog}
          </Link>
          <h1 className="mt-4 text-3xl font-bold text-on-surface md:text-4xl">
            {exerciseType === "pushup" ? t.analyze.pushupTitle : t.analyze.taekwondoTitle}
          </h1>
          <p className="mt-3 max-w-2xl text-lg text-on-surface-variant">
            {t.analyze.subtitle}
          </p>
        </header>

        <div className="grid gap-3 md:grid-cols-3">
          {[t.analyze.stepSample, t.analyze.stepUpload, t.analyze.stepResult].map((step, index) => (
            <div key={step} className="rounded-2xl border border-outline-variant bg-white p-4">
              <div className="text-sm font-semibold text-primary">{index + 1}</div>
              <div className="mt-1 font-semibold">{step}</div>
            </div>
          ))}
        </div>

        <VideoSetup
          exerciseType={exerciseType}
          file={file}
          setFile={resetVideo}
          isProcessing={isProcessing}
          isUploading={isUploading}
          startAnalysis={startAnalysis}
        />

        {isAnalyzing && <ProcessingState progress={progress} progressLabel={progressLabel} />}

        {error && (
          <div className="rounded-3xl border border-error/30 bg-error-container p-6 text-on-error-container">
            <div className="flex items-start gap-3">
              <span className="material-symbols-outlined">error</span>
              <div>
                <h2 className="font-bold">{t.analyze.errorTitle}</h2>
                <p className="mt-2 text-sm">{error}</p>
                <p className="mt-3 text-sm">
                  {t.analyze.errorTip}
                </p>
              </div>
            </div>
          </div>
        )}

        {result && (
          <div className="animate-in fade-in slide-in-from-bottom-4 duration-500">
            {exerciseType === "pushup" ? (
              <PushupResults result={result} setFile={resetVideo} />
            ) : (
              <TaekwondoResults result={result} setFile={resetVideo} jobId={jobId} />
            )}
          </div>
        )}
      </section>
    </AppShell>
  );
}
