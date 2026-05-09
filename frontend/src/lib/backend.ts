export function backendUrl() {
  return process.env.AI_COACH_API_BASE_URL || "http://127.0.0.1:8000";
}

export async function proxyBackendJson(path: string, init: RequestInit) {
  const response = await fetch(`${backendUrl()}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init.headers || {}),
    },
  });

  const text = await response.text();
  const data = text ? JSON.parse(text) : {};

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
