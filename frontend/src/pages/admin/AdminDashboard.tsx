import { useEffect, useState } from "react";
import { Check, Download, X } from "lucide-react";
import { PortalShell } from "../../components/PortalShell";
import { apiFetch, downloadProtectedFile } from "../../lib/api";
import type { HotelDossier, HotelQueueItem, PlatformConfig } from "../../types/domain";

export function AdminDashboard() {
  const [tab, setTab] = useState<"queue" | "config">("queue");
  const [hotels, setHotels] = useState<HotelQueueItem[]>([]);
  const [selectedDossier, setSelectedDossier] = useState<HotelDossier | null>(null);
  const [configs, setConfigs] = useState<PlatformConfig[]>([]);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadQueue = async () => {
    setError(null);
    try {
      const [hList, cList] = await Promise.all([
        apiFetch<HotelQueueItem[]>("/admin/hotels"),
        apiFetch<PlatformConfig[]>("/admin/config")
      ]);
      setHotels(hList);
      setConfigs(cList);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign in as Platform Admin to access this queue.");
    }
  };

  useEffect(() => {
    loadQueue();
  }, []);

  const openDossier = async (hotelId: string) => {
    setError(null);
    try {
      const d = await apiFetch<HotelDossier>(`/admin/hotels/${hotelId}/dossier`);
      setSelectedDossier(d);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load dossier");
    }
  };

  const reviewDoc = async (docId: string, verification_status: "verified" | "rejected") => {
    if (!selectedDossier) return;
    setError(null);
    try {
      await apiFetch(`/admin/documents/${docId}/review`, {
        method: "PATCH",
        body: JSON.stringify({
          verification_status,
          reviewer_notes: verification_status === "verified" ? "Verified by admin" : "Needs clearer scan"
        })
      });
      setFeedback(`Document marked ${verification_status}.`);
      await openDossier(selectedDossier.hotel.id);
      await loadQueue();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Document review failed");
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
      setFeedback(`Hotel status updated to ${status.toUpperCase()}.`);
      await openDossier(hotelId);
      await loadQueue();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Status update blocked");
    }
  };

  return (
    <PortalShell
      portalName="Admin Portal"
      subtitle="Verify hotel eligibility (40+ rooms, <=5 hotels), review private KYC documents, and manage PlatformConfig (D01–D18)."
    >
      <div className="flex gap-2 mb-6">
        <button
          onClick={() => setTab("queue")}
          className={`px-4 py-2 rounded-md text-sm font-medium ${tab === "queue" ? "bg-[#080C17] text-white" : "bg-white border border-slate-200 text-slate-700"}`}
        >
          Hotel Approval Queue ({hotels.length})
        </button>
        <button
          onClick={() => setTab("config")}
          className={`px-4 py-2 rounded-md text-sm font-medium ${tab === "config" ? "bg-[#080C17] text-white" : "bg-white border border-slate-200 text-slate-700"}`}
        >
          PlatformConfig (D01–D18)
        </button>
      </div>

      {feedback && <div className="mb-4 rounded-md bg-emerald-50 border border-emerald-200 px-4 py-2.5 text-sm text-emerald-800">{feedback}</div>}
      {error && <div className="mb-4 rounded-md bg-red-50 border border-red-200 px-4 py-2.5 text-sm text-red-700">{error}</div>}

      {tab === "queue" && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-6 space-y-3">
            {hotels.map((h) => (
              <button
                key={h.id}
                onClick={() => openDossier(h.id)}
                className="w-full text-left rounded-xl border border-slate-200 bg-white p-4 hover:border-cyan-600 transition"
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-slate-900">{h.trading_name}</span>
                  <span className="text-xs uppercase font-semibold px-2 py-0.5 rounded bg-slate-100 text-slate-700">
                    {h.status}
                  </span>
                </div>
                <p className="text-xs text-slate-500 mt-1">
                  {h.city}, {h.state} · {h.total_guest_rooms} rooms · Group {h.declared_total_hotels}/5 · KYC{" "}
                  {h.readiness.verified_mandatory_docs}/{h.readiness.required_mandatory_docs}
                </p>
              </button>
            ))}
          </div>

          <div className="lg:col-span-6">
            {selectedDossier ? (
              <div className="rounded-xl border border-slate-200 bg-white p-5 space-y-4">
                <div>
                  <h3 className="text-base font-semibold text-slate-900">{selectedDossier.hotel.trading_name}</h3>
                  <p className="text-xs text-slate-500">{selectedDossier.hotel.legal_entity_name}</p>
                </div>

                {selectedDossier.readiness.missing_items.length > 0 && (
                  <div className="rounded-md bg-amber-50 border border-amber-200 p-3 text-xs text-amber-900">
                    <p className="font-semibold mb-1">Blocking Approval:</p>
                    <ul className="list-disc pl-4 space-y-0.5">
                      {selectedDossier.readiness.missing_items.map((m) => <li key={m}>{m}</li>)}
                    </ul>
                  </div>
                )}

                <div className="space-y-2">
                  <p className="text-xs font-semibold text-slate-700">KYC Documents ({selectedDossier.documents.length})</p>
                  {selectedDossier.documents.map((doc) => (
                    <div key={doc.id} className="flex items-center justify-between gap-2 rounded bg-slate-50 p-2.5 text-xs">
                      <div>
                        <p className="font-medium text-slate-800">{doc.document_type}</p>
                        <p className="text-slate-500 uppercase">{doc.verification_status}</p>
                      </div>
                      <div className="flex items-center gap-1.5">
                        <button
                          onClick={() =>
                            downloadProtectedFile(
                              `/admin/hotels/${selectedDossier.hotel.id}/documents/${doc.id}/download`,
                              `${doc.document_type}.pdf`
                            )
                          }
                          className="p-1.5 rounded border border-slate-300 bg-white hover:bg-slate-100"
                          title="Download private KYC file"
                        >
                          <Download className="w-3.5 h-3.5" />
                        </button>
                        <button
                          onClick={() => reviewDoc(doc.id, "verified")}
                          className="p-1.5 rounded bg-emerald-600 text-white hover:bg-emerald-700"
                          title="Verify"
                        >
                          <Check className="w-3.5 h-3.5" />
                        </button>
                        <button
                          onClick={() => reviewDoc(doc.id, "rejected")}
                          className="p-1.5 rounded bg-red-600 text-white hover:bg-red-700"
                          title="Reject"
                        >
                          <X className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>

                <div className="flex flex-wrap gap-2 pt-2 border-t border-slate-100">
                  <button
                    onClick={() => setHotelStatus(selectedDossier.hotel.id, "approved")}
                    className="rounded-md bg-emerald-700 px-3.5 py-2 text-xs font-medium text-white hover:bg-emerald-800"
                  >
                    Approve Hotel
                  </button>
                  <button
                    onClick={() => setHotelStatus(selectedDossier.hotel.id, "correction_required")}
                    className="rounded-md bg-amber-600 px-3.5 py-2 text-xs font-medium text-white hover:bg-amber-700"
                  >
                    Request Correction
                  </button>
                  <button
                    onClick={() => setHotelStatus(selectedDossier.hotel.id, "rejected")}
                    className="rounded-md bg-red-600 px-3.5 py-2 text-xs font-medium text-white hover:bg-red-700"
                  >
                    Reject
                  </button>
                </div>
              </div>
            ) : (
              <div className="rounded-xl border border-dashed border-slate-300 bg-white p-8 text-sm text-slate-500">
                Select a hotel from the queue to inspect its eligibility gates and KYC documents.
              </div>
            )}
          </div>
        </div>
      )}

      {tab === "config" && (
        <div className="rounded-xl border border-slate-200 bg-white overflow-hidden">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b border-slate-200 text-slate-600">
              <tr>
                <th className="p-3">Ref</th>
                <th className="p-3">Key</th>
                <th className="p-3">Value</th>
                <th className="p-3">Status</th>
                <th className="p-3">Description</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {configs.map((c) => (
                <tr key={c.key}>
                  <td className="p-3 font-mono text-slate-500">{c.decision_ref ?? "-"}</td>
                  <td className="p-3 font-mono font-medium text-slate-900">{c.key}</td>
                  <td className="p-3 font-mono text-cyan-800">{c.value}</td>
                  <td className="p-3">{c.is_finalized ? "Finalized" : "Open"}</td>
                  <td className="p-3 text-slate-600">{c.description}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </PortalShell>
  );
}
