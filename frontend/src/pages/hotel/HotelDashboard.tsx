import { useEffect, useState } from "react";
import { CheckCircle2, FileUp, ShieldAlert } from "lucide-react";
import { PortalShell } from "../../components/PortalShell";
import { apiFetch, getStoredRole } from "../../lib/api";
import type {
  DestinationCategory,
  HotelDossier,
  HotelMembershipRecord,
  MembershipPlan
} from "../../types/domain";

const REQUIRED_DOCS = [
  { key: "ownership_proof", label: "Property ownership or lease deed" },
  { key: "business_constitution", label: "Company or business registration" },
  { key: "pan_card", label: "PAN card" },
  { key: "authorized_signatory_id", label: "Authorized signatory ID" },
  { key: "signed_affidavit", label: "Signed declaration affidavit" },
  { key: "gst_certificate", label: "GST certificate (optional)" }
];

const fmtInr = (val: string | number) =>
  `₹${Number(val || 0).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

export function HotelDashboard() {
  const role = getStoredRole();
  const isHotelUser = role === "hotel_admin" || role === "hotel_staff";
  const [tab, setTab] = useState<"hotel" | "members" | "apply">(isHotelUser ? "hotel" : "apply");

  const [dossier, setDossier] = useState<HotelDossier | null>(null);
  const [categories, setCategories] = useState<DestinationCategory[]>([]);
  const [plans, setPlans] = useState<MembershipPlan[]>([]);
  const [memberships, setMemberships] = useState<HotelMembershipRecord[]>([]);

  const [docType, setDocType] = useState("ownership_proof");
  const [expiryDate, setExpiryDate] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [nomineeName, setNomineeName] = useState("");
  const [nomineeContact, setNomineeContact] = useState("");

  // Plan & Sale state
  const [planName, setPlanName] = useState("Family 10-Year Plan");
  const [planFee, setPlanFee] = useState("500000");
  const [planNights, setPlanNights] = useState("7");

  const [saleForm, setSaleForm] = useState({
    member_full_name: "",
    member_email: "",
    member_phone: "",
    member_password: "Member@123",
    plan_id: "",
    gross_fee_excl_gst: "500000",
    discount_amount: "0",
    gst_rate_percent: "18",
    customer_payment_reference: ""
  });
  const [payRefs, setPayRefs] = useState<Record<string, string>>({});

  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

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

  const loadHotelData = async () => {
    if (!isHotelUser) return;
    try {
      const [d, cats, pList, mList] = await Promise.all([
        apiFetch<HotelDossier>("/hotels/me/dossier"),
        apiFetch<DestinationCategory[]>("/hotels/categories"),
        apiFetch<MembershipPlan[]>("/hotels/me/plans"),
        apiFetch<HotelMembershipRecord[]>("/hotels/me/memberships")
      ]);
      setDossier(d);
      setCategories(cats);
      setPlans(pList);
      setMemberships(mList);
      if (pList.length > 0 && !saleForm.plan_id) {
        setSaleForm((prev) => ({ ...prev, plan_id: pList[0].id }));
      }
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Could not load hotel data.");
    }
  };

  useEffect(() => {
    loadHotelData();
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
      setStatusMsg("Document uploaded.");
      setSelectedFile(null);
      await loadHotelData();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Upload failed.");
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
      setStatusMsg("Training staff member added.");
      await loadHotelData();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Could not add staff member.");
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
      await loadHotelData();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Could not update categories.");
    }
  };

  const handleCreatePlan = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    setStatusMsg(null);
    try {
      const created = await apiFetch<MembershipPlan>("/hotels/me/plans", {
        method: "POST",
        body: JSON.stringify({
          plan_name: planName,
          base_fee_excl_gst: Number(planFee),
          annual_nights_entitlement: Number(planNights) || null
        })
      });
      setSaleForm((prev) => ({ ...prev, plan_id: created.id, gross_fee_excl_gst: created.base_fee_excl_gst }));
      setStatusMsg(`Created plan "${created.plan_name}".`);
      await loadHotelData();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Could not create plan.");
    }
  };

  const handleRecordSale = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    setStatusMsg(null);
    try {
      const created = await apiFetch<HotelMembershipRecord>("/hotels/me/memberships", {
        method: "POST",
        body: JSON.stringify({
          ...saleForm,
          gross_fee_excl_gst: Number(saleForm.gross_fee_excl_gst),
          discount_amount: Number(saleForm.discount_amount || 0),
          gst_rate_percent: Number(saleForm.gst_rate_percent || 18)
        })
      });
      setStatusMsg(`Saved membership ${created.membership_code}. Submit the 20% share payment to unlock member access.`);
      setSaleForm((prev) => ({ ...prev, member_full_name: "", member_email: "", member_phone: "", customer_payment_reference: "" }));
      await loadHotelData();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Could not record sale.");
    }
  };

  const handleSubmitSharePayment = async (shareId: string, totalDue: string) => {
    const ref = (payRefs[shareId] || "").trim();
    if (!ref) {
      setErrorMsg("Enter a payment reference (UTR / NEFT / cheque number) first.");
      return;
    }
    setErrorMsg(null);
    setStatusMsg(null);
    try {
      await apiFetch(`/hotels/me/shares/${shareId}/submit-payment`, {
        method: "POST",
        body: JSON.stringify({ remittance_reference: ref, amount_submitted: Number(totalDue) })
      });
      setStatusMsg("20% share payment submitted for admin verification.");
      await loadHotelData();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Could not submit payment.");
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
      setStatusMsg(`Application submitted for ${created.trading_name}. Sign in to upload your documents.`);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Application could not be submitted.");
    }
  };

  const netPreview = Math.max(Number(saleForm.gross_fee_excl_gst || 0) - Number(saleForm.discount_amount || 0), 0);
  const sharePreview = netPreview * 0.2;
  const shareGstPreview = sharePreview * (Number(saleForm.gst_rate_percent || 18) / 100);

  return (
    <PortalShell portalName="Hotel" subtitle="Manage your hotel details, documents, membership plans, and 20% platform payments.">
      <div className="flex flex-wrap gap-2 mb-6">
        {isHotelUser && (
          <>
            <button
              onClick={() => setTab("hotel")}
              className={`h-9 px-4 rounded-[6px] text-sm font-medium border transition-colors ${
                tab === "hotel"
                  ? "bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)]"
                  : "bg-[var(--card)] text-[var(--foreground)] border-[var(--border)]"
              }`}
            >
              My Hotel
            </button>
            <button
              onClick={() => setTab("members")}
              className={`h-9 px-4 rounded-[6px] text-sm font-medium border transition-colors ${
                tab === "members"
                  ? "bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)]"
                  : "bg-[var(--card)] text-[var(--foreground)] border-[var(--border)]"
              }`}
            >
              Members & Payments ({memberships.length})
            </button>
          </>
        )}
        <button
          onClick={() => setTab("apply")}
          className={`h-9 px-4 rounded-[6px] text-sm font-medium border transition-colors ${
            tab === "apply"
              ? "bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)]"
              : "bg-[var(--card)] text-[var(--foreground)] border-[var(--border)]"
          }`}
        >
          Apply New Hotel
        </button>
      </div>

      {statusMsg && (
        <div className="mb-4 rounded-[6px] border border-[var(--success-border)] bg-[var(--success-bg)] px-4 py-2.5 text-sm text-[var(--success)]">
          {statusMsg}
        </div>
      )}
      {errorMsg && (
        <div className="mb-4 rounded-[6px] border border-[var(--destructive-border)] bg-[var(--destructive-bg)] px-4 py-2.5 text-sm text-[var(--destructive)]">
          {errorMsg}
        </div>
      )}

      {tab === "hotel" && dossier && (
        <div className="space-y-6">
          <div className="rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-5 flex flex-wrap items-center justify-between gap-4">
            <div>
              <h2 className="text-base font-semibold text-[var(--foreground)]">{dossier.hotel.trading_name}</h2>
              <p className="text-xs text-[var(--muted-foreground)] mt-0.5">
                {dossier.property?.city}, {dossier.property?.state} — {dossier.property?.total_guest_rooms} rooms, group size {dossier.group.declared_total_hotels} of 5
              </p>
            </div>
            <span className="px-3 py-1 rounded-[6px] text-xs font-medium bg-[var(--surface-subtle)] border border-[var(--border)] text-[var(--foreground)]">
              Status: {dossier.hotel.status.replace("_", " ")}
            </span>
          </div>

          <div className="rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-5">
            <h3 className="text-sm font-semibold text-[var(--foreground)] mb-2 flex items-center gap-2">
              {dossier.readiness.is_ready ? (
                <CheckCircle2 className="w-4 h-4 text-[var(--success)]" />
              ) : (
                <ShieldAlert className="w-4 h-4 text-[var(--warning)]" />
              )}
              Approval Checklist ({dossier.readiness.verified_mandatory_docs}/{dossier.readiness.required_mandatory_docs} documents verified)
            </h3>
            {dossier.readiness.missing_items.length > 0 ? (
              <ul className="list-disc pl-5 text-xs text-[var(--muted-foreground)] space-y-1">
                {dossier.readiness.missing_items.map((m) => <li key={m}>{m}</li>)}
              </ul>
            ) : (
              <p className="text-xs text-[var(--success)]">All required checks are complete.</p>
            )}
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <form onSubmit={handleUploadDoc} className="rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-5 space-y-3">
              <h3 className="text-sm font-semibold text-[var(--foreground)] flex items-center gap-2">
                <FileUp className="w-4 h-4 text-[var(--primary)]" />
                Upload Documents (PDF, JPG, or PNG)
              </h3>
              <select
                value={docType}
                onChange={(e) => setDocType(e.target.value)}
                className="h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
              >
                {REQUIRED_DOCS.map((d) => <option key={d.key} value={d.key}>{d.label}</option>)}
              </select>
              <input
                type="date"
                value={expiryDate}
                onChange={(e) => setExpiryDate(e.target.value)}
                className="h-9 w-full rounded-[6px] border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
              />
              <input
                type="file"
                accept=".pdf,.jpg,.jpeg,.png"
                onChange={(e) => setSelectedFile(e.target.files?.[0] ?? null)}
                className="block w-full text-xs text-[var(--muted-foreground)]"
                required
              />
              <button type="submit" className="h-9 rounded-[6px] bg-[var(--primary)] px-4 text-xs font-medium text-[var(--primary-foreground)]">
                Upload document
              </button>

              <div className="pt-3 border-t border-[var(--border)] space-y-2">
                <p className="text-xs font-medium text-[var(--foreground)]">Uploaded ({dossier.documents.length})</p>
                {dossier.documents.map((doc) => (
                  <div key={doc.id} className="flex items-center justify-between text-xs bg-[var(--surface-subtle)] rounded-[6px] px-3 py-2">
                    <div>
                      <span className="font-medium text-[var(--foreground)]">{doc.document_type}</span>
                      {doc.reviewer_notes && <p className="text-[var(--muted-foreground)]">{doc.reviewer_notes}</p>}
                    </div>
                    <span className="font-medium text-[var(--foreground)]">{doc.verification_status}</span>
                  </div>
                ))}
              </div>
            </form>

            <div className="space-y-6">
              <div className="rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-5">
                <h3 className="text-sm font-semibold text-[var(--foreground)] mb-3">Location Categories</h3>
                <div className="flex flex-wrap gap-2">
                  {categories.map((cat) => {
                    const active = dossier.category_slugs.includes(cat.slug);
                    return (
                      <button
                        key={cat.slug}
                        type="button"
                        onClick={() => handleToggleCategory(cat.slug)}
                        className={`h-7 px-3 rounded-[6px] text-xs border transition-colors ${
                          active
                            ? "bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)]"
                            : "bg-[var(--card)] text-[var(--foreground)] border-[var(--border)]"
                        }`}
                      >
                        {cat.name}
                      </button>
                    );
                  })}
                </div>
              </div>

              <form onSubmit={handleAddNominee} className="rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-5 space-y-3">
                <h3 className="text-sm font-semibold text-[var(--foreground)]">Sales Training Staff ({dossier.training_nominees.length})</h3>
                <div className="grid grid-cols-2 gap-2">
                  <input
                    placeholder="Staff full name"
                    value={nomineeName}
                    onChange={(e) => setNomineeName(e.target.value)}
                    className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-xs"
                    required
                  />
                  <input
                    placeholder="Phone or email"
                    value={nomineeContact}
                    onChange={(e) => setNomineeContact(e.target.value)}
                    className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-xs"
                    required
                  />
                </div>
                <button type="submit" className="h-8 rounded-[6px] bg-[var(--primary)] px-3 text-xs font-medium text-[var(--primary-foreground)]">
                  Add staff member
                </button>
              </form>
            </div>
          </div>
        </div>
      )}

      {tab === "members" && dossier && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Create Plan */}
            <form onSubmit={handleCreatePlan} className="lg:col-span-5 rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-5 space-y-3">
              <h3 className="text-sm font-semibold text-[var(--foreground)]">1. Create Membership Plan</h3>
              <input
                placeholder="Plan name"
                value={planName}
                onChange={(e) => setPlanName(e.target.value)}
                className="h-9 w-full rounded-[6px] border border-[var(--border)] px-3 text-sm"
                required
              />
              <div className="grid grid-cols-2 gap-2">
                <input
                  type="number"
                  min={1}
                  placeholder="Fee excl. GST (₹)"
                  value={planFee}
                  onChange={(e) => setPlanFee(e.target.value)}
                  className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm tabular-nums"
                  required
                />
                <input
                  type="number"
                  min={1}
                  placeholder="Nights / year"
                  value={planNights}
                  onChange={(e) => setPlanNights(e.target.value)}
                  className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm tabular-nums"
                />
              </div>
              <button type="submit" className="h-9 rounded-[6px] bg-[var(--primary)] px-4 text-xs font-medium text-[var(--primary-foreground)]">
                Save plan
              </button>
              {plans.length > 0 && (
                <div className="pt-3 border-t border-[var(--border)] space-y-1.5">
                  {plans.map((p) => (
                    <div key={p.id} className="flex justify-between text-xs text-[var(--muted-foreground)]">
                      <span>{p.plan_name}</span>
                      <span className="tabular-nums font-medium text-[var(--foreground)]">{fmtInr(p.base_fee_excl_gst)} + GST</span>
                    </div>
                  ))}
                </div>
              )}
            </form>

            {/* Record Membership Sale */}
            <form onSubmit={handleRecordSale} className="lg:col-span-7 rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-5 space-y-3">
              <h3 className="text-sm font-semibold text-[var(--foreground)]">2. Record New Member Sale</h3>
              {dossier.hotel.status !== "approved" && (
                <p className="text-xs text-[var(--warning)]">Your hotel must be approved by Admin before recording member sales.</p>
              )}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                <input placeholder="Customer full name" value={saleForm.member_full_name} onChange={(e) => setSaleForm({ ...saleForm, member_full_name: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" required />
                <input type="email" placeholder="Customer email" value={saleForm.member_email} onChange={(e) => setSaleForm({ ...saleForm, member_email: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" required />
                <input placeholder="Customer phone" value={saleForm.member_phone} onChange={(e) => setSaleForm({ ...saleForm, member_phone: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" />
                <select value={saleForm.plan_id} onChange={(e) => setSaleForm({ ...saleForm, plan_id: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] bg-[var(--card)] px-3 text-sm" required>
                  <option value="">Select plan</option>
                  {plans.map((p) => <option key={p.id} value={p.id}>{p.plan_name}</option>)}
                </select>
                <input type="number" min={1} placeholder="Fee excl. GST (₹)" value={saleForm.gross_fee_excl_gst} onChange={(e) => setSaleForm({ ...saleForm, gross_fee_excl_gst: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm tabular-nums" required />
                <input type="number" min={0} placeholder="Discount (₹)" value={saleForm.discount_amount} onChange={(e) => setSaleForm({ ...saleForm, discount_amount: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm tabular-nums" />
                <input placeholder="Customer payment receipt / UTR" value={saleForm.customer_payment_reference} onChange={(e) => setSaleForm({ ...saleForm, customer_payment_reference: e.target.value })} className="sm:col-span-2 h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" required />
              </div>

              <div className="rounded-[6px] bg-[var(--surface-subtle)] border border-[var(--border)] p-3 text-xs flex flex-wrap gap-4 tabular-nums">
                <span>20% Platform Share: <strong>{fmtInr(sharePreview)}</strong></span>
                <span>GST ({saleForm.gst_rate_percent}%): <strong>{fmtInr(shareGstPreview)}</strong></span>
                <span>Total Payable to ChabiLelo: <strong>{fmtInr(sharePreview + shareGstPreview)}</strong></span>
              </div>

              <button
                type="submit"
                disabled={dossier.hotel.status !== "approved" || plans.length === 0}
                className="h-9 rounded-[6px] bg-[var(--primary)] px-4 text-xs font-medium text-[var(--primary-foreground)] disabled:opacity-40"
              >
                Save member sale
              </button>
            </form>
          </div>

          {/* Members & 20% Share Table */}
          <div className="rounded-[8px] border border-[var(--border)] bg-[var(--card)] overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-[var(--surface-subtle)] border-b border-[var(--border)] text-[var(--muted-foreground)]">
                <tr>
                  <th className="p-3 font-medium">Member</th>
                  <th className="p-3 font-medium">ID</th>
                  <th className="p-3 font-medium text-right">20% + GST Due</th>
                  <th className="p-3 font-medium">Account</th>
                  <th className="p-3 font-medium">Submit 20% Payment Reference</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[var(--border)]">
                {memberships.map((m) => (
                  <tr key={m.membership_id}>
                    <td className="p-3">
                      <p className="font-medium text-[var(--foreground)]">{m.member_name}</p>
                      <p className="text-[var(--muted-foreground)]">{m.member_email}</p>
                    </td>
                    <td className="p-3 font-mono">{m.membership_code}</td>
                    <td className="p-3 text-right tabular-nums font-medium">{fmtInr(m.share_total_due)}</td>
                    <td className="p-3">
                      <span className={m.exchange_active ? "text-[var(--success)] font-medium" : "text-[var(--warning)] font-medium"}>
                        {m.exchange_active ? "Active" : "Locked (Pending 20%)"}
                      </span>
                    </td>
                    <td className="p-3">
                      {m.share_verified ? (
                        <span className="text-[var(--success)]">Verified ({m.remittance_reference})</span>
                      ) : (
                        <div className="flex gap-2">
                          <input
                            placeholder="NEFT / UTR ref"
                            value={payRefs[m.share_id] ?? m.remittance_reference ?? ""}
                            onChange={(e) => setPayRefs({ ...payRefs, [m.share_id]: e.target.value })}
                            className="h-8 w-36 rounded-[6px] border border-[var(--border)] px-2 text-xs"
                          />
                          <button
                            type="button"
                            onClick={() => handleSubmitSharePayment(m.share_id, m.share_total_due)}
                            className="h-8 rounded-[6px] bg-[var(--primary)] px-3 text-xs text-[var(--primary-foreground)]"
                          >
                            Submit
                          </button>
                        </div>
                      )}
                    </td>
                  </tr>
                ))}
                {memberships.length === 0 && (
                  <tr>
                    <td colSpan={5} className="p-6 text-center text-[var(--muted-foreground)]">
                      No memberships recorded yet.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === "apply" && (
        <form onSubmit={handleApplySubmit} className="rounded-[8px] border border-[var(--border)] bg-[var(--card)] p-6 grid grid-cols-1 md:grid-cols-2 gap-3.5">
          <h2 className="md:col-span-2 text-base font-semibold text-[var(--foreground)]">
            Hotel Application (Minimum 40 rooms, maximum 5 hotels per group)
          </h2>
          <input placeholder="Group name" value={appForm.group_name} onChange={(e) => setAppForm({ ...appForm, group_name: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" required />
          <input placeholder="Owner name" value={appForm.primary_owner_name} onChange={(e) => setAppForm({ ...appForm, primary_owner_name: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" required />
          <input placeholder="Owner PAN" value={appForm.owner_pan} onChange={(e) => setAppForm({ ...appForm, owner_pan: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" />
          <input type="number" min={1} placeholder="Total hotels in group (max 5)" value={appForm.declared_total_hotels_in_group} onChange={(e) => setAppForm({ ...appForm, declared_total_hotels_in_group: Number(e.target.value) })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm tabular-nums" required />
          <input placeholder="Legal company name" value={appForm.legal_entity_name} onChange={(e) => setAppForm({ ...appForm, legal_entity_name: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" required />
          <input placeholder="Hotel display name" value={appForm.trading_name} onChange={(e) => setAppForm({ ...appForm, trading_name: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" required />
          <input placeholder="Entity PAN (10 chars)" value={appForm.pan_number} onChange={(e) => setAppForm({ ...appForm, pan_number: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" required />
          <input placeholder="GSTIN (optional)" value={appForm.gstin} onChange={(e) => setAppForm({ ...appForm, gstin: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" />
          <input placeholder="Signatory full name" value={appForm.authorized_signatory_name} onChange={(e) => setAppForm({ ...appForm, authorized_signatory_name: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" required />
          <input type="email" placeholder="Contact email" value={appForm.contact_email} onChange={(e) => setAppForm({ ...appForm, contact_email: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" required />
          <input placeholder="Contact phone" value={appForm.contact_phone} onChange={(e) => setAppForm({ ...appForm, contact_phone: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" required />
          <input placeholder="Property name" value={appForm.property_name} onChange={(e) => setAppForm({ ...appForm, property_name: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" required />
          <input placeholder="Address" value={appForm.address} onChange={(e) => setAppForm({ ...appForm, address: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" required />
          <input placeholder="City" value={appForm.city} onChange={(e) => setAppForm({ ...appForm, city: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" required />
          <input placeholder="State" value={appForm.state} onChange={(e) => setAppForm({ ...appForm, state: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" required />
          <input type="number" min={1} placeholder="Total guest rooms (min 40)" value={appForm.total_guest_rooms} onChange={(e) => setAppForm({ ...appForm, total_guest_rooms: Number(e.target.value) })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm tabular-nums" required />
          <input placeholder="Training staff name" value={appForm.training_nominee_name} onChange={(e) => setAppForm({ ...appForm, training_nominee_name: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" />
          <input placeholder="Training staff phone/email" value={appForm.training_nominee_contact} onChange={(e) => setAppForm({ ...appForm, training_nominee_contact: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" />
          <input type="email" placeholder="Hotel login email (optional)" value={appForm.hotel_admin_email} onChange={(e) => setAppForm({ ...appForm, hotel_admin_email: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" />
          <input type="password" placeholder="Hotel login password" value={appForm.hotel_admin_password} onChange={(e) => setAppForm({ ...appForm, hotel_admin_password: e.target.value })} className="h-9 rounded-[6px] border border-[var(--border)] px-3 text-sm" />
          <label className="md:col-span-2 flex items-center gap-2 text-xs text-[var(--foreground)]">
            <input type="checkbox" checked={appForm.affidavit_accepted} onChange={(e) => setAppForm({ ...appForm, affidavit_accepted: e.target.checked })} />
            I confirm that all ownership, tax, and licence details submitted are genuine.
          </label>
          <button type="submit" className="md:col-span-2 h-9 rounded-[6px] bg-[var(--primary)] text-sm font-medium text-[var(--primary-foreground)]">
            Submit application
          </button>
        </form>
      )}
    </PortalShell>
  );
}
