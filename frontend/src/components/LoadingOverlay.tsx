import { Sparkles } from "lucide-react";

export function LoadingOverlay() {
  return (
    <div
      className="mx-auto max-w-sm rounded-2xl border border-surface-variant bg-background/90 p-8 text-center shadow-lg backdrop-blur-sm"
      role="status"
      aria-live="polite"
    >
      <div className="mx-auto h-16 w-16 animate-spin rounded-full border-[3px] border-primary/20 border-t-primary" />
      <Sparkles className="mx-auto -mt-10 mb-2 h-5 w-5 text-primary" />
      <h2 className="font-display text-xl font-semibold">Finding and ranking restaurants...</h2>
      <p className="mt-2 animate-pulse text-sm font-semibold text-secondary">
        Filtering matches → Asking AI → Preparing your list
      </p>
    </div>
  );
}
