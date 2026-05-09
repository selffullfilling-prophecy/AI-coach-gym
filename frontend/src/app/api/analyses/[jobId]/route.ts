import { NextRequest, NextResponse } from "next/server";

export async function GET(
  req: NextRequest,
  { params }: { params: Promise<{ jobId: string }> }
) {
  try {
    const { jobId } = await params;
    const backendUrl = process.env.AI_COACH_API_BASE_URL || "http://127.0.0.1:8000";
    
    const response = await fetch(`${backendUrl}/analyses/${jobId}`);

    if (!response.ok) {
      const errorText = await response.text();
      return NextResponse.json(
        { error: `Backend error: ${response.status}`, details: errorText },
        { status: response.status }
      );
    }

    const data = await response.json();
    return NextResponse.json(data);
  } catch (error) {
    console.error(`Error in proxying /analyses/${"jobId"}:`, error);
    return NextResponse.json(
      { error: "Internal Server Error in Next.js Proxy" },
      { status: 500 }
    );
  }
}
