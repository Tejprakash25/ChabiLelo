import { Link } from "react-router-dom";
import { Building2, Compass, ShieldCheck } from "lucide-react";
import { PortalShell } from "../components/PortalShell";

const portals = [
  {
    to: "/admin",
    title: "Admin",
    desc: "Approve hotels, check documents, verify 20% payments, and manage platform rules.",
    icon: ShieldCheck
  },
  {
    to: "/hotel",
    title: "Hotel",
    desc: "Apply with a 40+ room property, upload documents, sell plans, and submit 20% payments.",
    icon: Building2
  },
  {
    to: "/member",
    title: "Member",
    desc: "Check your membership status and explore partner hotels once your account is active.",
    icon: Compass
  }
];

export function LandingPage() {
  return (
    <PortalShell portalName="Home" subtitle="Choose a portal to continue.">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        {portals.map(({ to, title, desc, icon: Icon }) => (
          <Link
            key={to}
            to={to}
            className="block rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-6 hover:border-[var(--primary)] transition-colors"
          >
            <Icon className="w-5 h-5 text-[var(--primary)] mb-3" />
            <h2 className="text-base font-semibold text-[var(--foreground)] mb-1.5">{title}</h2>
            <p className="text-sm text-[var(--muted-foreground)]">{desc}</p>
          </Link>
        ))}
      </div>
    </PortalShell>
  );
}
