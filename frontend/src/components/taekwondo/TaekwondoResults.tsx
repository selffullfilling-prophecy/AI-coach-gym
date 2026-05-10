import { useCallback, useRef, useState } from "react";
import { AnalysisResult, TaekwondoMomentResult } from "@/types/analysis";

type TaekwondoResultsProps = {
  result: AnalysisResult;
  setFile: (file: File | null) => void;
  jobId: string | null;
};

function artifactSrc(path?: string) {
  if (!path) return "";
  return path.startsWith("http") ? path : `http://127.0.0.1:8000/uploads/${path}`;
}

function momentErrorPct(moment: TaekwondoMomentResult) {
  return Math.round(moment.overall_error_pct ?? (moment.distance ?? 0) * 100);
}

export function TaekwondoResults({ result: initialResult, setFile, jobId }: TaekwondoResultsProps) {
  const [result, setResult] = useState<AnalysisResult>(initialResult);
  const [targetPct, setTargetPct] = useState<number>(initialResult.target_pct ?? 25);
  const [isLoadingMoments, setIsLoadingMoments] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const fetchMoments = useCallback(async (pct: number) => {
    if (!jobId) return;
    setIsLoadingMoments(true);
    setError(null);
    try {
      const res = await fetch(`/api/analyses/${jobId}/moments`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ target_pct: pct }),
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.error || `Lỗi server: ${res.status}`);
      }
      const data = await res.json();
      setResult((prev) => ({
        ...prev,
        moment_results: data.moment_results,
        target_pct: pct,
      }));
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Không tải lại được khoảnh khắc.");
    } finally {
      setIsLoadingMoments(false);
    }
  }, [jobId]);

  const handleSliderChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const newPct = parseInt(event.target.value);
    setTargetPct(newPct);
    if (debounceRef.current) clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(() => fetchMoments(newPct), 400);
  };

  const handleSliderCommit = () => {
    if (debounceRef.current) {
      clearTimeout(debounceRef.current);
      debounceRef.current = null;
    }
    fetchMoments(targetPct);
  };

  return (
    <section className="space-y-6">
      <div className="rounded-3xl border border-outline-variant bg-white p-6 shadow-sm md:p-8">
        <div className="flex flex-col gap-6 md:flex-row md:items-center md:justify-between">
          <div>
            <span className="text-sm font-semibold text-primary">Kết quả phân tích</span>
            <h2 className="mt-3 text-5xl font-bold text-on-surface">
              {Math.round(result.overall_similarity_pct || 0)}%
            </h2>
            <p className="mt-3 max-w-2xl text-on-surface-variant">
              {result.summary || "Video đã được so sánh với mẫu. Xem các khoảnh khắc bên dưới để biết đoạn lệch nhiều."}
            </p>
          </div>
          <button
            onClick={() => setFile(null)}
            className="rounded-xl border border-outline-variant px-5 py-3 font-semibold text-on-surface hover:border-primary hover:text-primary"
          >
            Phân tích video khác
          </button>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Metric label="Độ tương đồng" value={`${Math.round(result.overall_similarity_pct || 0)}%`} />
        <Metric label="Độ lệch JS trung bình" value={(result.avg_js_distance || 0).toFixed(2)} />
      </div>

      {result.coach_feedback && (
        <div className="rounded-3xl border border-outline-variant bg-white p-6 shadow-sm">
          <h3 className="text-xl font-bold">Coach nhận xét</h3>
          <p className="mt-4 whitespace-pre-line leading-7 text-on-surface-variant">{result.coach_feedback}</p>
        </div>
      )}

      <div className="rounded-3xl border border-outline-variant bg-white p-6 shadow-sm">
        <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div>
            <h3 className="text-xl font-bold">Khoảnh khắc lệch kỹ thuật</h3>
            <p className="mt-2 text-on-surface-variant">
              Chọn mức lệch mục tiêu để xem các frame đại diện.
            </p>
          </div>
          <span className="rounded-full bg-secondary-container px-4 py-2 font-bold text-on-secondary-container">
            {targetPct}%
          </span>
        </div>

        <input
          type="range"
          min="5"
          max="50"
          step="1"
          value={targetPct}
          onChange={handleSliderChange}
          onMouseUp={handleSliderCommit}
          onTouchEnd={handleSliderCommit}
          onKeyUp={handleSliderCommit}
          disabled={isLoadingMoments}
          className="mt-6 h-3 w-full cursor-pointer accent-primary"
        />

        {isLoadingMoments && <p className="mt-3 text-sm text-on-surface-variant">Đang tải lại khoảnh khắc...</p>}
        {error && <p className="mt-3 text-sm text-error">{error}</p>}

        <div className={`mt-6 space-y-4 ${isLoadingMoments ? "opacity-50" : ""}`}>
          {result.moment_results?.length ? (
            result.moment_results.map((moment, index) => <MomentCard key={index} moment={moment} />)
          ) : (
            <div className="rounded-2xl border border-dashed border-outline p-8 text-center text-on-surface-variant">
              Không có dữ liệu khoảnh khắc.
            </div>
          )}
        </div>
      </div>
    </section>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border border-outline-variant bg-white p-5 shadow-sm">
      <div className="text-sm font-semibold text-on-surface-variant">{label}</div>
      <div className="mt-2 text-3xl font-bold text-on-surface">{value}</div>
    </div>
  );
}

function MomentCard({ moment }: { moment: TaekwondoMomentResult }) {
  return (
    <div className="rounded-2xl border border-outline-variant bg-surface-container-low p-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <h4 className="font-bold text-on-surface">{moment.label || moment.description || "Khoảnh khắc"}</h4>
        <span className="rounded-full bg-warning/15 px-3 py-1 text-sm font-semibold text-amber-700">
          Lệch {momentErrorPct(moment)}%
        </span>
      </div>
      <p className="mt-2 text-sm text-on-surface-variant">
        Frame đồng bộ {moment.synced_frame_idx ?? "-"} · Mẫu {moment.sample_source_frame ?? "-"} · Video của bạn {moment.practice_source_frame ?? "-"}
      </p>
      <div className="mt-5 grid gap-4 md:grid-cols-2">
        <Frame title="Mẫu chuẩn" src={artifactSrc(moment.sample_frame_path)} />
        <Frame title="Video của bạn" src={artifactSrc(moment.practice_frame_path)} />
      </div>
    </div>
  );
}

function Frame({ title, src }: { title: string; src: string }) {
  return (
    <div>
      <p className="mb-2 font-semibold">{title}</p>
      <div className="aspect-[4/3] overflow-hidden rounded-2xl bg-white">
        {src ? <img src={src} className="h-full w-full object-contain" alt={title} /> : <div className="flex h-full items-center justify-center text-sm text-on-surface-variant">Không có ảnh</div>}
      </div>
    </div>
  );
}
