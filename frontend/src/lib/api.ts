const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

export function getAuthToken(): string | null {
  return localStorage.getItem("chabilelo_token");
}

export function getStoredRole(): string | null {
  return localStorage.getItem("chabilelo_role");
}

export function setAuthSession(token: string, role: string): void {
  localStorage.setItem("chabilelo_token", token);
  localStorage.setItem("chabilelo_role", role);
}

export function clearAuthSession(): void {
  localStorage.removeItem("chabilelo_token");
  localStorage.removeItem("chabilelo_role");
}

export async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getAuthToken();
  const headers = new Headers(options.headers);
  if (!(options.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: `HTTP ${res.status}` }));
    const detail =
      typeof body.detail === "string"
        ? body.detail
        : body.detail?.message
          ? `${body.detail.message} ${(body.detail.missing_items || []).join(" ")}`
          : `HTTP ${res.status}`;
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export async function downloadProtectedFile(path: string, filename: string): Promise<void> {
  const token = getAuthToken();
  const res = await fetch(`${API_BASE}${path}`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {}
  });
  if (!res.ok) {
    throw new Error(`Download failed (HTTP ${res.status})`);
  }
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}
