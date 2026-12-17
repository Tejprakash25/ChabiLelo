import { PortalShell } from "../../components/PortalShell";

const modules = [
  "Property Profile & Eligibility (40+ Rooms / <=5 Hotels Group)",
  "KYC Documents, Licences & Mandatory Affidavit Uploads",
  "Room Contribution & Availability Calendar (Regular / Peak)",
  "Membership Sales Ledger & 20% Remittance Tracking",
  "Mandatory Initial Sales Training Nominee"
];

export function HotelDashboard() {
  return (
    <PortalShell
      portalName="Hotel Portal"
      subtitle="Isolated workspace for participating independent hotels."
    >
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {modules.map((item) => (
          <div key={item} className="rounded-lg border border-stone-200 bg-white p-5">
            <p className="text-sm font-medium text-stone-900">{item}</p>
            <p className="text-xs text-stone-500 mt-1">Scoped strictly to your hotel_id.</p>
          </div>
        ))}
      </div>
    </PortalShell>
  );
}
