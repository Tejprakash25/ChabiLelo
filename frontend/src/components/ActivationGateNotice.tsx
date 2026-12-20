import { Lock } from "lucide-react";

interface Props {
  membershipCode?: string | null;
  message?: string;
}

export function ActivationGateNotice({
  membershipCode,
  message = "Your account is waiting for payment verification."
}: Props) {
  return (
    <div className="max-w-lg rounded-[8px] border border-[var(--warning-border)] bg-[var(--warning-bg)] p-6">
      <div className="flex items-center gap-2 text-[var(--warning)] font-semibold text-sm mb-2">
        <Lock className="w-4 h-4" />
        <span>Account Pending Verification</span>
      </div>
      <p className="text-sm text-[var(--foreground)] mb-3">{message}</p>
      {membershipCode && (
        <p className="text-xs text-[var(--muted-foreground)]">
          Membership ID: <span className="font-mono font-semibold text-[var(--foreground)]">{membershipCode}</span>
        </p>
      )}
      <p className="text-xs text-[var(--muted-foreground)] mt-4">
        Hotel listings and stay bookings open automatically as soon as your hotel&apos;s payment is verified.
      </p>
    </div>
  );
}
