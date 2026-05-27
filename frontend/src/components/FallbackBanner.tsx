import { AlertTriangle } from "lucide-react";

export function FallbackBanner() {
  return (
    <div className="mb-6 flex items-center gap-3 rounded-lg border-b border-gold/30 bg-tertiary-fixed px-4 py-3">
      <AlertTriangle className="h-5 w-5 shrink-0 text-[#795600]" />
      <p className="text-base text-[#271900]">
        <strong>AI ranking unavailable</strong> — showing top-rated matches from your
        filters.
      </p>
    </div>
  );
}
