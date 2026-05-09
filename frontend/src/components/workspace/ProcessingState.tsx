export function ProcessingState({ progressLabel }: { progressLabel: string }) {
  return (
    <div className="glass-panel p-12 flex flex-col items-center justify-center border border-secondary/30 rounded-xl min-h-[400px]">
      <span className="material-symbols-outlined text-6xl text-secondary animate-spin mb-4">progress_activity</span>
      <h2 className="text-2xl font-bold mb-2 text-secondary">{progressLabel}</h2>
      <p className="text-on-surface-variant text-center max-w-md">
        Our AI is analyzing the kinematic flow of your movements. This may take a few moments.
      </p>
    </div>
  );
}
