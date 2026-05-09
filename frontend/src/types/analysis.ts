export type PushupMainError = {
  label?: string;
  name?: string;
  severity?: "high" | "medium" | "low" | string;
  count?: number;
  detail?: string;
  guidance?: string;
};

export type PushupRepResult = {
  rep_num: number;
  score_pct: number;
  status?: string;
  status_tone?: "good" | "warning" | "danger" | string;
  primary_error?: string;
  student_frame_path?: string;
  expert_frame_path?: string;
  rule_feedback?: string;
  rule_score_pct?: number;
  dtw_score_pct?: number;
};

export type TaekwondoMomentResult = {
  label?: string;
  description?: string;
  overall_error_pct?: number;
  distance?: number;
  synced_frame_idx?: number;
  sample_source_frame?: number;
  practice_source_frame?: number;
  sample_frame_path?: string;
  practice_frame_path?: string;
};

export type AnalysisResult = {
  overall_score_pct?: number;
  student_reps?: number;
  expert_reps?: number;
  good_reps?: number;
  serious_reps?: number;
  summary?: string;
  coach_feedback?: string;
  main_errors?: PushupMainError[];
  rep_results?: PushupRepResult[];
  overall_similarity_pct?: number;
  avg_js_distance?: number;
  moment_results?: TaekwondoMomentResult[];
  target_pct?: number;
  snapshot_relpath?: string;
};
