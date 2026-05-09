import { NextRequest, NextResponse } from "next/server";

export async function POST(req: NextRequest) {
  try {
    const formData = await req.formData();
    
    // We need to forward this form data to the FastAPI backend.
    const backendUrl = process.env.AI_COACH_API_BASE_URL || "http://127.0.0.1:8000";
    
    const response = await fetch(`${backendUrl}/analyses`, {
      method: "POST",
      body: formData,
      // Note: Do NOT set Content-Type header manually when sending FormData via fetch, 
      // the browser/Node will set it automatically with the correct boundary.
    });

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
    console.error("Error in proxying /analyses:", error);
    return NextResponse.json(
      { error: "Internal Server Error in Next.js Proxy" },
      { status: 500 }
    );
  }
}
