import { useEffect, useState } from "react";
import { PortalShell } from "../../components/PortalShell";
import { ActivationGateNotice } from "../../components/ActivationGateNotice";
import { apiFetch } from "../../lib/api";
import type { DestinationCategory, DiscoverHotel } from "../../types/domain";

export function MemberDiscoverPage() {
  const [categories, setCategories] = useState<DestinationCategory[]>([]);
  const [hotels, setHotels] = useState<DiscoverHotel[]>([]);
  const [lockedMessage, setLockedMessage] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      apiFetch<DestinationCategory[]>("/member/discover/categories"),
      apiFetch<DiscoverHotel[]>("/member/discover/hotels")
    ])
      .then(([cats, list]) => {
        setCategories(cats);
        setHotels(list);
      })
      .catch((err) => {
        setLockedMessage(err instanceof Error ? err.message : "Your account is waiting for payment verification.");
      });
  }, []);

  return (
    <PortalShell portalName="Explore Stays" subtitle="Partner hotels across the ChabiLelo network. Room stay only; meals and GST are extra.">
      {lockedMessage ? (
        <ActivationGateNotice message={lockedMessage} />
      ) : (
        <div className="space-y-6">
          <div className="flex flex-wrap gap-2">
            {categories.map((cat) => (
              <span
                key={cat.slug}
                className="h-7 inline-flex items-center px-3 rounded-[6px] text-xs bg-[var(--card)] border border-[var(--border)] text-[var(--foreground)]"
              >
                {cat.name}
              </span>
            ))}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {hotels.map((h) => (
              <div key={h.property_id} className="rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-5">
                <h3 className="text-base font-semibold text-[var(--foreground)]">{h.property_name}</h3>
                <p className="text-xs text-[var(--muted-foreground)] mt-0.5">
                  {h.city}, {h.state} — {h.total_guest_rooms} rooms
                </p>
                {h.amenities_summary && <p className="text-xs text-[var(--foreground)] mt-3">{h.amenities_summary}</p>}
                {h.extra_charges_disclosure && (
                  <p className="text-xs text-[var(--muted-foreground)] mt-2">{h.extra_charges_disclosure}</p>
                )}
              </div>
            ))}
            {hotels.length === 0 && (
              <div className="md:col-span-2 rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-8 text-sm text-[var(--muted-foreground)]">
                No approved partner hotels are listed yet.
              </div>
            )}
          </div>
        </div>
      )}
    </PortalShell>
  );
}
