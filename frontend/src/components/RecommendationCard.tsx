import Image from "next/image";
import { MapPin, Sparkles, Star } from "lucide-react";
import type { Recommendation } from "@/lib/types";

const GRADIENTS = [
  "linear-gradient(135deg, #ffdad8 0%, #f3f4f3 50%, #eeeeed 100%)",
  "linear-gradient(135deg, #ffdea8 0%, #f3f4f3 60%, #e8e8e7 100%)",
  "linear-gradient(135deg, #e4e2e1 0%, #f9f9f8 50%, #eeeeed 100%)",
  "linear-gradient(135deg, #ffdad8 20%, #ffffff 80%)",
  "linear-gradient(135deg, #ffdea8 10%, #f3f4f3 90%)",
];

interface RecommendationCardProps {
  recommendation: Recommendation;
  areaLabel: string;
  featured?: boolean;
}

export function RecommendationCard({
  recommendation,
  areaLabel,
  featured = false,
}: RecommendationCardProps) {
  const gradient = GRADIENTS[(recommendation.rank - 1) % GRADIENTS.length];
  const cost = new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(recommendation.estimated_cost);

  return (
    <article
      className={`flex flex-col overflow-hidden rounded-xl border border-surface-variant bg-surface shadow-md transition-shadow hover:shadow-lg ${
        featured ? "md:col-span-2" : ""
      }`}
    >
      <div className="relative aspect-video overflow-hidden bg-surface-container">
        {recommendation.image_url ? (
          <Image
            src={recommendation.image_url}
            alt={`${recommendation.name} — ${recommendation.cuisine}`}
            fill
            className="object-cover"
            sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
          />
        ) : (
          <div
            className="absolute inset-0 bg-cover bg-center"
            style={{ background: gradient }}
          />
        )}
        <span className="absolute left-3 top-3 z-10 flex h-8 w-8 items-center justify-center rounded-full bg-primary font-display text-sm font-bold text-white shadow">
          {recommendation.rank}
        </span>
        <span className="absolute right-3 top-3 z-10 flex items-center gap-1 rounded-full bg-gold px-3 py-1 text-sm font-semibold text-[#271900] shadow">
          {recommendation.rating.toFixed(1)}
          <Star className="h-4 w-4 fill-[#271900]" />
        </span>
      </div>

      <div className="flex flex-1 flex-col p-4">
        <h3 className="font-display text-xl font-semibold text-on-surface">
          {recommendation.name}
        </h3>
        <p className="mt-1 flex items-center gap-1 text-secondary">
          <MapPin className="h-4 w-4" />
          {areaLabel}
        </p>
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <span className="rounded bg-surface-container px-2 py-1 text-xs font-medium text-on-surface-variant">
            {recommendation.cuisine}
          </span>
          <span className="text-sm font-medium text-on-surface-variant">
            {cost} for two
          </span>
        </div>
      </div>

      <div className="flex gap-3 border-t border-surface-variant bg-surface-container-low p-3">
        <Sparkles className="h-5 w-5 shrink-0 text-primary" />
        <p className="text-sm italic leading-relaxed text-on-surface-variant">
          {recommendation.explanation}
        </p>
      </div>
    </article>
  );
}
