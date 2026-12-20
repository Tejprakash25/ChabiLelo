import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { PortalShell } from "../components/PortalShell";
import { apiFetch, setAuthSession } from "../lib/api";

interface LoginResponse {
  access_token: string;
  role: string;
}

export function LoginPage() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("admin@chabilelo.in");
  const [password, setPassword] = useState("Admin@123");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const data = await apiFetch<LoginResponse>("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password })
      });
      setAuthSession(data.access_token, data.role);
      if (data.role === "platform_admin" || data.role === "compliance_reviewer" || data.role === "finance_reviewer") {
        navigate("/admin");
      } else if (data.role === "hotel_admin" || data.role === "hotel_staff") {
        navigate("/hotel");
      } else {
        navigate("/member");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign in failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <PortalShell portalName="Sign In" subtitle="Sign in to your Admin, Hotel, or Member account.">
      <div className="max-w-md rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-6">
        <form onSubmit={submit} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-[var(--foreground)] mb-1">Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
              required
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-[var(--foreground)] mb-1">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
              required
            />
          </div>
          {error && <p className="text-xs text-[var(--destructive)]">{error}</p>}
          <button
            type="submit"
            disabled={loading}
            className="h-9 w-full rounded-[6px] bg-[var(--primary)] text-sm font-medium text-[var(--primary-foreground)] hover:bg-[var(--primary-hover)] disabled:opacity-50 transition-colors"
          >
            {loading ? "Signing in..." : "Sign in"}
          </button>
        </form>

        <div className="mt-5 pt-4 border-t border-[var(--border)]">
          <p className="text-xs text-[var(--muted-foreground)] mb-2">Demo accounts:</p>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => { setEmail("admin@chabilelo.in"); setPassword("Admin@123"); }}
              className="h-7 rounded-[6px] border border-[var(--border)] px-2.5 text-xs hover:bg-[var(--surface-subtle)]"
            >
              Admin
            </button>
            <button
              type="button"
              onClick={() => { setEmail("hotel@chabilelo.in"); setPassword("Hotel@123"); }}
              className="h-7 rounded-[6px] border border-[var(--border)] px-2.5 text-xs hover:bg-[var(--surface-subtle)]"
            >
              Demo Hotel
            </button>
            <button
              type="button"
              onClick={() => { setEmail("member@chabilelo.in"); setPassword("Member@123"); }}
              className="h-7 rounded-[6px] border border-[var(--border)] px-2.5 text-xs hover:bg-[var(--surface-subtle)]"
            >
              Member
            </button>
          </div>
        </div>
      </div>
    </PortalShell>
  );
}
