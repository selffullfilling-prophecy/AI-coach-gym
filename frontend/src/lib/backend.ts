export function backendUrl() {
  return process.env.AI_COACH_API_BASE_URL || "http://127.0.0.1:8000";
}

export async function proxyBackendJson(path: string, init: RequestInit) {
  let response: Response;
  try {
    response = await fetch(`${backendUrl()}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(init.headers || {}),
      },
    });
  } catch {
    return Response.json(
      {
        error: "Không kết nối được backend API. Hãy chạy FastAPI ở " + backendUrl() + ".",
      },
      { status: 503 },
    );
  }

  const text = await response.text();
  let data: Record<string, unknown> = {};
  try {
    data = text ? JSON.parse(text) : {};
  } catch {
    data = { error: text || "Backend returned a non-JSON response." };
  }

  if (!response.ok) {
    return Response.json(
      {
        error: data.detail || data.error || "Backend request failed.",
        details: data,
      },
      { status: response.status },
    );
  }

  return Response.json(data, { status: response.status });
}
