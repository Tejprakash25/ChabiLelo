import { PortalShell } from "../../components/PortalShell";

const categories = [
  "Pilgrimage & Spiritual",
  "Beach & Seashore",
  "River & Lakeside",
  "Jungle, Forest & Wildlife",
  "Himalayan & Mountain",
  "City & Business",
  "Heritage, Desert & Wellness"
];

export function MemberDiscoverPage() {
  return (
    <PortalShell
      portalName="Member Discovery"
      subtitle="Only accessible to individually verified members. Accommodation-only basic standard; GST & meals extra."
    >
      <div className="flex flex-wrap gap-2 mb-6">
        {categories.map((cat) => (
          <span
            key={cat}
            className="px-3 py-1.5 rounded-full text-xs font-medium bg-white border border-stone-200 text-stone-700"
          >
            {cat}
          </span>
        ))}
      </div>
      <div className="rounded-lg border border-dashed border-stone-300 bg-white p-8 text-sm text-stone-500">
        Multi-category search results, room availability, and upfront peak-date charge disclosures will render here in Phase 4.
      </div>
    </PortalShell>
  );
}
