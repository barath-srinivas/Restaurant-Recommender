export type BudgetTier = "low" | "medium" | "high";

export interface UserPreferences {
  location: string;
  budget: BudgetTier;
  cuisine: string;
  min_rating: number;
  additional_preferences?: string | null;
  top_k: number;
}

export interface Recommendation {
  rank: number;
  restaurant_id: string;
  name: string;
  cuisine: string;
  rating: number;
  estimated_cost: number;
  explanation: string;
  image_url?: string | null;
}

export interface ResponseMetadata {
  candidate_count: number;
  filters_applied: Record<string, unknown>;
  model: string | null;
  fallback: boolean;
}

export interface RecommendationResponse {
  recommendations: Recommendation[];
  summary: string | null;
  metadata: ResponseMetadata;
  hints: string[];
}

export interface MetadataResponse {
  restaurant_count: number;
  area_count: number;
}

export interface AreasResponse {
  areas: string[];
}
