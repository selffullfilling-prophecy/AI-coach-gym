"use client";

import { useState, useCallback } from "react";
import { AnalysisResult } from "@/types/analysis";
import { SideNavBar } from "@/components/layout/SideNavBar";
import { TopNavBar } from "@/components/layout/TopNavBar";
import { VideoSetup } from "@/components/workspace/VideoSetup";
import { ProcessingState } from "@/components/workspace/ProcessingState";
import { PushupResults } from "@/components/pushup/PushupResults";
import { TaekwondoResults } from "@/components/taekwondo/TaekwondoResults";
import { useAuth } from "@/components/auth/AuthProvider";
import Link from "next/link";

export default function AnalysisWorkspaceClient({ exerciseType }: { exerciseType: "pushup" | "taekwondo" }) {
  const { isAuthenticated, isReady } = useAuth();
  const [file, setFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [progressLabel, setProgressLabel] = useState("");
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [jobId, setJobId] = useState<string | null>(null);
  const [error, setError] = useState("");

  const startAnalysis = useCallback(async () => {
    if (!file) return;

    setIsUploading(true);
    setError("");
    setResult(null);
    setProgressLabel("Uploading video...");

    try {
      const formData = new FormData();
      formData.append("file", file);
      formData.append("exercise", exerciseType);
      formData.append("save_artifacts", "true");
      formData.append("enable_vlm_feedback", "false");

      // Upload to Next.js proxy
      const uploadRes = await fetch("/api/analyses", {
        method: "POST",
        body: formData,
      });

      if (!uploadRes.ok) {
        throw new Error("Failed to start analysis job.");
      }

      const jobData = await uploadRes.json();
      const newJobId = jobData.job_id;
      setJobId(newJobId);

      setIsUploading(false);
      setIsProcessing(true);
      setProgressLabel("Analyzing video...");

      // Poll for results
      const pollInterval = setInterval(async () => {
        try {
          const pollRes = await fetch(`/api/analyses/${newJobId}`);
          if (!pollRes.ok) throw new Error("Failed to poll status.");
          
          const pollData = await pollRes.json();
          
          if (pollData.status === "succeeded") {
            clearInterval(pollInterval);
            setResult(pollData.result);
            setIsProcessing(false);
            setProgressLabel("");
          } else if (pollData.status === "failed") {
            clearInterval(pollInterval);
            throw new Error(pollData.error || "Analysis failed on backend.");
          }
        } catch (err: unknown) {
          clearInterval(pollInterval);
          setIsProcessing(false);
          setError(err instanceof Error ? err.message : "An error occurred during polling.");
        }
      }, 1000);

    } catch (err: unknown) {
      setIsUploading(false);
      setIsProcessing(false);
      setError(err instanceof Error ? err.message : "An error occurred.");
    }
  }, [file, exerciseType]);

  if (!isReady) {
    return (
      <div className="flex-1 pt-24 lg:pl-[calc(16rem+40px)] px-margin-mobile md:px-margin-desktop pb-28 w-full text-on-surface">
        <SideNavBar />
        <TopNavBar />
        <div className="rounded-xl border border-white/10 bg-surface-container-low p-8 text-on-surface-variant">
          Loading session...
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return (
      <div className="flex-1 pt-24 lg:pl-[calc(16rem+40px)] px-margin-mobile md:px-margin-desktop pb-28 w-full text-on-surface">
        <SideNavBar />
        <TopNavBar />
        <section className="max-w-3xl rounded-xl border border-white/10 bg-surface-container-low p-8">
          <span className="font-data text-label-caps text-secondary">AUTH REQUIRED</span>
          <h1 className="mt-3 font-display text-headline-lg-mobile md:text-headline-lg text-on-surface">
            Đăng nhập để sử dụng phân tích video
          </h1>
          <p className="mt-3 text-on-surface-variant">
            Workspace phân tích cần tài khoản để quản lý phiên xử lý, phân quyền user/admin và chuẩn bị lưu lịch sử bài tập.
          </p>
          <div className="mt-6 flex flex-col sm:flex-row gap-3">
            <Link href="/login" className="rounded bg-primary px-5 py-3 text-center font-data text-label-caps text-on-primary hover:bg-primary-fixed">
              LOGIN
            </Link>
            <Link href="/register" className="rounded border border-white/10 px-5 py-3 text-center font-data text-label-caps text-on-surface-variant hover:border-secondary hover:text-secondary">
              REGISTER
            </Link>
          </div>
        </section>
      </div>
    );
  }

  return (
    <div className="flex-1 pt-24 lg:pl-[calc(16rem+40px)] px-margin-mobile md:px-margin-desktop pb-28 lg:pb-margin-desktop w-full max-w-[1920px] mx-auto text-on-surface">
      {/* SideNavBar (Desktop) */}
      <SideNavBar />

      {/* TopNavBar */}
      <TopNavBar />

      {/* Header Section */}
      <header className="mb-8 flex justify-between items-end">
        <div>
          <div className="flex items-center gap-2 mb-2">
            <span className={`w-2 h-2 rounded-full ${result ? "bg-primary shadow-[0_0_8px_theme('colors.primary')]" : isProcessing ? "bg-secondary shadow-[0_0_8px_theme('colors.secondary')] animate-pulse" : "bg-on-surface-variant"}`}></span>
            <span className="text-secondary font-label-caps text-label-caps uppercase tracking-widest">
              {result ? "Analysis Complete" : isProcessing ? "Live Sync Active" : "Workspace Ready"}
            </span>
          </div>
          <h1 className="font-headline-lg text-headline-lg-mobile md:text-headline-lg text-on-surface">Kinematic Drive Analysis</h1>
        </div>
      </header>

      {/* Main Content Area */}
      <div className="flex flex-col gap-6">
        {/* Setup State */}
        <VideoSetup 
          exerciseType={exerciseType}
          file={file}
          setFile={setFile}
          isProcessing={isProcessing}
          isUploading={isUploading}
          startAnalysis={startAnalysis}
        />

        {/* Conditional Processing State */}
        {(isProcessing || isUploading) && (
          <ProcessingState progressLabel={progressLabel} />
        )}

        {/* Conditional Results State */}
        {result && (
          <div className="w-full animate-in fade-in slide-in-from-bottom-4 duration-500">
            {exerciseType === "pushup" ? (
              <PushupResults result={result} setFile={setFile} />
            ) : (
              <TaekwondoResults result={result} setFile={setFile} jobId={jobId} />
            )}
          </div>
        )}

        {/* Error Alert */}
        {error && (
          <div className="mt-4 bg-error/20 border border-error text-error p-4 rounded-xl flex items-center gap-2">
            <span className="material-symbols-outlined">error</span>
            {error}
          </div>
        )}
      </div>
    </div>
  );
}
