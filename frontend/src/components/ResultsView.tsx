"use client";

import { ChevronDown, Info } from "lucide-react";
import { useState } from "react";
import type { RecommendationResponse } from "@/lib/types";
import { EmptyState } from "./EmptyState";
import { FallbackBanner } from "./FallbackBanner";
import { RecommendationCard } from "./RecommendationCard";
import { SummaryCard } from "./SummaryCard";

interface ResultsViewProps {
  response: RecommendationResponse;
  areaLabel: string;
  showSummary: boolean;
}

export function ResultsView({ response, areaLabel, showSummary }: ResultsViewProps) {
  const [detailsOpen, setDetailsOpen] = useState(false);

  if (!response.recommendations.length) {
    return <EmptyState hints={response.hints} />;
  }

  const filters = response.metadata.filters_applied;

  return (
    <section className="mt-10">
      {response.metadata.fallback && <FallbackBanner />}
      {showSummary && response.summary && <SummaryCard summary={response.summary} />}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
        {response.recommendations.map((rec) => (
          <RecommendationCard
            key={`${rec.restaurant_id}-${rec.rank}`}
            recommendation={rec}
            areaLabel={areaLabel}
            featured={rec.rank === 1 && response.recommendations.length > 1}
          />
        ))}
      </div>

      <div className="mt-8 overflow-hidden rounded-xl border border-surface-variant bg-surface">
        <button
          type="button"
          onClick={() => setDetailsOpen((open) => !open)}
          className="flex w-full items-center gap-2 px-4 py-4 text-left font-display font-semibold"
        >
          <Info className="h-5 w-5 text-secondary" />
          Search details
          <ChevronDown
            className={`ml-auto h-5 w-5 text-secondary transition ${detailsOpen ? "rotate-180" : ""}`}
          />
        </button>
        {detailsOpen && (
          <div className="grid gap-4 border-t border-surface-variant px-4 py-4 text-sm sm:grid-cols-2 lg:grid-cols-5">
            <Detail label="Query" value={formatQuery(filters)} />
            <Detail label="Area" value={String(filters.location ?? "—")} />
            <Detail label="Budget" value={String(filters.budget ?? "—")} />
            <Detail
              label="Candidates"
              value={String(response.metadata.candidate_count)}
            />
            <Detail
              label="Model"
              value={response.metadata.model ?? "Groq (fallback)"}
            />
          </div>
        )}
      </div>
    </section>
  );
}

function Detail({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <p className="text-xs font-semibold uppercase tracking-wide text-on-surface-variant">
        {label}
      </p>
      <p className="mt-1 text-on-surface">{value}</p>
    </div>
  );
}

function formatQuery(filters: Record<string, unknown>): string {
  const parts = [
    filters.cuisine,
    filters.location,
    filters.budget ? `${filters.budget} budget` : null,
  ].filter(Boolean);
  return parts.length ? parts.join(", ") : "—";
}
