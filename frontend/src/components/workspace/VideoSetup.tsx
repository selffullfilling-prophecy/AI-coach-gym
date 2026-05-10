import React, { useMemo, useRef } from "react";
import { useLanguage } from "@/lib/i18n";

type VideoSetupProps = {
  exerciseType: "pushup" | "taekwondo";
  file: File | null;
  setFile: (file: File | null) => void;
  isProcessing: boolean;
  isUploading: boolean;
  startAnalysis: () => void;
};

const sampleVideos = {
  pushup: "/push_up_template.mp4",
  taekwondo: "/video_vo_su.mp4",
};

export function VideoSetup({
  exerciseType,
  file,
  setFile,
  isProcessing,
  isUploading,
  startAnalysis,
}: VideoSetupProps) {
  const { t } = useLanguage();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const previewUrl = useMemo(() => (file ? URL.createObjectURL(file) : ""), [file]);
  const title = exerciseType === "pushup" ? t.analyze.pushupTitle : t.analyze.taekwondoTitle;
  const description = exerciseType === "pushup" ? t.analyze.pushupDescription : t.analyze.taekwondoDescription;

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    if (event.target.files?.[0]) {
      setFile(event.target.files[0]);
    }
  };

  return (
    <section className="space-y-6">
      <div className="rounded-3xl border border-outline-variant bg-white p-6 shadow-sm">
        <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <span className="text-sm font-semibold text-primary">{title}</span>
            <h2 className="mt-2 text-2xl font-bold text-on-surface">{t.analyze.prepareVideo}</h2>
            <p className="mt-2 max-w-2xl text-on-surface-variant">{description}</p>
          </div>
          <button
            type="button"
            onClick={startAnalysis}
            disabled={!file || isProcessing || isUploading}
            className={`rounded-xl px-6 py-3 font-semibold ${
              file && !isProcessing && !isUploading
                ? "bg-primary text-primary-foreground hover:bg-primary-fixed"
                : "cursor-not-allowed bg-surface-container text-on-surface-variant"
            }`}
          >
            {isProcessing || isUploading ? t.analyze.processing : t.analyze.analyzeVideo}
          </button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-3xl border border-outline-variant bg-white p-5 shadow-sm">
          <div className="mb-4 flex items-start justify-between gap-4">
            <div>
              <h3 className="text-lg font-bold">{t.analyze.sampleVideo}</h3>
              <p className="mt-1 text-sm text-on-surface-variant">{t.analyze.sampleDescription}</p>
            </div>
            <span className="rounded-full bg-primary-container px-3 py-1 text-sm font-semibold text-on-primary-container">
              {t.analyze.fixedSample}
            </span>
          </div>
          <div className="aspect-video overflow-hidden rounded-2xl bg-slate-950">
            <video src={sampleVideos[exerciseType]} controls className="h-full w-full object-contain" />
          </div>
        </div>

        <div className="rounded-3xl border border-outline-variant bg-white p-5 shadow-sm">
          <div className="mb-4 flex items-start justify-between gap-4">
            <div>
              <h3 className="text-lg font-bold">{t.analyze.yourVideo}</h3>
              <p className="mt-1 text-sm text-on-surface-variant">
                {file ? file.name : t.analyze.formats}
              </p>
            </div>
            <span className={`rounded-full px-3 py-1 text-sm font-semibold ${file ? "bg-secondary-container text-on-secondary-container" : "bg-surface-container text-on-surface-variant"}`}>
              {file ? t.analyze.selected : t.analyze.notSelected}
            </span>
          </div>

          {!file ? (
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              className="flex min-h-[260px] w-full flex-col items-center justify-center rounded-2xl border-2 border-dashed border-outline bg-surface-container-low p-6 text-center hover:border-primary hover:bg-primary-container/40"
            >
              <span className="material-symbols-outlined text-5xl text-primary">cloud_upload</span>
              <span className="mt-4 text-lg font-bold">{t.analyze.uploadVideo}</span>
              <span className="mt-2 max-w-sm text-sm text-on-surface-variant">
                {t.analyze.uploadHint}
              </span>
              <input
                type="file"
                accept="video/mp4,video/webm,video/quicktime"
                className="hidden"
                ref={fileInputRef}
                onChange={handleFileChange}
              />
            </button>
          ) : (
            <div className="space-y-4">
              <div className="aspect-video overflow-hidden rounded-2xl bg-slate-950">
                <video src={previewUrl} controls className="h-full w-full object-contain" />
              </div>
              <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <p className="text-sm text-on-surface-variant">{t.analyze.privacy}</p>
                <button
                  type="button"
                  onClick={() => setFile(null)}
                  className="inline-flex items-center justify-center gap-2 rounded-xl border border-outline-variant px-4 py-2 font-semibold text-on-surface hover:border-primary hover:text-primary"
                >
                  <span className="material-symbols-outlined text-base">refresh</span>
                  {t.analyze.changeVideo}
                </button>
              </div>
            </div>
          )}
        </div>
      </div>

      <div className="grid gap-3 rounded-3xl border border-outline-variant bg-white p-5 text-sm text-on-surface-variant shadow-sm sm:grid-cols-2 lg:grid-cols-5">
        {t.analyze.tips.map((tip) => (
          <div key={tip} className="flex items-center gap-2">
            <span className="material-symbols-outlined text-base text-primary">check_circle</span>
            <span>{tip}</span>
          </div>
        ))}
      </div>
    </section>
  );
}
