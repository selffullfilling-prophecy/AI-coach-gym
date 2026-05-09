import { Metadata } from "next";
import AnalysisWorkspaceClient from "@/components/AnalysisWorkspaceClient";

export const metadata: Metadata = {
  title: "Push-up Analysis | AICoaching",
  description: "AI kinematic analysis for push-ups.",
};

export default function PushupAnalysisPage() {
  return (
    <div className="flex flex-col min-h-screen">
      <AnalysisWorkspaceClient exerciseType="pushup" />
    </div>
  );
}
