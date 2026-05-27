interface StatsBarProps {
  restaurantCount: number;
  areaCount: number;
}

export function StatsBar({ restaurantCount, areaCount }: StatsBarProps) {
  return (
    <aside className="mb-8 flex flex-wrap gap-4 text-sm text-secondary">
      <span className="rounded-lg border border-surface-variant bg-surface px-4 py-2">
        <strong className="font-display text-primary">
          {restaurantCount.toLocaleString()}
        </strong>{" "}
        restaurants
      </span>
      <span className="rounded-lg border border-surface-variant bg-surface px-4 py-2">
        <strong className="font-display text-primary">{areaCount}</strong> areas
      </span>
    </aside>
  );
}
