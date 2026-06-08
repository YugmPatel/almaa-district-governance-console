import { FormEvent, useMemo, useState } from "react";
import { ArrowRightLeft, Link2, Plus, School as SchoolIcon } from "lucide-react";
import { api } from "../api/client";
import { Modal } from "../components/Modal";
import { PageHeader } from "../components/PageHeader";
import { EmptyState, ErrorState, LoadingState } from "../components/States";
import { useAuth } from "../context/AuthContext";
import { useApi } from "../hooks/useApi";
import { Classroom, School, Term, User } from "../types";

export function ClassesPage() {
  const { identity, isDistrictAdmin } = useAuth();
  const classes = useApi<Classroom[]>("/api/classes");
  const schools = useApi<School[]>("/api/schools");
  const terms = useApi<Term[]>("/api/terms");
  const teachers = useApi<User[]>("/api/users/teachers");
  const [creating, setCreating] = useState(false);
  const [assigning, setAssigning] = useState<Classroom | null>(null);
  const [transferring, setTransferring] = useState<Classroom | null>(null);
  const [message, setMessage] = useState("");
  const unassigned = useMemo(() => classes.data?.filter((item) => !item.school_id || !item.term_id).length ?? 0, [classes.data]);

  async function createClass(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const raw = Object.fromEntries(new FormData(event.currentTarget)) as Record<string, string>;
    const payload = {
      name: raw.name,
      subject: raw.subject,
      grade_level: raw.grade_level,
      teacher_id: raw.teacher_id || null,
      school_id: raw.school_id || null,
      term_id: raw.term_id || null,
    };
    try {
      await api("/api/classes", { method: "POST", body: JSON.stringify(payload) }, identity!);
      setCreating(false);
      await classes.reload();
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Unable to create class");
    }
  }

  async function assign(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    try {
      await api(`/api/classes/${assigning!.id}/assign`, { method: "PATCH", body: JSON.stringify(values) }, identity!);
      setAssigning(null);
      await classes.reload();
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Unable to assign class");
    }
  }

  async function transfer(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const raw = Object.fromEntries(new FormData(event.currentTarget)) as Record<string, string>;
    const payload = {
      new_teacher_id: raw.new_teacher_id,
      new_school_id: raw.new_school_id || null,
      new_term_id: raw.new_term_id || null,
      reason: raw.reason,
    };
    try {
      await api(`/api/classes/${transferring!.id}/transfer`, { method: "PATCH", body: JSON.stringify(payload) }, identity!);
      setTransferring(null);
      await classes.reload();
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Unable to transfer class");
    }
  }

  return (
    <>
      <PageHeader
        eyebrow="Class governance"
        title="Classes"
        description="Existing Almaa classroom records are connected to district schools, terms, and accountable ownership without recreating classroom features."
        actions={
          <div className="flex flex-wrap items-center gap-2">
            {unassigned > 0 && <span className="rounded-full bg-amber-100 px-3 py-1.5 text-xs font-semibold text-amber-800">{unassigned} need assignment</span>}
            {isDistrictAdmin && <button className="btn-primary" onClick={() => { setMessage(""); setCreating(true); }}><Plus className="h-4 w-4" /> Add class</button>}
          </div>
        }
      />
      {!isDistrictAdmin && <div className="mb-5 rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-600">Class actions are read-only for your role. The table itself is filtered to your API scope.</div>}
      {message && <div className="mb-5 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">{message}</div>}
      {classes.loading ? <LoadingState /> : classes.error ? <ErrorState message={classes.error} /> : !classes.data?.length ? <EmptyState message="No classes found for your current scope." /> : (
        <div className="table-wrap overflow-x-auto">
          <table className="data-table min-w-[960px]">
            <thead><tr><th>Class</th><th>Teacher</th><th>School</th><th>Term</th><th>Status</th><th>Actions</th></tr></thead>
            <tbody>
              {classes.data.map((item) => (
                <tr key={item.id}>
                  <td><p className="font-semibold">{item.name}</p><p className="mt-0.5 text-xs text-slate-400">{item.subject} - Grade {item.grade_level}</p></td>
                  <td>{item.teacher ? <><p className="font-medium text-slate-700">{item.teacher.name}</p><p className="text-xs text-slate-400">{item.teacher.title}</p></> : <span className="font-semibold text-amber-700">Unassigned</span>}</td>
                  <td>{item.school ? <span className="inline-flex items-center gap-2 text-slate-700"><SchoolIcon className="h-4 w-4 text-slate-400" />{item.school.name}</span> : <span className="font-semibold text-amber-700">Unassigned</span>}</td>
                  <td>{item.term?.name ?? <span className="font-semibold text-amber-700">Unassigned</span>}</td>
                  <td><span className="rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-semibold capitalize text-emerald-700">{item.status}</span></td>
                  <td>
                    <div className="flex gap-2">
                      <button disabled={!isDistrictAdmin} onClick={() => { setMessage(""); setAssigning(item); }} className="btn-secondary px-3 py-2"><Link2 className="h-3.5 w-3.5" /> Assign</button>
                      <button disabled={!isDistrictAdmin} onClick={() => { setMessage(""); setTransferring(item); }} className="btn-secondary px-3 py-2"><ArrowRightLeft className="h-3.5 w-3.5" /> Transfer</button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <Modal open={creating} onClose={() => setCreating(false)} title="Add class" description="Create a governance-visible class record with optional owner, school, and term placement.">
        <form className="space-y-4" onSubmit={createClass}>
          <div><label className="label">Class name</label><input className="input" name="name" required placeholder="Algebra Seminar 8A" /></div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div><label className="label">Subject</label><input className="input" name="subject" required placeholder="Mathematics" /></div>
            <div><label className="label">Grade level</label><input className="input" name="grade_level" required placeholder="8" /></div>
          </div>
          <div><label className="label">Teacher optional</label><select className="input" name="teacher_id" defaultValue=""><option value="">Unassigned</option>{teachers.data?.map((teacher) => <option key={teacher.id} value={teacher.id}>{teacher.name}</option>)}</select></div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div><label className="label">School optional</label><select className="input" name="school_id" defaultValue=""><option value="">Unassigned</option>{schools.data?.map((school) => <option key={school.id} value={school.id}>{school.name}</option>)}</select></div>
            <div><label className="label">Academic term optional</label><select className="input" name="term_id" defaultValue=""><option value="">Unassigned</option>{terms.data?.map((term) => <option key={term.id} value={term.id}>{term.name}</option>)}</select></div>
          </div>
          {message && <p className="text-sm text-red-600">{message}</p>}
          <div className="flex justify-end gap-2"><button type="button" className="btn-secondary" onClick={() => setCreating(false)}>Cancel</button><button className="btn-primary">Create class</button></div>
        </form>
      </Modal>
      <Modal open={!!assigning} onClose={() => setAssigning(null)} title={`Assign ${assigning?.name ?? "class"}`} description="Bind this classroom to a district school and academic term.">
        <form className="space-y-4" onSubmit={assign}>
          <div><label className="label">School</label><select className="input" name="school_id" required defaultValue={assigning?.school_id ?? ""}><option value="" disabled>Select a school</option>{schools.data?.map((school) => <option key={school.id} value={school.id}>{school.name}</option>)}</select></div>
          <div><label className="label">Academic term</label><select className="input" name="term_id" required defaultValue={assigning?.term_id ?? ""}><option value="" disabled>Select a term</option>{terms.data?.map((term) => <option key={term.id} value={term.id}>{term.name}</option>)}</select></div>
          {message && <p className="text-sm text-red-600">{message}</p>}
          <div className="flex justify-end gap-2"><button type="button" className="btn-secondary" onClick={() => setAssigning(null)}>Cancel</button><button className="btn-primary">Save assignment</button></div>
        </form>
      </Modal>
      <Modal open={!!transferring} onClose={() => setTransferring(null)} title={`Transfer ${transferring?.name ?? "class"}`} description="Change accountable teacher ownership, with optional placement updates.">
        <form className="space-y-4" onSubmit={transfer}>
          <div><label className="label">New teacher</label><select className="input" name="new_teacher_id" required defaultValue=""><option value="" disabled>Select a teacher</option>{teachers.data?.map((teacher) => <option key={teacher.id} value={teacher.id}>{teacher.name}</option>)}</select></div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div><label className="label">Optional new school</label><select className="input" name="new_school_id" defaultValue=""><option value="">Keep current</option>{schools.data?.map((school) => <option key={school.id} value={school.id}>{school.name}</option>)}</select></div>
            <div><label className="label">Optional new term</label><select className="input" name="new_term_id" defaultValue=""><option value="">Keep current</option>{terms.data?.map((term) => <option key={term.id} value={term.id}>{term.name}</option>)}</select></div>
          </div>
          <div><label className="label">Transfer reason</label><textarea className="input min-h-24 resize-none" name="reason" required placeholder="Explain why ownership is changing..." /></div>
          {message && <p className="text-sm text-red-600">{message}</p>}
          <div className="flex justify-end gap-2"><button type="button" className="btn-secondary" onClick={() => setTransferring(null)}>Cancel</button><button className="btn-primary">Transfer class</button></div>
        </form>
      </Modal>
    </>
  );
}
