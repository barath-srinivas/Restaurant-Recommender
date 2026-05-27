"use client";

import { FormEvent, useState } from "react";
import type { BudgetTier, UserPreferences } from "@/lib/types";

const BUDGETS: { value: BudgetTier; label: string }[] = [
  { value: "low", label: "Low" },
  { value: "medium", label: "Medium" },
  { value: "high", label: "High" },
];

interface SearchFormProps {
  areas: string[];
  defaultTopK: number;
  disabled?: boolean;
  onSubmit: (preferences: UserPreferences, showSummary: boolean) => void;
}

export function SearchForm({
  areas,
  defaultTopK,
  disabled = false,
  onSubmit,
}: SearchFormProps) {
  const [areaChoice, setAreaChoice] = useState("");
  const [customArea, setCustomArea] = useState("");
  const [budget, setBudget] = useState<BudgetTier>("medium");
  const [cuisine, setCuisine] = useState("");
  const [minRating, setMinRating] = useState(3.5);
  const [additional, setAdditional] = useState("");
  const [topK, setTopK] = useState(defaultTopK);
  const [showSummary, setShowSummary] = useState(true);

  function resolveLocation(): string {
    if (areaChoice === "__custom__") {
      return customArea.trim();
    }
    return areaChoice;
  }

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    const location = resolveLocation();
    if (!location || !cuisine.trim()) {
      return;
    }
    onSubmit(
      {
        location,
        budget,
        cuisine: cuisine.trim(),
        min_rating: minRating,
        additional_preferences: additional.trim() || null,
        top_k: topK,
      },
      showSummary,
    );
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="rounded-xl border border-surface-variant bg-surface p-6 shadow-sm"
    >
      <div className="grid gap-6 md:grid-cols-2">
        <div className="space-y-4">
          <label className="block">
            <span className="text-sm font-semibold">Location</span>
            <select
              required
              value={areaChoice}
              onChange={(e) => setAreaChoice(e.target.value)}
              disabled={disabled}
              className="mt-1 w-full rounded-lg border border-surface-variant bg-background px-3 py-2.5 text-on-surface focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            >
              <option value="">— Select an area —</option>
              {areas.map((area) => (
                <option key={area} value={area}>
                  {area}
                </option>
              ))}
              <option value="__custom__">Other (type below)</option>
            </select>
          </label>

          {areaChoice === "__custom__" && (
            <label className="block">
              <span className="text-sm font-semibold">Custom area</span>
              <input
                type="text"
                value={customArea}
                onChange={(e) => setCustomArea(e.target.value)}
                placeholder="e.g. Indiranagar, Koramangala"
                disabled={disabled}
                className="mt-1 w-full rounded-lg border border-surface-variant bg-background px-3 py-2.5 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
              />
            </label>
          )}

          <fieldset>
            <legend className="text-sm font-semibold">Budget</legend>
            <div className="mt-2 inline-flex rounded-full border border-surface-variant bg-surface-container p-1">
              {BUDGETS.map((tier) => (
                <label
                  key={tier.value}
                  className={`cursor-pointer rounded-full px-4 py-2 text-sm font-semibold transition ${
                    budget === tier.value
                      ? "bg-surface text-on-surface shadow"
                      : "text-secondary"
                  }`}
                >
                  <input
                    type="radio"
                    name="budget"
                    value={tier.value}
                    checked={budget === tier.value}
                    onChange={() => setBudget(tier.value)}
                    className="sr-only"
                    disabled={disabled}
                  />
                  {tier.label}
                </label>
              ))}
            </div>
          </fieldset>

          <label className="block">
            <span className="text-sm font-semibold">Cuisine & tags</span>
            <input
              type="text"
              required
              value={cuisine}
              onChange={(e) => setCuisine(e.target.value)}
              placeholder="e.g. Italian, North Indian"
              disabled={disabled}
              className="mt-1 w-full rounded-lg border border-surface-variant bg-background px-3 py-2.5 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            />
          </label>
        </div>

        <div className="space-y-4">
          <label className="block">
            <span className="text-sm font-semibold">
              Min rating: {minRating.toFixed(1)}
            </span>
            <input
              type="range"
              min={0}
              max={5}
              step={0.5}
              value={minRating}
              onChange={(e) => setMinRating(parseFloat(e.target.value))}
              disabled={disabled}
              className="mt-2 w-full accent-primary"
            />
          </label>

          <label className="block">
            <span className="text-sm font-semibold">Additional context</span>
            <textarea
              value={additional}
              onChange={(e) => setAdditional(e.target.value)}
              placeholder="e.g. family-friendly, quick service, good for dates..."
              maxLength={500}
              rows={4}
              disabled={disabled}
              className="mt-1 w-full resize-none rounded-lg border border-surface-variant bg-background px-3 py-2.5 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
            />
          </label>

          <label className="block">
            <span className="text-sm font-semibold">Results: {topK}</span>
            <input
              type="range"
              min={1}
              max={20}
              step={1}
              value={topK}
              onChange={(e) => setTopK(parseInt(e.target.value, 10))}
              disabled={disabled}
              className="mt-2 w-full accent-primary"
            />
          </label>

          <label className="flex items-center gap-2 text-sm">
            <input
              type="checkbox"
              checked={showSummary}
              onChange={(e) => setShowSummary(e.target.checked)}
              disabled={disabled}
              className="h-4 w-4 rounded accent-primary"
            />
            Show AI summary
          </label>
        </div>
      </div>

      <button
        type="submit"
        disabled={disabled}
        className="mt-6 flex h-12 w-full items-center justify-center gap-2 rounded-lg bg-primary text-base font-semibold text-white shadow-md transition hover:bg-primary-tint disabled:cursor-not-allowed disabled:opacity-60"
      >
        ✨ Get recommendations
      </button>
    </form>
  );
}
