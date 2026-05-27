import { Search, UtensilsCrossed } from "lucide-react";

interface EmptyStateProps {
  hints: string[];
}

export function EmptyState({ hints }: EmptyStateProps) {
  const items =
    hints.length > 0
      ? hints
      : [
          "Try a different neighborhood (e.g. Indiranagar, Koramangala, HSR)",
          "Lower minimum rating or relax budget",
          "Use a broader cuisine (e.g. Indian)",
        ];

  return (
    <div className="mx-auto max-w-md rounded-xl border border-surface-variant bg-surface p-8 text-center shadow-md">
      <div className="relative mx-auto mb-6 flex h-24 w-24 items-center justify-center rounded-full bg-surface-container-low text-secondary">
        <Search className="h-12 w-12" />
        <UtensilsCrossed className="absolute bottom-2 right-2 h-7 w-7 rounded-full bg-surface p-1 text-primary" />
      </div>
      <h2 className="font-display text-2xl font-bold">No restaurants match</h2>
      <p className="mt-3 text-secondary">
        Try relaxing your area, cuisine, minimum rating, or budget filters.
      </p>
      <ul className="mt-4 list-inside list-disc text-left text-sm text-secondary">
        {items.map((hint) => (
          <li key={hint}>{hint}</li>
        ))}
      </ul>
    </div>
  );
}
