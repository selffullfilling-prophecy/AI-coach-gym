import { AnalysisResult } from "@/types/analysis";

type PushupResultsProps = {
  result: AnalysisResult;
  setFile: (file: File | null) => void;
};

export function PushupResults({ result, setFile }: PushupResultsProps) {
  return (
    <div className="flex flex-col gap-6">
      {/* Hero */}
      <div className="glass-panel p-8 rounded-xl border border-white/10 bg-gradient-to-br from-surface-container/50 to-primary/10">
        <span className="bg-success/20 text-success px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider mb-4 inline-block">
          Kết quả phân tích
        </span>
        <h2 className="text-5xl font-bold text-primary mb-2">
          {Math.round(result.overall_score_pct || 0)}/100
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

      {/* Metrics */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: "Số rep", value: result.student_reps, desc: "Đã phát hiện", tone: "info", icon: "repeat" },
          { label: "Rep tốt", value: result.good_reps, desc: "Form ổn", tone: "success", icon: "check_circle" },
          { label: "Cần chú ý", value: result.serious_reps, desc: "Lỗi nặng", tone: "warning", icon: "warning" },
          { label: "Điểm kỹ thuật", value: `${Math.round(result.overall_score_pct || 0)}/100`, desc: "Tổng quan", tone: "primary", icon: "analytics" },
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

      {/* Main Errors */}
      <div className="glass-panel p-6 rounded-xl border border-white/10">
        <h3 className="text-lg font-bold mb-4">Lỗi cần sửa trước</h3>
        {result.main_errors && result.main_errors.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {result.main_errors.map((err: any, idx: number) => (
              <div key={idx} className="bg-surface-container/30 border border-white/5 rounded-xl p-5 flex flex-col gap-3">
                <div className="flex justify-between items-start">
                  <h4 className="font-bold text-[15px]">{err.label || err.name}</h4>
                  <span
                    className={`px-2 py-0.5 rounded text-xs font-bold uppercase ${
                      err.severity === "high"
                        ? "bg-error/20 text-error"
                        : err.severity === "medium"
                        ? "bg-warning/20 text-warning"
                        : "bg-surface-variant text-on-surface-variant"
                    }`}
                  >
                    {err.severity}
                  </span>
                </div>
                <span className="text-sm text-on-surface-variant">{err.count} lần xuất hiện</span>
                <div className="mt-1">
                  <span className="text-xs font-bold text-on-surface-variant uppercase">Lỗi đang gặp</span>
                  <p className="text-sm mt-1">{err.detail || err.label || err.name}</p>
                </div>
                <div className="mt-1">
                  <span className="text-xs font-bold text-on-surface-variant uppercase">Cách sửa</span>
                  <p className="text-sm text-primary mt-1">{err.guidance}</p>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="flex items-center gap-3 p-4 bg-success/10 border border-success/20 rounded-lg text-success">
            <span className="material-symbols-outlined">check_circle</span>
            <span className="font-bold">Form đang ổn. Chưa phát hiện lỗi kỹ thuật nghiêm trọng.</span>
          </div>
        )}
      </div>

      {/* Rep Timeline */}
      <div className="glass-panel p-6 rounded-xl border border-white/10">
        <h3 className="text-lg font-bold mb-1">Timeline từng rep</h3>
        <p className="text-sm text-on-surface-variant mb-4">Scan nhanh trạng thái của toàn bộ set.</p>
        <div className="flex gap-3 overflow-x-auto pb-4 custom-scrollbar">
          {result.rep_results &&
            result.rep_results.map((rep: any, idx: number) => (
              <div key={idx} className="min-w-[140px] bg-surface-container/30 border border-white/5 rounded-xl p-4 flex flex-col gap-1.5 shrink-0">
                <span className="text-xs font-bold text-on-surface-variant">Rep {rep.rep_num}</span>
                <span className="text-xl font-bold text-primary">{Math.round(rep.score_pct)}%</span>
                <span
                  className={`self-start px-2 py-0.5 rounded text-[10px] font-bold uppercase ${
                    rep.status_tone === "good"
                      ? "bg-success/20 text-success"
                      : rep.status_tone === "warning"
                      ? "bg-warning/20 text-warning"
                      : "bg-error/20 text-error"
                  }`}
                >
                  {rep.status}
                </span>
                <span className="text-xs text-on-surface-variant truncate mt-1" title={rep.primary_error}>
                  {rep.primary_error}
                </span>
              </div>
            ))}
        </div>
      </div>

      {/* Detailed Reps */}
      <div className="flex flex-col gap-4">
        <h3 className="text-lg font-bold">Chi tiết từng rep</h3>
        {result.rep_results &&
          result.rep_results.map((rep: any, idx: number) => (
            <div key={idx} className="glass-panel p-6 rounded-xl border border-white/10 flex flex-col gap-5">
              <div className="flex justify-between items-center flex-wrap gap-2">
                <div className="flex items-center gap-3">
                  <h4 className="text-xl font-bold">Rep {rep.rep_num}</h4>
                  <span
                    className={`px-2.5 py-1 rounded-md text-xs font-bold uppercase ${
                      rep.status_tone === "good"
                        ? "bg-success/20 text-success"
                        : rep.status_tone === "warning"
                        ? "bg-warning/20 text-warning"
                        : "bg-error/20 text-error"
                    }`}
                  >
                    {rep.status}
                  </span>
                </div>
                <span className="text-3xl font-bold text-primary">{Math.round(rep.score_pct)}%</span>
              </div>

              <div className="bg-surface-container/30 border border-white/5 rounded-xl p-4">
                <span className="text-xs font-bold text-on-surface-variant uppercase">Lỗi chính</span>
                <p className="font-bold mt-1 text-on-surface">{rep.primary_error}</p>
              </div>

              {rep.student_frame_path ? (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="flex flex-col gap-2">
                    <span className="font-bold text-sm">Video của bạn</span>
                    <div className="aspect-[4/3] bg-surface-container rounded-xl overflow-hidden border border-white/5 relative">
                      <img
                        src={
                          rep.student_frame_path.startsWith("http")
                            ? rep.student_frame_path
                            : `http://127.0.0.1:8000/uploads/${rep.student_frame_path}`
                        }
                        className="w-full h-full object-contain"
                        alt={`Rep ${rep.rep_num} student`}
                      />
                    </div>
                  </div>
                  <div className="flex flex-col gap-2">
                    <span className="font-bold text-sm">Mẫu chuẩn</span>
                    <div className="aspect-[4/3] bg-surface-container rounded-xl overflow-hidden border border-white/5 relative">
                      <img
                        src={
                          rep.expert_frame_path.startsWith("http")
                            ? rep.expert_frame_path
                            : `http://127.0.0.1:8000/uploads/${rep.expert_frame_path}`
                        }
                        className="w-full h-full object-contain"
                        alt={`Rep ${rep.rep_num} expert`}
                      />
                    </div>
                  </div>
                </div>
              ) : (
                <div className="flex flex-col items-center justify-center p-8 bg-surface-container/30 border border-white/5 rounded-xl text-on-surface-variant">
                  <span className="material-symbols-outlined text-4xl mb-2">image_not_supported</span>
                  <span className="font-bold">Chưa có ảnh minh họa</span>
                  <span className="text-sm">Rep này không có frame so sánh được lưu.</span>
                </div>
              )}

              <div className="bg-surface-container/30 border border-white/5 rounded-xl p-4">
                <span className="font-bold text-sm">Coach nhận xét</span>
                <p className="mt-2 text-sm whitespace-pre-line leading-relaxed text-on-surface">{rep.rule_feedback}</p>
              </div>

              <div className="bg-surface-container/30 border border-white/5 rounded-xl p-4">
                <span className="text-xs font-bold text-on-surface-variant uppercase mb-2 block">Chi tiết kỹ thuật</span>
                <div className="flex gap-2">
                  <span className="bg-surface-variant text-on-surface-variant px-2.5 py-1 rounded text-xs font-bold">
                    Rule {Math.round(rep.rule_score_pct || 0)}%
                  </span>
                  <span className="bg-surface-variant text-on-surface-variant px-2.5 py-1 rounded text-xs font-bold">
                    DTW {Math.round(rep.dtw_score_pct || 0)}%
                  </span>
                </div>
              </div>
            </div>
          ))}
      </div>
    </div>
  );
}
