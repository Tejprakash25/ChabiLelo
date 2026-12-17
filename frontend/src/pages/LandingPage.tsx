import { Link } from "react-router-dom";
import { Building2, ShieldCheck, Compass } from "lucide-react";
import { PortalShell } from "../components/PortalShell";

const portals = [
  {
    to: "/admin",
    title: "Admin Portal",
    desc: "Hotel eligibility & KYC review, 20% payment verification, PlatformConfig (D01–D18), imbalance reports.",
    icon: ShieldCheck
  },
  {
    to: "/hotel",
    title: "Hotel Portal",
    desc: "40+ room onboarding, legal docs, room inventory calendar, membership sales & 20% remittance.",
    icon: Building2
  },
  {
    to: "/member",
    title: "Member Portal",
    desc: "Pre-activation status lock and post-activation multi-category destination discovery & bookings.",
    icon: Compass
  }
];

export function LandingPage() {
  return (
    <PortalShell
      portalName="Workspace"
      subtitle="Select a portal to inspect or build Phase 1 modules."
    >
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        {portals.map(({ to, title, desc, icon: Icon }) => (
          <Link
            key={to}
            to={to}
            className="block rounded-lg border border-stone-200 bg-white p-6 hover:border-amber-600 transition"
          >
            <Icon className="w-5 h-5 text-amber-700 mb-3" />
            <h2 className="font-semibold text-stone-900 mb-1.5">{title}</h2>
            <p className="text-sm text-stone-600 leading-relaxed">{desc}</p>
          </Link>
        ))}
      </div>
    </PortalShell>
  );
}
