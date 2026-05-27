import { Sparkles } from "lucide-react";

interface SummaryCardProps {
  summary: string;
}

export function SummaryCard({ summary }: SummaryCardProps) {
  return (
    <div className="mb-6 flex gap-4 rounded-xl border border-[#e4bebc] bg-primary-fixed p-5 shadow-sm">
      <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-surface shadow-sm">
        <Sparkles className="h-5 w-5 fill-primary text-primary" />
      </div>
      <div>
        <p className="text-xs font-semibold uppercase tracking-wider text-primary">
          AI Match Summary
        </p>
        <p className="mt-1 text-lg leading-relaxed text-on-surface-variant">{summary}</p>
      </div>
    </div>
  );
}
