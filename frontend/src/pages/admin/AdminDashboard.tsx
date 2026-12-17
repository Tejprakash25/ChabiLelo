import { PortalShell } from "../../components/PortalShell";

const modules = [
  "Hotel Approval Queue (40+ rooms, <=5 hotels/group, KYC & Affidavit)",
  "Individual 20% Platform Share Verification & Member Activation",
  "PlatformConfig Manager (Open Decisions D01–D18)",
  "Exchange Contribution vs. Usage Imbalance Monitor"
];

export function AdminDashboard() {
  return (
    <PortalShell
      portalName="Admin Portal"
      subtitle="Central governance, compliance verification, and revenue-share reconciliation."
    >
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {modules.map((item) => (
          <div key={item} className="rounded-lg border border-stone-200 bg-white p-5">
            <p className="text-sm font-medium text-stone-900">{item}</p>
            <p className="text-xs text-stone-500 mt-1">Phase 1 scaffold ready — connect API in Phase 2/3.</p>
          </div>
        ))}
      </div>
    </PortalShell>
  );
}
