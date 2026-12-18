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
      if (data.role === "platform_admin" || data.role === "compliance_reviewer") {
        navigate("/admin");
      } else if (data.role === "hotel_admin" || data.role === "hotel_staff") {
        navigate("/hotel");
      } else {
        navigate("/member");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <PortalShell portalName="Sign In" subtitle="Authenticate into the Admin, Hotel, or Member portal.">
      <div className="max-w-md rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <form onSubmit={submit} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              required
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              required
            />
          </div>
          {error && <p className="text-xs text-red-600">{error}</p>}
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-md bg-[#080C17] py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50"
          >
            {loading ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <div className="mt-5 pt-4 border-t border-slate-100">
          <p className="text-xs font-medium text-slate-500 mb-2">Quick-fill seeded dev accounts:</p>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => { setEmail("admin@chabilelo.in"); setPassword("Admin@123"); }}
              className="rounded border border-slate-200 px-2.5 py-1 text-xs hover:bg-slate-50"
            >
              Platform Admin
            </button>
            <button
              type="button"
              onClick={() => { setEmail("hotel@chabilelo.in"); setPassword("Hotel@123"); }}
              className="rounded border border-slate-200 px-2.5 py-1 text-xs hover:bg-slate-50"
            >
              Demo Hotel (45 rooms)
            </button>
            <button
              type="button"
              onClick={() => { setEmail("member@chabilelo.in"); setPassword("Member@123"); }}
              className="rounded border border-slate-200 px-2.5 py-1 text-xs hover:bg-slate-50"
            >
              Unverified Member
            </button>
          </div>
        </div>
      </div>
    </PortalShell>
  );
}
