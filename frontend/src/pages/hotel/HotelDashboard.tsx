import { useEffect, useState } from "react";
import { CheckCircle2, FileUp, ShieldAlert } from "lucide-react";
import { PortalShell } from "../../components/PortalShell";
import { apiFetch, getStoredRole } from "../../lib/api";
import type { DestinationCategory, HotelDossier } from "../../types/domain";

const MANDATORY_DOCS = [
  { key: "ownership_proof", label: "Property Ownership / Lease Deed" },
  { key: "business_constitution", label: "Business Constitution (COI / Partnership / LLP)" },
  { key: "pan_card", label: "Entity / Proprietor PAN Card" },
  { key: "authorized_signatory_id", label: "Authorized Signatory ID & Resolution" },
  { key: "signed_affidavit", label: "Executed Affidavit-cum-Declaration" },
  { key: "gst_certificate", label: "GST Certificate (if applicable)" }
];

export function HotelDashboard() {
  const role = getStoredRole();
  const isHotelUser = role === "hotel_admin" || role === "hotel_staff";
  const [tab, setTab] = useState<"dossier" | "apply">(isHotelUser ? "dossier" : "apply");

  // Dossier state
  const [dossier, setDossier] = useState<HotelDossier | null>(null);
  const [categories, setCategories] = useState<DestinationCategory[]>([]);
  const [docType, setDocType] = useState("ownership_proof");
  const [expiryDate, setExpiryDate] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [nomineeName, setNomineeName] = useState("");
  const [nomineeContact, setNomineeContact] = useState("");
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // New application form state
  const [appForm, setAppForm] = useState({
    group_name: "",
    primary_owner_name: "",
    owner_pan: "",
    declared_total_hotels_in_group: 1,
    legal_entity_name: "",
    trading_name: "",
    business_constitution: "company",
    pan_number: "",
    gstin: "",
    authorized_signatory_name: "",
    contact_email: "",
    contact_phone: "",
    property_name: "",
    address: "",
    city: "",
    state: "",
    total_guest_rooms: 40,
    affidavit_accepted: true,
    training_nominee_name: "",
    training_nominee_contact: "",
    hotel_admin_email: "",
    hotel_admin_password: ""
  });

  const loadDossier = async () => {
    if (!isHotelUser) return;
    try {
      const [d, cats] = await Promise.all([
        apiFetch<HotelDossier>("/hotels/me/dossier"),
        apiFetch<DestinationCategory[]>("/hotels/categories")
      ]);
      setDossier(d);
      setCategories(cats);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to load hotel dossier");
    }
  };

  useEffect(() => {
    loadDossier();
  }, [isHotelUser]);

  const handleUploadDoc = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) return;
    setErrorMsg(null);
    setStatusMsg(null);
    const fd = new FormData();
    fd.append("document_type", docType);
    if (expiryDate) fd.append("expiry_date", expiryDate);
    fd.append("file", selectedFile);
    try {
      await apiFetch("/hotels/me/documents", { method: "POST", body: fd });
      setStatusMsg(`Uploaded ${docType} cleanly.`);
      setSelectedFile(null);
      await loadDossier();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Upload failed");
    }
  };

  const handleAddNominee = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    try {
      await apiFetch("/hotels/me/training-nominees", {
        method: "POST",
        body: JSON.stringify({ nominee_name: nomineeName, nominee_contact: nomineeContact })
      });
      setNomineeName("");
      setNomineeContact("");
      setStatusMsg("Training nominee added.");
      await loadDossier();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to add nominee");
    }
  };

  const handleToggleCategory = async (slug: string) => {
    if (!dossier) return;
    const next = dossier.category_slugs.includes(slug)
      ? dossier.category_slugs.filter((s) => s !== slug)
      : [...dossier.category_slugs, slug];
    try {
      await apiFetch("/hotels/me/categories", {
        method: "PUT",
        body: JSON.stringify({ category_slugs: next })
      });
      await loadDossier();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to update categories");
    }
  };

  const handleApplySubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    setStatusMsg(null);
    try {
      const created = await apiFetch<{ id: string; trading_name: string }>("/hotels/apply", {
        method: "POST",
        body: JSON.stringify({
          ...appForm,
          owner_pan: appForm.owner_pan || null,
          gstin: appForm.gstin || null,
          hotel_admin_email: appForm.hotel_admin_email || null,
          hotel_admin_password: appForm.hotel_admin_password || null
        })
      });
      setStatusMsg(`Application submitted for ${created.trading_name}. Sign in with your hotel admin credentials to upload KYC docs.`);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Application rejected");
    }
  };

  return (
    <PortalShell
      portalName="Hotel Portal"
      subtitle="Onboarding application (40+ rooms, <=5 hotels/group), private KYC document uploads, and property setup."
    >
      <div className="flex gap-2 mb-6">
        {isHotelUser && (
          <button
            onClick={() => setTab("dossier")}
            className={`px-4 py-2 rounded-md text-sm font-medium ${tab === "dossier" ? "bg-[#080C17] text-white" : "bg-white border border-slate-200 text-slate-700"}`}
          >
            My Hotel & KYC Uploads
          </button>
        )}
        <button
          onClick={() => setTab("apply")}
          className={`px-4 py-2 rounded-md text-sm font-medium ${tab === "apply" ? "bg-[#080C17] text-white" : "bg-white border border-slate-200 text-slate-700"}`}
        >
          New Hotel Application
        </button>
      </div>

      {statusMsg && <div className="mb-4 rounded-md bg-emerald-50 border border-emerald-200 px-4 py-2.5 text-sm text-emerald-800">{statusMsg}</div>}
      {errorMsg && <div className="mb-4 rounded-md bg-red-50 border border-red-200 px-4 py-2.5 text-sm text-red-700">{errorMsg}</div>}

      {tab === "dossier" && dossier && (
        <div className="space-y-6">
          <div className="rounded-xl border border-slate-200 bg-white p-5 flex flex-wrap items-center justify-between gap-4">
            <div>
              <h2 className="text-lg font-semibold text-slate-900">{dossier.hotel.trading_name}</h2>
              <p className="text-xs text-slate-500">
                {dossier.property?.property_name} · {dossier.property?.city}, {dossier.property?.state} ·{" "}
                <strong>{dossier.property?.total_guest_rooms} rooms</strong> · Group hotels:{" "}
                <strong>{dossier.group.declared_total_hotels}/5</strong>
              </p>
            </div>
            <span className="px-3 py-1 rounded-full text-xs font-semibold uppercase bg-cyan-50 text-cyan-900 border border-cyan-200">
              {dossier.hotel.status}
            </span>
          </div>

          {/* Approval Readiness */}
          <div className="rounded-xl border border-slate-200 bg-white p-5">
            <h3 className="text-sm font-semibold text-slate-900 mb-3 flex items-center gap-2">
              {dossier.readiness.is_ready ? (
                <CheckCircle2 className="w-4 h-4 text-emerald-600" />
              ) : (
                <ShieldAlert className="w-4 h-4 text-amber-600" />
              )}
              Approval Readiness ({dossier.readiness.verified_mandatory_docs}/{dossier.readiness.required_mandatory_docs} Mandatory KYC Verified)
            </h3>
            {dossier.readiness.missing_items.length > 0 ? (
              <ul className="list-disc pl-5 text-xs text-slate-600 space-y-1">
                {dossier.readiness.missing_items.map((m) => (
                  <li key={m}>{m}</li>
                ))}
              </ul>
            ) : (
              <p className="text-xs text-emerald-700">All mandatory eligibility, KYC, affidavit, and training requirements are met.</p>
            )}
          </div>

          {/* KYC Upload Form */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <form onSubmit={handleUploadDoc} className="rounded-xl border border-slate-200 bg-white p-5 space-y-3">
              <h3 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
                <FileUp className="w-4 h-4 text-cyan-700" />
                Upload KYC Document (PDF / JPG / PNG, max 10 MB)
              </h3>
              <select
                value={docType}
                onChange={(e) => setDocType(e.target.value)}
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              >
                {MANDATORY_DOCS.map((d) => (
                  <option key={d.key} value={d.key}>{d.label}</option>
                ))}
              </select>
              <div>
                <label className="block text-xs text-slate-600 mb-1">Expiry Date (optional)</label>
                <input
                  type="date"
                  value={expiryDate}
                  onChange={(e) => setExpiryDate(e.target.value)}
                  className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <input
                type="file"
                accept=".pdf,.jpg,.jpeg,.png"
                onChange={(e) => setSelectedFile(e.target.files?.[0] ?? null)}
                className="block w-full text-xs text-slate-600"
                required
              />
              <button
                type="submit"
                className="rounded-md bg-[#080C17] px-4 py-2 text-xs font-medium text-white hover:bg-slate-800"
              >
                Upload to Private Vault
              </button>

              <div className="pt-3 border-t border-slate-100 space-y-2">
                <p className="text-xs font-medium text-slate-700">Uploaded Documents ({dossier.documents.length})</p>
                {dossier.documents.map((doc) => (
                  <div key={doc.id} className="flex items-center justify-between text-xs bg-slate-50 rounded p-2">
                    <div>
                      <span className="font-medium text-slate-800">{doc.document_type}</span>
                      {doc.reviewer_notes && <p className="text-slate-500">Note: {doc.reviewer_notes}</p>}
                    </div>
                    <span className="uppercase font-semibold text-slate-700">{doc.verification_status}</span>
                  </div>
                ))}
              </div>
            </form>

            <div className="space-y-6">
              {/* Destination Categories */}
              <div className="rounded-xl border border-slate-200 bg-white p-5">
                <h3 className="text-sm font-semibold text-slate-900 mb-3">Multi-Category Property Tags</h3>
                <div className="flex flex-wrap gap-2">
                  {categories.map((cat) => {
                    const active = dossier.category_slugs.includes(cat.slug);
                    return (
                      <button
                        key={cat.slug}
                        type="button"
                        onClick={() => handleToggleCategory(cat.slug)}
                        className={`px-3 py-1 rounded-full text-xs border transition ${
                          active
                            ? "bg-cyan-700 text-white border-cyan-700"
                            : "bg-white text-slate-700 border-slate-300 hover:border-cyan-600"
                        }`}
                      >
                        {cat.name}
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Training Nominee */}
              <form onSubmit={handleAddNominee} className="rounded-xl border border-slate-200 bg-white p-5 space-y-3">
                <h3 className="text-sm font-semibold text-slate-900">Mandatory Sales Training Nominees ({dossier.training_nominees.length})</h3>
                <div className="grid grid-cols-2 gap-2">
                  <input
                    placeholder="Nominee full name"
                    value={nomineeName}
                    onChange={(e) => setNomineeName(e.target.value)}
                    className="rounded-md border border-slate-300 px-3 py-1.5 text-xs"
                    required
                  />
                  <input
                    placeholder="Phone or email"
                    value={nomineeContact}
                    onChange={(e) => setNomineeContact(e.target.value)}
                    className="rounded-md border border-slate-300 px-3 py-1.5 text-xs"
                    required
                  />
                </div>
                <button type="submit" className="rounded-md bg-slate-900 px-3 py-1.5 text-xs text-white">
                  Add Nominee
                </button>
              </form>
            </div>
          </div>
        </div>
      )}

      {tab === "apply" && (
        <form onSubmit={handleApplySubmit} className="rounded-xl border border-slate-200 bg-white p-6 grid grid-cols-1 md:grid-cols-2 gap-4">
          <h2 className="md:col-span-2 text-base font-semibold text-slate-900">
            Hotel Eligibility & Onboarding Application (Min 40 Rooms · Max 5 Hotels/Group)
          </h2>
          <input placeholder="Owner / Group Name" value={appForm.group_name} onChange={(e) => setAppForm({ ...appForm, group_name: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" required />
          <input placeholder="Primary Owner Name" value={appForm.primary_owner_name} onChange={(e) => setAppForm({ ...appForm, primary_owner_name: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" required />
          <input placeholder="Owner PAN (for 5-hotel cap check)" value={appForm.owner_pan} onChange={(e) => setAppForm({ ...appForm, owner_pan: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" />
          <input type="number" min={1} placeholder="Total Hotels in Group (max 5)" value={appForm.declared_total_hotels_in_group} onChange={(e) => setAppForm({ ...appForm, declared_total_hotels_in_group: Number(e.target.value) })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" required />

          <input placeholder="Legal Entity Name" value={appForm.legal_entity_name} onChange={(e) => setAppForm({ ...appForm, legal_entity_name: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" required />
          <input placeholder="Hotel Trading Name" value={appForm.trading_name} onChange={(e) => setAppForm({ ...appForm, trading_name: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" required />
          <input placeholder="Entity PAN (10 chars)" value={appForm.pan_number} onChange={(e) => setAppForm({ ...appForm, pan_number: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" required />
          <input placeholder="GSTIN (optional)" value={appForm.gstin} onChange={(e) => setAppForm({ ...appForm, gstin: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" />
          <input placeholder="Authorized Signatory Name" value={appForm.authorized_signatory_name} onChange={(e) => setAppForm({ ...appForm, authorized_signatory_name: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" required />
          <input type="email" placeholder="Contact Email" value={appForm.contact_email} onChange={(e) => setAppForm({ ...appForm, contact_email: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" required />
          <input placeholder="Contact Phone" value={appForm.contact_phone} onChange={(e) => setAppForm({ ...appForm, contact_phone: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" required />
          <input placeholder="Property Name" value={appForm.property_name} onChange={(e) => setAppForm({ ...appForm, property_name: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" required />
          <input placeholder="Property Address" value={appForm.address} onChange={(e) => setAppForm({ ...appForm, address: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" required />
          <input placeholder="City" value={appForm.city} onChange={(e) => setAppForm({ ...appForm, city: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" required />
          <input placeholder="State" value={appForm.state} onChange={(e) => setAppForm({ ...appForm, state: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" required />
          <input type="number" min={1} placeholder="Total Guest Rooms (min 40)" value={appForm.total_guest_rooms} onChange={(e) => setAppForm({ ...appForm, total_guest_rooms: Number(e.target.value) })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" required />

          <input placeholder="Sales Training Nominee Name" value={appForm.training_nominee_name} onChange={(e) => setAppForm({ ...appForm, training_nominee_name: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" />
          <input placeholder="Sales Training Nominee Contact" value={appForm.training_nominee_contact} onChange={(e) => setAppForm({ ...appForm, training_nominee_contact: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" />
          <input type="email" placeholder="Portal Login Email (optional)" value={appForm.hotel_admin_email} onChange={(e) => setAppForm({ ...appForm, hotel_admin_email: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" />
          <input type="password" placeholder="Portal Login Password (min 6 chars)" value={appForm.hotel_admin_password} onChange={(e) => setAppForm({ ...appForm, hotel_admin_password: e.target.value })} className="rounded-md border border-slate-300 px-3 py-2 text-sm" />

          <label className="md:col-span-2 flex items-center gap-2 text-xs text-slate-700">
            <input
              type="checkbox"
              checked={appForm.affidavit_accepted}
              onChange={(e) => setAppForm({ ...appForm, affidavit_accepted: e.target.checked })}
            />
            I accept the mandatory Affidavit-cum-Declaration confirming genuine legal, ownership, and statutory details.
          </label>
          <button type="submit" className="md:col-span-2 rounded-md bg-[#080C17] py-2.5 text-sm font-medium text-white hover:bg-slate-800">
            Submit Hotel Application
          </button>
        </form>
      )}
    </PortalShell>
  );
}
