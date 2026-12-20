import { useEffect, useState } from "react";
import { Check, Download, X } from "lucide-react";
import { PortalShell } from "../../components/PortalShell";
import { apiFetch, downloadProtectedFile } from "../../lib/api";
import type {
  FinanceSummary,
  HotelDossier,
  HotelQueueItem,
  PlatformConfig,
  PlatformShareItem
} from "../../types/domain";

const fmtInr = (val: string | number) =>
  `₹${Number(val || 0).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

export function AdminDashboard() {
  const [tab, setTab] = useState<"hotels" | "payments" | "rules">("hotels");
  const [hotels, setHotels] = useState<HotelQueueItem[]>([]);
  const [selectedHotel, setSelectedHotel] = useState<HotelDossier | null>(null);
  const [shares, setShares] = useState<PlatformShareItem[]>([]);
  const [finance, setFinance] = useState<FinanceSummary | null>(null);
  const [configs, setConfigs] = useState<PlatformConfig[]>([]);
  const [verifyAmounts, setVerifyAmounts] = useState<Record<string, string>>({});
  const [verifyRefs, setVerifyRefs] = useState<Record<string, string>>({});
  const [feedback, setFeedback] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadAll = async () => {
    setError(null);
    try {
      const [hList, sList, fin, cList] = await Promise.all([
        apiFetch<HotelQueueItem[]>("/admin/hotels"),
        apiFetch<PlatformShareItem[]>("/admin/shares"),
        apiFetch<FinanceSummary>("/admin/finance/summary"),
        apiFetch<PlatformConfig[]>("/admin/config")
      ]);
      setHotels(hList);
      setShares(sList);
      setFinance(fin);
      setConfigs(cList);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign in as Admin to open this page.");
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const openHotel = async (hotelId: string) => {
    setError(null);
    try {
      const d = await apiFetch<HotelDossier>(`/admin/hotels/${hotelId}/dossier`);
      setSelectedHotel(d);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load hotel details.");
    }
  };

  const reviewDoc = async (docId: string, verification_status: "verified" | "rejected") => {
    if (!selectedHotel) return;
    setError(null);
    try {
      await apiFetch(`/admin/documents/${docId}/review`, {
        method: "PATCH",
        body: JSON.stringify({
          verification_status,
          reviewer_notes: verification_status === "verified" ? "Verified" : "Please upload a clearer copy"
        })
      });
      setFeedback(`Document marked ${verification_status}.`);
      await openHotel(selectedHotel.hotel.id);
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Document review failed.");
    }
  };

  const setHotelStatus = async (hotelId: string, status: string) => {
    setError(null);
    setFeedback(null);
    try {
      await apiFetch(`/admin/hotels/${hotelId}/status`, {
        method: "PATCH",
        body: JSON.stringify({ status, notes: `Updated to ${status}` })
      });
      setFeedback(`Hotel marked ${status.replace("_", " ")}.`);
      await openHotel(hotelId);
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not update hotel status.");
    }
  };

  const handleVerifyShare = async (item: PlatformShareItem) => {
    setError(null);
    setFeedback(null);
    const amt = verifyAmounts[item.share_id] ?? item.total_due_incl_gst;
    const ref = verifyRefs[item.share_id] ?? item.remittance_reference ?? "";
    if (!ref.trim()) {
      setError("Enter payment reference before verifying.");
      return;
    }
    try {
      await apiFetch(`/admin/shares/${item.share_id}/verify`, {
        method: "PATCH",
        body: JSON.stringify({ amount_received: Number(amt), remittance_reference: ref })
      });
      setFeedback(`Payment verified. ${item.member_name}'s account is now active.`);
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Verification failed.");
    }
  };

  const handleSuspendMember = async (membershipId: string, memberName: string) => {
    setError(null);
    setFeedback(null);
    try {
      await apiFetch(`/admin/memberships/${membershipId}/suspend`, {
        method: "PATCH",
        body: JSON.stringify({ reason: "Suspended by admin", refunded: false })
      });
      setFeedback(`${memberName}'s access has been locked.`);
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not lock account.");
    }
  };

  return (
    <PortalShell portalName="Admin" subtitle="Approve hotels, verify 20% share payments, and manage platform rules.">
      <div className="flex flex-wrap gap-2 mb-6">
        <button
          onClick={() => setTab("hotels")}
          className={`h-9 px-4 rounded-[6px] text-sm font-medium border transition-colors ${
            tab === "hotels"
              ? "bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)]"
              : "bg-[var(--card)] text-[var(--foreground)] border-[var(--border)]"
          }`}
        >
          Hotels ({hotels.length})
        </button>
        <button
          onClick={() => setTab("payments")}
          className={`h-9 px-4 rounded-[6px] text-sm font-medium border transition-colors ${
            tab === "payments"
              ? "bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)]"
              : "bg-[var(--card)] text-[var(--foreground)] border-[var(--border)]"
          }`}
        >
          20% Payments ({shares.length})
        </button>
        <button
          onClick={() => setTab("rules")}
          className={`h-9 px-4 rounded-[6px] text-sm font-medium border transition-colors ${
            tab === "rules"
              ? "bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)]"
              : "bg-[var(--card)] text-[var(--foreground)] border-[var(--border)]"
          }`}
        >
          Platform Rules
        </button>
      </div>

      {feedback && (
        <div className="mb-4 rounded-[6px] border border-[var(--success-border)] bg-[var(--success-bg)] px-4 py-2.5 text-sm text-[var(--success)]">
          {feedback}
        </div>
      )}
      {error && (
        <div className="mb-4 rounded-[6px] border border-[var(--destructive-border)] bg-[var(--destructive-bg)] px-4 py-2.5 text-sm text-[var(--destructive)]">
          {error}
        </div>
      )}

      {tab === "hotels" && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-5 space-y-3">
            {hotels.map((h) => (
              <button
                key={h.id}
                onClick={() => openHotel(h.id)}
                className="w-full text-left rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-4 hover:border-[var(--primary)] transition-colors"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold text-[var(--foreground)]">{h.trading_name}</span>
                  <span className="text-xs px-2 py-0.5 rounded-[4px] bg-[var(--surface-subtle)] border border-[var(--border)]">
                    {h.status.replace("_", " ")}
                  </span>
                </div>
                <p className="text-xs text-[var(--muted-foreground)] mt-1 tabular-nums">
                  {h.city}, {h.state} — {h.total_guest_rooms} rooms, docs {h.readiness.verified_mandatory_docs}/{h.readiness.required_mandatory_docs}
                </p>
              </button>
            ))}
          </div>

          <div className="lg:col-span-7">
            {selectedHotel ? (
              <div className="rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-5 space-y-4">
                <div>
                  <h3 className="text-base font-semibold text-[var(--foreground)]">{selectedHotel.hotel.trading_name}</h3>
                  <p className="text-xs text-[var(--muted-foreground)]">{selectedHotel.hotel.legal_entity_name}</p>
                </div>

                {selectedHotel.readiness.missing_items.length > 0 && (
                  <div className="rounded-[6px] border border-[var(--warning-border)] bg-[var(--warning-bg)] p-3 text-xs text-[var(--warning)]">
                    <p className="font-semibold mb-1">Required before approval:</p>
                    <ul className="list-disc pl-4 space-y-0.5">
                      {selectedHotel.readiness.missing_items.map((m) => <li key={m}>{m}</li>)}
                    </ul>
                  </div>
                )}

                <div className="space-y-2">
                  <p className="text-xs font-semibold text-[var(--foreground)]">Documents ({selectedHotel.documents.length})</p>
                  {selectedHotel.documents.map((doc) => (
                    <div key={doc.id} className="flex items-center justify-between gap-2 rounded-[6px] bg-[var(--surface-subtle)] px-3 py-2 text-xs">
                      <div>
                        <p className="font-medium text-[var(--foreground)]">{doc.document_type}</p>
                        <p className="text-[var(--muted-foreground)]">{doc.verification_status}</p>
                      </div>
                      <div className="flex items-center gap-1.5">
                        <button
                          onClick={() => downloadProtectedFile(`/admin/hotels/${selectedHotel.hotel.id}/documents/${doc.id}/download`, `${doc.document_type}.pdf`)}
                          className="h-7 w-7 inline-flex items-center justify-center rounded-[6px] border border-[var(--border)] bg-[var(--card)]"
                          title="Download"
                        >
                          <Download className="w-3.5 h-3.5" />
                        </button>
                        <button
                          onClick={() => reviewDoc(doc.id, "verified")}
                          className="h-7 w-7 inline-flex items-center justify-center rounded-[6px] bg-[var(--success)] text-white"
                          title="Verify"
                        >
                          <Check className="w-3.5 h-3.5" />
                        </button>
                        <button
                          onClick={() => reviewDoc(doc.id, "rejected")}
                          className="h-7 w-7 inline-flex items-center justify-center rounded-[6px] bg-[var(--destructive)] text-white"
                          title="Reject"
                        >
                          <X className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>

                <div className="flex flex-wrap gap-2 pt-3 border-t border-[var(--border)]">
                  <button onClick={() => setHotelStatus(selectedHotel.hotel.id, "approved")} className="h-9 rounded-[6px] bg-[var(--success)] px-4 text-xs font-medium text-white">
                    Approve hotel
                  </button>
                  <button onClick={() => setHotelStatus(selectedHotel.hotel.id, "correction_required")} className="h-9 rounded-[6px] bg-[var(--warning)] px-4 text-xs font-medium text-white">
                    Ask for fixes
                  </button>
                  <button onClick={() => setHotelStatus(selectedHotel.hotel.id, "rejected")} className="h-9 rounded-[6px] bg-[var(--destructive)] px-4 text-xs font-medium text-white">
                    Reject
                  </button>
                </div>
              </div>
            ) : (
              <div className="rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-8 text-sm text-[var(--muted-foreground)]">
                Select a hotel on the left to review its documents and approval status.
              </div>
            )}
          </div>
        </div>
      )}

      {tab === "payments" && (
        <div className="space-y-5">
          {finance && (
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-4">
                <p className="text-xs text-[var(--muted-foreground)]">Active Members</p>
                <p className="text-xl font-semibold tabular-nums mt-1">{finance.active_members} / {finance.total_memberships}</p>
              </div>
              <div className="rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-4">
                <p className="text-xs text-[var(--muted-foreground)]">20% Share Due (excl. GST)</p>
                <p className="text-xl font-semibold tabular-nums mt-1">{fmtInr(finance.total_share_due_excl_gst)}</p>
              </div>
              <div className="rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-4">
                <p className="text-xs text-[var(--muted-foreground)]">Total Received</p>
                <p className="text-xl font-semibold tabular-nums mt-1 text-[var(--success)]">{fmtInr(finance.total_received)}</p>
              </div>
              <div className="rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-4">
                <p className="text-xs text-[var(--muted-foreground)]">Outstanding (incl. GST)</p>
                <p className="text-xl font-semibold tabular-nums mt-1 text-[var(--warning)]">{fmtInr(finance.total_outstanding)}</p>
              </div>
            </div>
          )}

          <div className="rounded-[8px] border border-[var(--border)] bg-[var(--card)] overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-[var(--surface-subtle)] border-b border-[var(--border)] text-[var(--muted-foreground)]">
                <tr>
                  <th className="p-3 font-medium">Hotel & Member</th>
                  <th className="p-3 font-medium">ID</th>
                  <th className="p-3 font-medium text-right">20% + GST</th>
                  <th className="p-3 font-medium">Status</th>
                  <th className="p-3 font-medium">Verify & Unlock</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[var(--border)]">
                {shares.map((s) => (
                  <tr key={s.share_id}>
                    <td className="p-3">
                      <p className="font-medium text-[var(--foreground)]">{s.member_name}</p>
                      <p className="text-[var(--muted-foreground)]">{s.hotel_name}</p>
                    </td>
                    <td className="p-3 font-mono">{s.membership_code}</td>
                    <td className="p-3 text-right tabular-nums font-medium">{fmtInr(s.total_due_incl_gst)}</td>
                    <td className="p-3">{s.exchange_active ? "Active" : "Locked"}</td>
                    <td className="p-3">
                      {s.exchange_active ? (
                        <button
                          onClick={() => handleSuspendMember(s.membership_id, s.member_name)}
                          className="h-8 rounded-[6px] border border-[var(--destructive-border)] px-3 text-xs text-[var(--destructive)]"
                        >
                          Lock access
                        </button>
                      ) : (
                        <div className="flex flex-wrap gap-2">
                          <input
                            type="number"
                            value={verifyAmounts[s.share_id] ?? s.total_due_incl_gst}
                            onChange={(e) => setVerifyAmounts({ ...verifyAmounts, [s.share_id]: e.target.value })}
                            className="h-8 w-28 rounded-[6px] border border-[var(--border)] px-2 text-xs tabular-nums"
                          />
                          <input
                            placeholder="Ref"
                            value={verifyRefs[s.share_id] ?? s.remittance_reference ?? ""}
                            onChange={(e) => setVerifyRefs({ ...verifyRefs, [s.share_id]: e.target.value })}
                            className="h-8 w-32 rounded-[6px] border border-[var(--border)] px-2 text-xs"
                          />
                          <button
                            onClick={() => handleVerifyShare(s)}
                            className="h-8 rounded-[6px] bg-[var(--primary)] px-3 text-xs font-medium text-[var(--primary-foreground)]"
                          >
                            Verify & Unlock
                          </button>
                        </div>
                      )}
                    </td>
                  </tr>
                ))}
                {shares.length === 0 && (
                  <tr>
                    <td colSpan={5} className="p-6 text-center text-[var(--muted-foreground)]">
                      No membership payments recorded yet.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === "rules" && (
        <div className="rounded-[8px] border border-[var(--border)] bg-[var(--card)] overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-[var(--surface-subtle)] border-b border-[var(--border)] text-[var(--muted-foreground)]">
              <tr>
                <th className="p-3 font-medium">Rule</th>
                <th className="p-3 font-medium">Current Value</th>
                <th className="p-3 font-medium">Status</th>
                <th className="p-3 font-medium">Notes</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[var(--border)]">
              {configs.map((c) => (
                <tr key={c.key}>
                  <td className="p-3 font-mono text-[var(--foreground)]">{c.key}</td>
                  <td className="p-3 font-mono font-medium text-[var(--primary)]">{c.value}</td>
                  <td className="p-3">{c.is_finalized ? "Confirmed" : "Open"}</td>
                  <td className="p-3 text-[var(--muted-foreground)]">{c.description}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </PortalShell>
  );
}
