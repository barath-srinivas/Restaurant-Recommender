"use client";

import { useCallback, useEffect, useState } from "react";
import { fetchAreas, fetchMetadata, fetchRecommendations } from "@/lib/api";
import type { RecommendationResponse, UserPreferences } from "@/lib/types";
import { Header } from "@/components/Header";
import { Hero } from "@/components/Hero";
import { IdleState } from "@/components/IdleState";
import { LoadingOverlay } from "@/components/LoadingOverlay";
import { ResultsView } from "@/components/ResultsView";
import { SearchForm } from "@/components/SearchForm";
import { StatsBar } from "@/components/StatsBar";

export default function HomePage() {
  const [areas, setAreas] = useState<string[]>([]);
  const [restaurantCount, setRestaurantCount] = useState(0);
  const [areaCount, setAreaCount] = useState(0);
  const [loading, setLoading] = useState(false);
  const [bootError, setBootError] = useState<string | null>(null);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [response, setResponse] = useState<RecommendationResponse | null>(null);
  const [lastArea, setLastArea] = useState("");
  const [showSummary, setShowSummary] = useState(true);
  const [hasSearched, setHasSearched] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        const [metadata, areasResponse] = await Promise.all([
          fetchMetadata(),
          fetchAreas(),
        ]);
        setRestaurantCount(metadata.restaurant_count);
        setAreaCount(metadata.area_count);
        setAreas(areasResponse.areas);
      } catch (err) {
        setBootError(
          err instanceof Error
            ? err.message
            : "Could not reach the API. Start the backend with `python -m src.main api`.",
        );
      }
    }
    load();
  }, []);

  const handleSubmit = useCallback(
    async (preferences: UserPreferences, withSummary: boolean) => {
      setLoading(true);
      setSubmitError(null);
      setShowSummary(withSummary);
      setLastArea(preferences.location);
      setHasSearched(true);

      try {
        const result = await fetchRecommendations(preferences);
        setResponse(result);
      } catch (err) {
        setResponse(null);
        setSubmitError(
          err instanceof Error ? err.message : "Failed to fetch recommendations.",
        );
      } finally {
        setLoading(false);
      }
    },
    [],
  );

  return (
    <main className="mx-auto min-h-screen max-w-6xl px-4 py-8 md:px-8">
      <Header />
      <Hero />

      {bootError ? (
        <div
          className="mb-6 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-red-800"
          role="alert"
        >
          {bootError}
        </div>
      ) : (
        <StatsBar restaurantCount={restaurantCount} areaCount={areaCount} />
      )}

      <SearchForm
        areas={areas}
        defaultTopK={5}
        disabled={loading || !!bootError}
        onSubmit={handleSubmit}
      />

      {submitError && (
        <div
          className="mt-6 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-red-800"
          role="alert"
        >
          {submitError}
        </div>
      )}

      <div className="mt-10">
        {loading && <LoadingOverlay />}
        {!loading && !hasSearched && <IdleState />}
        {!loading && hasSearched && response && (
          <ResultsView
            response={response}
            areaLabel={lastArea}
            showSummary={showSummary}
          />
        )}
      </div>
    </main>
  );
}
