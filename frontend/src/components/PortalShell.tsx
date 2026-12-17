import { Link } from "react-router-dom";
import { KeyRound } from "lucide-react";

interface PortalShellProps {
  portalName: string;
  subtitle: string;
  children: React.ReactNode;
}

export function PortalShell({ portalName, subtitle, children }: PortalShellProps) {
  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b border-stone-200 bg-white">
        <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2.5 font-semibold tracking-tight text-stone-900">
            <KeyRound className="w-5 h-5 text-amber-700" />
            <span>ChabiLelo</span>
            <span className="text-xs font-normal text-stone-500 border-l border-stone-300 pl-2.5">
              {portalName}
            </span>
          </Link>
          <span className="text-xs text-stone-500">Goodlad Twinstars · Phase 1</span>
        </div>
      </header>
      <main className="max-w-6xl w-full mx-auto px-6 py-8 flex-1">
        <p className="text-sm text-stone-600 mb-6">{subtitle}</p>
        {children}
      </main>
    </div>
  );
}
