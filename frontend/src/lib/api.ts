import type {
  AreasResponse,
  MetadataResponse,
  RecommendationResponse,
  UserPreferences,
} from "./types";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...init?.headers,
      },
    });
  } catch {
    throw new Error(
      `Cannot reach API at ${API_BASE}. Check NEXT_PUBLIC_API_URL on Vercel and CORS_ORIGINS / CORS_ORIGIN_REGEX on Railway.`,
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
    throw new Error(detail || `Request failed (${response.status})`);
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
