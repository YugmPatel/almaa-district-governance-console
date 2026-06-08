import { FormEvent, useState } from "react";
import { CalendarDays, Plus } from "lucide-react";
import { api } from "../api/client";
import { Modal } from "../components/Modal";
import { PageHeader } from "../components/PageHeader";
import { EmptyState, ErrorState, LoadingState } from "../components/States";
import { useAuth } from "../context/AuthContext";
import { useApi } from "../hooks/useApi";
import { Term } from "../types";

export function TermsPage() {
  const { identity, isDistrictAdmin } = useAuth();
  const { data, loading, error, reload } = useApi<Term[]>("/api/terms");
  const [open, setOpen] = useState(false);
  const [message, setMessage] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    try {
      await api("/api/terms", { method: "POST", body: JSON.stringify(values) }, identity!);
      setOpen(false);
      await reload();
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Unable to create term");
    }
  }

  return (
    <>
      <PageHeader
        eyebrow="Academic calendar"
        title="Academic terms"
        description="Terms give district classes a shared reporting and lifecycle boundary without rebuilding classroom workflows."
        actions={<button className="btn-primary" disabled={!isDistrictAdmin} onClick={() => setOpen(true)}><Plus className="h-4 w-4" /> New term</button>}
      />
      {loading ? <LoadingState /> : error ? <ErrorState message={error} /> : !data?.length ? <EmptyState message="No academic terms found for your current scope." /> : (
        <div className="table-wrap overflow-x-auto">
          <table className="data-table min-w-[680px]">
            <thead><tr><th>Term</th><th>Dates</th><th>Status</th><th>Governance ID</th></tr></thead>
            <tbody>
              {data.map((term) => (
                <tr key={term.id}>
                  <td><div className="flex items-center gap-3"><span className="rounded-lg bg-amber-50 p-2 text-amber-700"><CalendarDays className="h-4 w-4" /></span><span className="font-semibold">{term.name}</span></div></td>
                  <td className="text-slate-600">{new Date(`${term.start_date}T00:00`).toLocaleDateString()} – {new Date(`${term.end_date}T00:00`).toLocaleDateString()}</td>
                  <td><span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-semibold capitalize text-slate-600">{term.status}</span></td>
                  <td className="font-mono text-xs text-slate-400">{term.id}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <Modal open={open} onClose={() => setOpen(false)} title="Create academic term" description="Define a district-wide instructional period.">
        <form className="space-y-4" onSubmit={submit}>
          <div><label className="label">Name</label><input className="input" name="name" required placeholder="Fall 2027" /></div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div><label className="label">Start date</label><input className="input" name="start_date" type="date" required /></div>
            <div><label className="label">End date</label><input className="input" name="end_date" type="date" required /></div>
          </div>
          <div><label className="label">Status</label><select className="input" name="status"><option value="planned">Planned</option><option value="active">Active</option><option value="archived">Archived</option></select></div>
          {message && <p className="text-sm text-red-600">{message}</p>}
          <div className="flex justify-end gap-2 pt-2"><button type="button" className="btn-secondary" onClick={() => setOpen(false)}>Cancel</button><button className="btn-primary">Create term</button></div>
        </form>
      </Modal>
    </>
  );
}
