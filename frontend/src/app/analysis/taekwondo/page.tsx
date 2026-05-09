import { Metadata } from "next";
import AnalysisWorkspaceClient from "@/components/AnalysisWorkspaceClient";

export const metadata: Metadata = {
  title: "Taekwondo Analysis | AICoaching",
  description: "AI kinematic analysis for taekwondo strikes.",
};

export default function TaekwondoAnalysisPage() {
  return (
    <div className="flex flex-col min-h-screen">
      <AnalysisWorkspaceClient exerciseType="taekwondo" />
    </div>
  );
}
