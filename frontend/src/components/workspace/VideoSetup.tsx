import React, { useRef } from "react";

type VideoSetupProps = {
  exerciseType: "pushup" | "taekwondo";
  file: File | null;
  setFile: (file: File | null) => void;
  isProcessing: boolean;
  isUploading: boolean;
  startAnalysis: () => void;
};

export function VideoSetup({
  exerciseType,
  file,
  setFile,
  isProcessing,
  isUploading,
  startAnalysis,
}: VideoSetupProps) {
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      setFile(e.target.files[0]);
    }
  };

  return (
    <>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Mentor Video Card */}
        <div className="glass-panel p-6 rounded-xl border border-white/10 flex flex-col gap-4">
          <div className="flex justify-between items-start">
            <div>
              <h2 className="text-xl font-bold">Video mẫu</h2>
              <p className="text-sm text-on-surface-variant mt-1">Video chuẩn của huấn luyện viên</p>
            </div>
            <span className="bg-primary/20 text-primary px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider">
              Mẫu cố định
            </span>
          </div>
          <div className="aspect-[16/9] bg-black rounded-lg overflow-hidden relative shadow-lg">
            <video
              src={exerciseType === "pushup" ? "/push_up_template.mp4" : "/video_vo_su.mp4"}
              controls
              className="w-full h-full object-contain"
            />
          </div>
        </div>

        {/* Student Video Card */}
        <div className="glass-panel p-6 rounded-xl border border-white/10 flex flex-col gap-4">
          <div className="flex justify-between items-start">
            <div>
              <h2 className="text-xl font-bold">Video của bạn</h2>
              <p className="text-sm text-on-surface-variant mt-1 truncate max-w-[250px]">
                {file ? file.name : "MP4/MOV · thấy rõ toàn thân"}
              </p>
            </div>
            {file ? (
              <span className="bg-secondary/20 text-secondary px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider flex items-center gap-1">
                <span className="material-symbols-outlined text-[14px]">check_circle</span> Đã tải lên
              </span>
            ) : (
              <span className="bg-surface-variant text-on-surface-variant px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider">
                Chưa có video
              </span>
            )}
          </div>

          {!file ? (
            <div
              className="flex-1 min-h-[250px] flex flex-col items-center justify-center border-2 border-dashed border-white/20 rounded-lg p-6 bg-surface-container/30 cursor-pointer hover:bg-surface-container/50 hover:border-primary/50 transition-all group"
              onClick={() => fileInputRef.current?.click()}
            >
              <div className="w-16 h-16 rounded-2xl bg-primary/10 flex items-center justify-center mb-4 group-hover:bg-primary/20 transition-colors">
                <span className="material-symbols-outlined text-3xl text-primary">cloud_upload</span>
              </div>
              <span className="font-bold text-lg mb-1">Tải video lên</span>
              <span className="text-sm text-on-surface-variant text-center">Bấm để chọn hoặc kéo thả</span>
              <input
                type="file"
                accept="video/mp4,video/webm,video/quicktime"
                className="hidden"
                ref={fileInputRef}
                onChange={handleFileChange}
              />
            </div>
          ) : (
            <div className="flex flex-col gap-4 h-full">
              <div className="aspect-[16/9] bg-black rounded-lg overflow-hidden relative shadow-lg border border-white/5">
                <video src={URL.createObjectURL(file)} controls className="w-full h-full object-contain" />
              </div>
              <div className="flex justify-between items-center mt-auto">
                <span className="text-sm text-on-surface-variant flex items-center gap-2">
                  <span className="material-symbols-outlined text-[16px] text-primary">shield_check</span>
                  <span className="hidden sm:inline">Dữ liệu được xử lý an toàn</span>
                </span>
                <button
                  onClick={() => setFile(null)}
                  className="text-sm text-primary font-bold hover:text-primary-dark transition-colors flex items-center gap-1 px-3 py-1.5 rounded-lg hover:bg-primary/10"
                >
                  <span className="material-symbols-outlined text-[16px]">refresh</span> Đổi video
                </button>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Action Bar (Always visible) */}
      <div className="glass-panel p-6 rounded-xl border border-white/10 flex flex-col sm:flex-row justify-between items-center gap-4 bg-gradient-to-r from-surface-container-high/50 to-transparent">
        <div>
          <h3 className="text-lg font-bold text-on-surface">
            {file ? "Sẵn sàng phân tích video" : "Hãy tải video của bạn lên trước"}
          </h3>
          <p className="text-sm text-on-surface-variant mt-1">
            {file
              ? "Hệ thống sẽ so sánh video của bạn với video mẫu và chấm điểm."
              : "Nút phân tích sẽ mở sau khi bạn upload video."}
          </p>
        </div>
        <button
          onClick={startAnalysis}
          disabled={!file || isProcessing || isUploading}
          className={`w-full sm:w-auto px-8 py-3.5 font-bold rounded-xl transition-all flex items-center justify-center gap-2 ${
            file && !isProcessing && !isUploading
              ? "bg-primary text-white hover:bg-primary-dark shadow-[0_0_20px_rgba(22,163,74,0.3)] hover:scale-105"
              : "bg-surface-variant text-on-surface-variant cursor-not-allowed opacity-70"
          }`}
        >
          <span className="material-symbols-outlined text-[20px]">
            {isProcessing || isUploading ? "hourglass_empty" : "psychology"}
          </span>
          {isProcessing || isUploading ? "Đang xử lý..." : "Phân tích"}
        </button>
      </div>
    </>
  );
}
