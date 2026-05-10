import { AnalysisResult, PushupMainError, PushupRepResult } from "@/types/analysis";

type PushupResultsProps = {
  result: AnalysisResult;
  setFile: (file: File | null) => void;
};

function artifactSrc(path?: string) {
  if (!path) return "";
  return path.startsWith("http") ? path : `http://127.0.0.1:8000/uploads/${path}`;
}

function toneClass(tone?: string) {
  if (tone === "good") return "bg-primary-container text-on-primary-container";
  if (tone === "warning" || tone === "medium") return "bg-warning/15 text-amber-700";
  return "bg-error-container text-on-error-container";
}

export function PushupResults({ result, setFile }: PushupResultsProps) {
  const reps = result.rep_results || [];
  const score = Math.round(result.overall_score_pct || 0);
  const attentionReps = Math.max(0, (result.student_reps || reps.length || 0) - (result.good_reps || 0));

  return (
    <section className="space-y-6">
      <div className="rounded-3xl border border-outline-variant bg-white p-6 shadow-sm md:p-8">
        <div className="flex flex-col gap-6 md:flex-row md:items-center md:justify-between">
          <div>
            <span className="text-sm font-semibold text-primary">Kết quả phân tích</span>
            <h2 className="mt-3 text-5xl font-bold text-on-surface">{score}/100</h2>
            <p className="mt-3 max-w-2xl text-on-surface-variant">
              {result.summary || "Video đã được phân tích. Xem các mục bên dưới để biết rep nào cần sửa."}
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

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Metric label="Tổng rep" value={result.student_reps ?? reps.length ?? 0} />
        <Metric label="Rep tốt" value={result.good_reps ?? 0} />
        <Metric label="Cần chú ý" value={attentionReps} />
        <Metric label="Lỗi nặng" value={result.serious_reps ?? 0} />
      </div>

      <div className="rounded-3xl border border-outline-variant bg-white p-6 shadow-sm">
        <h3 className="text-xl font-bold">Lỗi cần sửa trước</h3>
        {result.main_errors?.length ? (
          <div className="mt-5 grid gap-4 md:grid-cols-2">
            {result.main_errors.map((err: PushupMainError, index: number) => (
              <div key={`${err.label || err.name}-${index}`} className="rounded-2xl border border-outline-variant bg-surface-container-low p-5">
                <div className="flex items-start justify-between gap-4">
                  <h4 className="font-bold text-on-surface">{err.label || err.name || "Lỗi kỹ thuật"}</h4>
                  <span className={`rounded-full px-3 py-1 text-xs font-semibold ${toneClass(err.severity)}`}>
                    {err.severity || "info"}
                  </span>
                </div>
                <p className="mt-3 text-sm text-on-surface-variant">{err.count ?? 0} lần xuất hiện</p>
                {err.detail && <p className="mt-3 text-sm text-on-surface">{err.detail}</p>}
                {err.guidance && <p className="mt-3 text-sm font-semibold text-primary">{err.guidance}</p>}
              </div>
            ))}
          </div>
        ) : (
          <div className="mt-5 rounded-2xl bg-primary-container p-4 font-semibold text-on-primary-container">
            Chưa phát hiện lỗi kỹ thuật nghiêm trọng.
          </div>
        )}
      </div>

      {result.coach_feedback && (
        <div className="rounded-3xl border border-outline-variant bg-white p-6 shadow-sm">
          <h3 className="text-xl font-bold">Coach nhận xét</h3>
          <p className="mt-4 whitespace-pre-line leading-7 text-on-surface-variant">{result.coach_feedback}</p>
        </div>
      )}

      <div className="rounded-3xl border border-outline-variant bg-white p-6 shadow-sm">
        <h3 className="text-xl font-bold">Timeline từng rep</h3>
        <div className="mt-5 flex gap-3 overflow-x-auto pb-2">
          {reps.length ? (
            reps.map((rep) => (
              <div key={rep.rep_num} className="min-w-36 rounded-2xl border border-outline-variant bg-surface-container-low p-4">
                <div className="text-sm font-semibold text-on-surface-variant">Rep {rep.rep_num}</div>
                <div className="mt-2 text-2xl font-bold text-primary">{Math.round(rep.score_pct || 0)}%</div>
                <span className={`mt-3 inline-flex rounded-full px-3 py-1 text-xs font-semibold ${toneClass(rep.status_tone)}`}>
                  {rep.status || "Đã phân tích"}
                </span>
                {rep.primary_error && <p className="mt-3 truncate text-sm text-on-surface-variant">{rep.primary_error}</p>}
              </div>
            ))
          ) : (
            <p className="text-on-surface-variant">Không có dữ liệu từng rep.</p>
          )}
        </div>
      </div>

      {reps.length > 0 && (
        <div className="space-y-4">
          <h3 className="text-xl font-bold">Chi tiết từng rep</h3>
          {reps.map((rep: PushupRepResult) => (
            <div key={rep.rep_num} className="rounded-3xl border border-outline-variant bg-white p-6 shadow-sm">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <h4 className="text-xl font-bold">Rep {rep.rep_num}</h4>
                  <p className="mt-1 text-on-surface-variant">{rep.primary_error || "Không có lỗi chính."}</p>
                </div>
                <div className="text-3xl font-bold text-primary">{Math.round(rep.score_pct || 0)}%</div>
              </div>

              {(rep.student_frame_path || rep.expert_frame_path) && (
                <div className="mt-5 grid gap-4 md:grid-cols-2">
                  <Frame title="Video của bạn" src={artifactSrc(rep.student_frame_path)} />
                  <Frame title="Mẫu chuẩn" src={artifactSrc(rep.expert_frame_path)} />
                </div>
              )}

              {rep.rule_feedback && (
                <div className="mt-5 rounded-2xl bg-surface-container-low p-4">
                  <p className="font-semibold">Gợi ý sửa</p>
                  <p className="mt-2 whitespace-pre-line text-sm leading-6 text-on-surface-variant">{rep.rule_feedback}</p>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </section>
  );
}

function Metric({ label, value }: { label: string; value: number | string }) {
  return (
    <div className="rounded-2xl border border-outline-variant bg-white p-5 shadow-sm">
      <div className="text-sm font-semibold text-on-surface-variant">{label}</div>
      <div className="mt-2 text-3xl font-bold text-on-surface">{value}</div>
    </div>
  );
}

function Frame({ title, src }: { title: string; src: string }) {
  return (
    <div>
      <p className="mb-2 font-semibold">{title}</p>
      <div className="aspect-[4/3] overflow-hidden rounded-2xl bg-surface-container">
        {src ? <img src={src} className="h-full w-full object-contain" alt={title} /> : <div className="flex h-full items-center justify-center text-sm text-on-surface-variant">Không có ảnh</div>}
      </div>
    </div>
  );
}
