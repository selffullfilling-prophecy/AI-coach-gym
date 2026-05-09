import { proxyBackendJson } from "@/lib/backend";

export async function POST(req: Request) {
  return proxyBackendJson("/auth/register", {
    method: "POST",
    body: JSON.stringify(await req.json()),
  });
}
