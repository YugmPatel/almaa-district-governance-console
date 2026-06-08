import { FormEvent, useState } from "react";
import { Building2, MapPin, Plus } from "lucide-react";
import { api } from "../api/client";
import { Modal } from "../components/Modal";
import { PageHeader } from "../components/PageHeader";
import { EmptyState, ErrorState, LoadingState } from "../components/States";
import { useAuth } from "../context/AuthContext";
import { useApi } from "../hooks/useApi";
import { School } from "../types";

export function SchoolsPage() {
  const { identity, isDistrictAdmin } = useAuth();
  const { data, loading, error, reload } = useApi<School[]>("/api/schools");
  const [open, setOpen] = useState(false);
  const [saving, setSaving] = useState(false);
  const [formError, setFormError] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    setSaving(true);
    setFormError("");
    try {
      await api("/api/schools", { method: "POST", body: JSON.stringify(values) }, identity!);
      setOpen(false);
      await reload();
    } catch (err) {
      setFormError(err instanceof Error ? err.message : "Unable to create school");
    } finally {
      setSaving(false);
    }
  }

  return (
    <>
      <PageHeader
        eyebrow="Organization"
        title="Schools"
        description="District-owned school records establish the scope boundary for administrators, staff, classes, and audit events."
        actions={
          <button className="btn-primary" disabled={!isDistrictAdmin} onClick={() => setOpen(true)} title={!isDistrictAdmin ? "District Admin permission required" : undefined}>
            <Plus className="h-4 w-4" /> Add school
          </button>
        }
      />
      {!isDistrictAdmin && (
        <div className="mb-5 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800">
          Read-only scope: school creation is restricted to District Admins.
        </div>
      )}
      {loading ? <LoadingState /> : error ? <ErrorState message={error} /> : !data?.length ? (
        <EmptyState message="No schools found for your current scope." />
      ) : (
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {data.map((school) => (
            <article key={school.id} className="panel p-5">
              <div className="flex items-start justify-between">
                <div className="grid h-11 w-11 place-items-center rounded-xl bg-forest-50 text-forest-700">
                  <Building2 className="h-5 w-5" />
                </div>
                <span className="rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-semibold capitalize text-emerald-700">{school.status}</span>
              </div>
              <h2 className="mt-5 text-lg font-bold">{school.name}</h2>
              <p className="mt-1 text-xs font-semibold uppercase tracking-wide text-slate-400">{school.school_code}</p>
              <div className="mt-5 flex items-start gap-2 border-t pt-4 text-sm text-slate-500">
                <MapPin className="mt-0.5 h-4 w-4 shrink-0" />
                {school.address ?? "Address not provided"}
              </div>
            </article>
          ))}
        </div>
      )}
      <Modal open={open} onClose={() => setOpen(false)} title="Create a school" description="Add a district-controlled school boundary.">
        <form className="space-y-4" onSubmit={submit}>
          <div><label className="label">School name</label><input className="input" name="name" required placeholder="Redwood Academy" /></div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div><label className="label">School code</label><input className="input" name="school_code" required placeholder="RWA" /></div>
            <div><label className="label">Status</label><select className="input" name="status"><option value="active">Active</option><option value="inactive">Inactive</option></select></div>
          </div>
          <div><label className="label">Address</label><input className="input" name="address" placeholder="100 District Way" /></div>
          {formError && <p className="text-sm text-red-600">{formError}</p>}
          <div className="flex justify-end gap-2 pt-2"><button type="button" className="btn-secondary" onClick={() => setOpen(false)}>Cancel</button><button className="btn-primary" disabled={saving}>{saving ? "Creating..." : "Create school"}</button></div>
        </form>
      </Modal>
    </>
  );
}
