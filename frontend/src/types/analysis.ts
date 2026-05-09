export type AnalysisResult = {
  overall_score_pct?: number;
  student_reps?: number;
  expert_reps?: number;
  good_reps?: number;
  serious_reps?: number;
  summary?: string;
  coach_feedback?: string;
  main_errors?: any[];
  rep_results?: any[];
  overall_similarity_pct?: number;
  avg_js_distance?: number;
  moment_results?: any[];
  target_pct?: number;
  snapshot_relpath?: string;
};
