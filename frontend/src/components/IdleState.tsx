import { UtensilsCrossed } from "lucide-react";

export function IdleState() {
  return (
    <div className="py-16 text-center">
      <div className="mx-auto mb-4 flex h-32 w-32 items-center justify-center rounded-full bg-surface-container text-secondary/80">
        <UtensilsCrossed className="h-16 w-16" />
      </div>
      <h3 className="font-display text-2xl font-semibold">Set your preferences to begin</h3>
      <p className="mx-auto mt-2 max-w-md text-secondary">
        Our AI analyzes thousands of data points to find the perfect dining spot based on
        your exact criteria.
      </p>
    </div>
  );
}
