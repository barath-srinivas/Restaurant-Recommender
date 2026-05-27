import { Sparkles } from "lucide-react";

export function Header() {
  return (
    <header className="mb-8 flex items-center justify-between border-b border-surface-variant pb-6">
      <h1 className="font-display text-2xl font-bold tracking-tight text-primary">
        TasteFinder
      </h1>
      <Sparkles className="h-6 w-6 text-primary" aria-hidden />
    </header>
  );
}
