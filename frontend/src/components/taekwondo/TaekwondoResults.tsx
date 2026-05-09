import { useState } from "react";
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
      setError(err instanceof Error ? err.message : "Failed to update moments.");
    } finally {
      setIsLoadingMoments(false);
    }
  }, [jobId]);

  const handleSliderChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newPct = parseInt(e.target.value);
    setTargetPct(newPct);
    // Debounce: wait 400 ms after the user stops dragging before fetching.
    if (debounceRef.current) clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(() => fetchMoments(newPct), 400);
  };

  // Still keep commit handlers as a safety net for immediate fire on release.
  const handleSliderCommit = () => {
    if (debounceRef.current) {
      clearTimeout(debounceRef.current);
      debounceRef.current = null;
    }
    fetchMoments(targetPct);
  };


  return (
    <div className="flex flex-col gap-6">
      {/* Taekwondo Results */}
      <div className="glass-panel p-8 rounded-xl border border-white/10 bg-gradient-to-br from-surface-container/50 to-primary/10">
        <span className="bg-success/20 text-success px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider mb-4 inline-block">
          Kết quả phân tích
        </span>
        <h2 className="text-5xl font-bold text-primary mb-2">
          {Math.round(result.overall_similarity_pct || 0)}%
        </h2>
        <p className="text-on-surface-variant max-w-2xl text-lg leading-relaxed">{result.summary}</p>
        <div className="mt-6 flex gap-4">
          <button
            onClick={() => setFile(null)}
            className="px-6 py-2.5 font-bold rounded-lg border border-primary/50 text-primary hover:bg-primary/10 transition-colors flex items-center gap-2"
          >
            <span className="material-symbols-outlined text-[18px]">refresh</span> Phân tích video khác
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {[
          {
            label: "Độ tương đồng tổng thể",
            value: `${Math.round(result.overall_similarity_pct || 0)}%`,
            desc: "So với video mẫu cố định",
            tone: "success",
            icon: "compare",
          },
          {
            label: "JS trung bình",
            value: (result.avg_js_distance || 0).toFixed(2),
            desc: "Độ lệch phân phối góc khớp",
            tone: "info",
            icon: "analytics",
          },
        ].map((m, i) => (
          <div key={i} className="glass-panel p-5 rounded-xl border border-white/10 flex flex-col gap-1 hover:border-white/20 transition-colors">
            <span className="text-sm font-bold text-on-surface-variant flex items-center gap-1">
              <span className={`material-symbols-outlined text-[16px] text-${m.tone}`}>{m.icon}</span> {m.label}
            </span>
            <span className={`text-2xl font-bold text-${m.tone}`}>{m.value}</span>
            <span className="text-xs text-on-surface-variant mt-1">{m.desc}</span>
          </div>
        ))}
      </div>

      <div className="glass-panel p-6 rounded-xl border border-white/10">
        <h3 className="text-lg font-bold mb-1">Coach nhận xét</h3>
        <p className="text-sm text-on-surface-variant mb-4">
          Nhận xét này được tạo từ số liệu tổng thể và các khớp lệch nhiều nhất.
        </p>
        <div className="bg-surface-container/30 border border-white/5 rounded-xl p-5">
          <p className="whitespace-pre-line leading-relaxed text-on-surface text-sm">{result.coach_feedback}</p>
        </div>
      </div>

      <div className="glass-panel p-6 rounded-xl border border-white/10 relative">
        <div className="mb-6">
          <h3 className="text-lg font-bold mb-1">Phân tích Khoảnh khắc theo Độ lệch Tổng thể</h3>
          <p className="text-sm text-on-surface-variant">
            Chọn mức độ lệch mục tiêu để xem 3 khoảnh khắc đại diện theo từng đoạn của bài.
          </p>
        </div>

        {/* Timeline Slider */}
        <div className="mb-8 flex flex-col gap-3">
          <div className="flex justify-between items-center">
            <span className="font-bold text-[0.94rem]">Mức độ lệch mục tiêu</span>
            <span className="bg-info/20 text-info px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider">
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
            className="w-full h-2 bg-surface-container rounded-lg appearance-none cursor-pointer accent-primary"
          />
          {isLoadingMoments && (
            <span className="text-xs text-on-surface-variant flex items-center gap-2 mt-1">
              <span className="material-symbols-outlined text-[16px] animate-spin">progress_activity</span>
              Đang tải lại các khoảnh khắc theo mức lệch mới...
            </span>
          )}
          {error && (
            <span className="text-xs text-error flex items-center gap-1 mt-1">
              <span className="material-symbols-outlined text-[14px]">error</span>
              {error}
            </span>
          )}
        </div>

        <div className={`flex flex-col gap-5 transition-opacity duration-300 ${isLoadingMoments ? 'opacity-40 pointer-events-none' : 'opacity-100'}`}>
          {result.moment_results &&
            result.moment_results.map((moment: TaekwondoMomentResult, idx: number) => (
              <div key={idx} className="bg-surface-container/30 border border-white/5 rounded-xl p-5 flex flex-col gap-4">
                <div className="flex justify-between items-center flex-wrap gap-2">
                  <h4 className="font-bold text-[16px]">{moment.label || moment.description}</h4>
                  <span className="bg-warning/20 text-warning px-2.5 py-1 rounded-md text-xs font-bold uppercase">
                    Lệch {momentErrorPct(moment)}%
                  </span>
                </div>
                <span className="text-xs text-on-surface-variant font-mono">
                  Frame đồng bộ {moment.synced_frame_idx} · Mẫu gốc {moment.sample_source_frame} · Học viên gốc {moment.practice_source_frame}
                </span>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-2">
                  <div className="flex flex-col gap-2">
                    <span className="font-bold text-sm">Mẫu (frame gốc {moment.sample_source_frame})</span>
                    <div className="aspect-[4/3] bg-surface-container rounded-xl overflow-hidden border border-white/5 relative">
                      <img
                        src={artifactSrc(moment.sample_frame_path)}
                        className="w-full h-full object-contain"
                        alt="Sample frame"
                      />
                    </div>
                  </div>
                  <div className="flex flex-col gap-2">
                    <span className="font-bold text-sm">Thực hiện (frame gốc {moment.practice_source_frame})</span>
                    <div className="aspect-[4/3] bg-surface-container rounded-xl overflow-hidden border border-white/5 relative">
                      <img
                        src={artifactSrc(moment.practice_frame_path)}
                        className="w-full h-full object-contain"
                        alt="Practice frame"
                      />
                    </div>
                  </div>
                </div>
              </div>
            ))}
          {(!result.moment_results || result.moment_results.length === 0) && (
            <div className="text-center p-8 text-on-surface-variant border border-dashed border-white/10 rounded-xl">
              Không có dữ liệu khoảnh khắc nào.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
