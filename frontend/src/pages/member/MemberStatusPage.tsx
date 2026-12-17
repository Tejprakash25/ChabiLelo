import { Link } from "react-router-dom";
import { PortalShell } from "../../components/PortalShell";
import { ActivationGateNotice } from "../../components/ActivationGateNotice";

export function MemberStatusPage() {
  return (
    <PortalShell
      portalName="Member Portal"
      subtitle="Pre-activation view — directory and availability remain strictly blocked until 20% share verification."
    >
      <ActivationGateNotice membershipCode="CHB-DEMO-0001" />
      <div className="mt-6">
        <Link
          to="/member/discover"
          className="text-sm font-medium text-amber-800 underline underline-offset-4"
        >
          Preview post-activation Discovery screen (API remains gated on server) →
        </Link>
      </div>
    </PortalShell>
  );
}
