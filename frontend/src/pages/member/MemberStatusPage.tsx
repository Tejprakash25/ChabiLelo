import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { CheckCircle2 } from "lucide-react";
import { PortalShell } from "../../components/PortalShell";
import { ActivationGateNotice } from "../../components/ActivationGateNotice";
import { apiFetch } from "../../lib/api";
import type { MemberAccessStatus } from "../../types/domain";

export function MemberStatusPage() {
  const [status, setStatus] = useState<MemberAccessStatus | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiFetch<MemberAccessStatus>("/member/status")
      .then(setStatus)
      .catch((err) => setError(err instanceof Error ? err.message : "Sign in as a member to view your account."));
  }, []);

  return (
    <PortalShell portalName="Member" subtitle="View your membership status and access to partner hotels.">
      {error && (
        <div className="max-w-md rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-5 text-sm text-[var(--muted-foreground)]">
          {error}{" "}
          <Link to="/login" className="font-medium text-[var(--primary)] underline">
            Sign in
          </Link>
        </div>
      )}

      {status && !status.exchange_active && (
        <ActivationGateNotice membershipCode={status.membership_code} message={status.display_message} />
      )}

      {status && status.exchange_active && (
        <div className="max-w-lg rounded-[8px] border border-[var(--success-border)] bg-[var(--success-bg)] p-6 space-y-3">
          <div className="flex items-center gap-2 text-[var(--success)] font-semibold text-sm">
            <CheckCircle2 className="w-4 h-4" />
            <span>Membership Active</span>
          </div>
          <p className="text-sm text-[var(--foreground)]">{status.display_message}</p>
          {status.membership_code && (
            <p className="text-xs text-[var(--muted-foreground)]">
              Membership ID: <span className="font-mono font-semibold text-[var(--foreground)]">{status.membership_code}</span>
            </p>
          )}
          <div className="pt-2">
            <Link
              to="/member/discover"
              className="h-9 inline-flex items-center rounded-[6px] bg-[var(--primary)] px-4 text-xs font-medium text-[var(--primary-foreground)]"
            >
              Explore partner hotels
            </Link>
          </div>
        </div>
      )}
    </PortalShell>
  );
}
