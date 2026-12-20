import { Link, useNavigate } from "react-router-dom";
import { LogIn, LogOut } from "lucide-react";
import { clearAuthSession, getStoredRole } from "../lib/api";

interface PortalShellProps {
  portalName: string;
  subtitle: string;
  children: React.ReactNode;
}

const ROLE_LABELS: Record<string, string> = {
  platform_admin: "Admin",
  finance_reviewer: "Finance",
  compliance_reviewer: "Compliance",
  hotel_admin: "Hotel",
  hotel_staff: "Hotel Staff",
  member: "Member"
};

export function PortalShell({ portalName, subtitle, children }: PortalShellProps) {
  const navigate = useNavigate();
  const role = getStoredRole();

  const handleLogout = () => {
    clearAuthSession();
    navigate("/login");
  };

  return (
    <div className="min-h-screen flex flex-col bg-[var(--background)] text-[var(--foreground)]">
      <header className="border-b border-[var(--header-border)] bg-[var(--header-bg)] text-[var(--header-fg)]">
        <div className="max-w-6xl mx-auto px-6 h-14 flex items-center justify-between gap-4">
          <Link to="/" className="flex items-center gap-3 font-semibold tracking-tight text-[var(--header-fg)]">
            <img src="/chabilelo-logo.svg" alt="ChabiLelo" className="w-8 h-8 rounded-[6px]" />
            <span className="text-base">ChabiLelo</span>
            <span className="text-xs font-normal text-[var(--header-muted)] border-l border-[var(--header-border)] pl-3">
              {portalName}
            </span>
          </Link>
          <div className="flex items-center gap-3 text-xs">
            <span className="hidden sm:inline text-[var(--header-muted)]">Goodlad Twinstars</span>
            {role ? (
              <button
                onClick={handleLogout}
                className="h-8 inline-flex items-center gap-1.5 rounded-[6px] border border-[var(--header-border)] px-3 text-[var(--header-fg)] hover:border-[var(--primary)] transition-colors"
              >
                <LogOut className="w-3.5 h-3.5" />
                <span>Sign out ({ROLE_LABELS[role] ?? role})</span>
              </button>
            ) : (
              <Link
                to="/login"
                className="h-8 inline-flex items-center gap-1.5 rounded-[6px] bg-[var(--primary)] px-3 font-medium text-[var(--primary-foreground)] hover:bg-[var(--primary-hover)] transition-colors"
              >
                <LogIn className="w-3.5 h-3.5" />
                <span>Sign in</span>
              </Link>
            )}
          </div>
        </div>
      </header>
      <main className="max-w-6xl w-full mx-auto px-6 py-8 flex-1">
        <p className="text-sm text-[var(--muted-foreground)] mb-6 max-w-2xl">{subtitle}</p>
        {children}
      </main>
    </div>
  );
}
