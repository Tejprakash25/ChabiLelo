import { Lock } from "lucide-react";

interface Props {
  membershipCode?: string | null;
  message?: string;
}

export function ActivationGateNotice({
  membershipCode,
  message = "Exchange access pending payment verification."
}: Props) {
  return (
    <div className="max-w-lg rounded-lg border border-amber-200 bg-amber-50 p-6">
      <div className="flex items-center gap-2 text-amber-900 font-medium mb-2">
        <Lock className="w-4 h-4" />
        <span>Exchange Access Locked</span>
      </div>
      <p className="text-sm text-amber-900/90 mb-3">{message}</p>
      {membershipCode && (
        <p className="text-xs text-amber-800">
          Membership ID: <span className="font-mono font-medium">{membershipCode}</span>
        </p>
      )}
      <p className="text-xs text-stone-600 mt-4">
        Hotel directory, destination search, availability, and booking unlock automatically once your
        originating hotel&apos;s platform verification is complete.
      </p>
    </div>
  );
}
