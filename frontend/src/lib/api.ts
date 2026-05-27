import type {
  AreasResponse,
  MetadataResponse,
  RecommendationResponse,
  UserPreferences,
} from "./types";

/**
 * Use same-origin /api/* paths. Next.js rewrites (see next.config.ts) proxy to Railway
 * when NEXT_PUBLIC_API_URL is set on Vercel. Local dev: set NEXT_PUBLIC_API_URL in .env.local.
 */
const API_BASE = "";

function apiUrl(path: string): string {
  return `${API_BASE}${path}`;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const url = apiUrl(path);
  let response: Response;
  try {
    response = await fetch(url, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...init?.headers,
      },
    });
  } catch {
    const backend = process.env.NEXT_PUBLIC_API_URL ?? "(not set — add in Vercel and redeploy)";
    throw new Error(
      `Cannot reach API at ${url}. Set NEXT_PUBLIC_API_URL=${backend} on Vercel, redeploy, and ensure Railway is running.`,
    );
  }

  if (!response.ok) {
    let detail = response.statusText;
    try {
      const body = (await response.json()) as { detail?: string | { msg?: string }[] };
      if (typeof body.detail === "string") {
        detail = body.detail;
      } else if (Array.isArray(body.detail) && body.detail[0]?.msg) {
        detail = body.detail.map((d) => d.msg).join("; ");
      }
    } catch {
      /* use statusText */
    }
    if (response.status === 404 && !process.env.NEXT_PUBLIC_API_URL) {
      detail =
        "API route not found. Set NEXT_PUBLIC_API_URL to your Railway URL in Vercel → Environment Variables, then redeploy.";
    }
    throw new Error(detail || `Request failed (${response.status}) at ${url}`);
  }

  return response.json() as Promise<T>;
}

export function fetchMetadata(): Promise<MetadataResponse> {
  return request<MetadataResponse>("/api/metadata");
}

export function fetchAreas(): Promise<AreasResponse> {
  return request<AreasResponse>("/api/areas");
}

export function fetchRecommendations(
  preferences: UserPreferences,
): Promise<RecommendationResponse> {
  return request<RecommendationResponse>("/api/recommend", {
    method: "POST",
    body: JSON.stringify(preferences),
  });
}

export function checkHealth(): Promise<{ status: string }> {
  return request<{ status: string }>("/api/health");
}
