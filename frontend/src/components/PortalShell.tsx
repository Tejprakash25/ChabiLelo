import { Link, useNavigate } from "react-router-dom";
import { LogIn, LogOut } from "lucide-react";
import { clearAuthSession, getStoredRole } from "../lib/api";

interface PortalShellProps {
  portalName: string;
  subtitle: string;
  children: React.ReactNode;
}

export function PortalShell({ portalName, subtitle, children }: PortalShellProps) {
  const navigate = useNavigate();
  const role = getStoredRole();

  const handleLogout = () => {
    clearAuthSession();
    navigate("/login");
  };

  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b border-slate-800 bg-[#080C17] text-white">
        <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-3 font-semibold tracking-tight text-white">
            <img
              src="/chabilelo-logo.svg"
              alt="ChabiLelo"
              className="w-9 h-9 rounded-md border border-cyan-500/20"
            />
            <span className="text-base">ChabiLelo</span>
            <span className="text-xs font-normal text-cyan-300/90 border-l border-slate-700 pl-3">
              {portalName}
            </span>
          </Link>
          <div className="flex items-center gap-4 text-xs">
            <span className="hidden sm:inline text-slate-400">Goodlad Twinstars · Phase 2</span>
            {role ? (
              <button
                onClick={handleLogout}
                className="inline-flex items-center gap-1.5 rounded-md border border-slate-700 px-2.5 py-1.5 text-slate-200 hover:border-cyan-400 hover:text-white transition"
              >
                <LogOut className="w-3.5 h-3.5" />
                <span>Sign out ({role})</span>
              </button>
            ) : (
              <Link
                to="/login"
                className="inline-flex items-center gap-1.5 rounded-md bg-cyan-600 px-3 py-1.5 font-medium text-white hover:bg-cyan-500 transition"
              >
                <LogIn className="w-3.5 h-3.5" />
                <span>Sign in</span>
              </Link>
            )}
          </div>
        </div>
      </header>
      <main className="max-w-6xl w-full mx-auto px-6 py-8 flex-1">
        <p className="text-sm text-slate-600 mb-6">{subtitle}</p>
        {children}
      </main>
    </div>
  );
}
