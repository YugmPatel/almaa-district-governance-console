import { FormEvent, useState } from "react";
import { Plus, ShieldCheck, Trash2 } from "lucide-react";
import { api } from "../api/client";
import { Modal } from "../components/Modal";
import { PageHeader } from "../components/PageHeader";
import { RoleBadge } from "../components/RoleBadge";
import { EmptyState, ErrorState, LoadingState } from "../components/States";
import { useAuth } from "../context/AuthContext";
import { useApi } from "../hooks/useApi";
import { School, StaffRole, User } from "../types";

export function StaffRolesPage() {
  const { user, isDistrictAdmin } = useAuth();
  const roles = useApi<StaffRole[]>("/api/roles");
  const users = useApi<User[]>("/api/users");
  const schools = useApi<School[]>("/api/schools");
  const [open, setOpen] = useState(false);
  const [message, setMessage] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const raw = Object.fromEntries(new FormData(event.currentTarget)) as Record<string, string>;
    const schoolScoped = raw.role_type === "school_admin";
    const payload = {
      user_id: raw.user_id,
      role_type: raw.role_type,
      district_id: "district_redwood",
      school_id: schoolScoped ? raw.school_id : null,
    };
    try {
      await api("/api/roles", { method: "POST", body: JSON.stringify(payload) }, user!.id);
      setOpen(false);
      await roles.reload();
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Unable to grant role");
    }
  }

  async function revoke(role: StaffRole) {
    if (!confirm(`Revoke ${role.role_type} from ${role.user.name}?`)) return;
    try {
      await api(`/api/roles/${role.id}`, { method: "DELETE" }, user!.id);
      await roles.reload();
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Unable to revoke role");
    }
  }

  return (
    <>
      <PageHeader
        eyebrow="Access control"
        title="Staff roles"
        description="Role grants bind a person to district or school scope. Permission checks are repeated by the API on every protected route."
        actions={<button className="btn-primary" disabled={!isDistrictAdmin} onClick={() => setOpen(true)}><Plus className="h-4 w-4" /> Grant role</button>}
      />
      {!isDistrictAdmin && <div className="mb-5 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800">You can inspect grants in your scope, but only District Admins can change access in this prototype.</div>}
      {message && <div className="mb-5 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">{message}</div>}
      {roles.loading ? <LoadingState /> : roles.error ? <ErrorState message={roles.error} /> : !roles.data?.length ? <EmptyState message="No staff roles found for your current scope." /> : (
        <div className="table-wrap overflow-x-auto">
          <table className="data-table min-w-[780px]">
            <thead><tr><th>Staff member</th><th>Role</th><th>Scope</th><th>Granted</th><th></th></tr></thead>
            <tbody>
              {roles.data.map((role) => {
                const isTeacher = role.role_type === "teacher";
                return (
                  <tr key={role.id}>
                    <td><p className="font-semibold">{role.user.name}</p><p className="text-xs text-slate-400">{role.user.email}</p></td>
                    <td><RoleBadge role={role.role_type} /></td>
                    <td>
                      <p className="font-medium text-slate-700">{isTeacher ? "Class ownership scope" : role.school?.name ?? "Redwood Unified District"}</p>
                      <p className="text-xs text-slate-400">{isTeacher ? "Based on assigned classes" : role.school_id ? "School scope" : "District scope"}</p>
                    </td>
                    <td className="text-xs text-slate-500">{new Date(role.created_at).toLocaleDateString()}</td>
                    <td className="text-right"><button disabled={!isDistrictAdmin || role.user_id === user?.id} onClick={() => revoke(role)} className="rounded-lg p-2 text-slate-400 hover:bg-red-50 hover:text-red-600 disabled:opacity-25"><Trash2 className="h-4 w-4" /></button></td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
      <Modal open={open} onClose={() => setOpen(false)} title="Grant staff role" description="Create a scoped authorization grant and audit event.">
        <form className="space-y-4" onSubmit={submit}>
          <div><label className="label">User</label><select className="input" name="user_id" required>{users.data?.map((item) => <option key={item.id} value={item.id}>{item.name} · {item.title}</option>)}</select></div>
          <div><label className="label">Role type</label><select className="input" name="role_type" required><option value="school_admin">School Admin</option><option value="curriculum_lead">Curriculum Lead</option><option value="teacher">Teacher</option><option value="viewer">Viewer</option><option value="district_admin">District Admin</option></select></div>
          <div><label className="label">School scope (required for School Admin)</label><select className="input" name="school_id"><option value="">District-wide / not applicable</option>{schools.data?.map((school) => <option key={school.id} value={school.id}>{school.name}</option>)}</select></div>
          <div className="rounded-xl bg-slate-50 p-3 text-xs leading-5 text-slate-500"><ShieldCheck className="mr-2 inline h-4 w-4 text-forest-600" />The API validates role and scope combinations before saving.</div>
          {message && <p className="text-sm text-red-600">{message}</p>}
          <div className="flex justify-end gap-2 pt-2"><button type="button" className="btn-secondary" onClick={() => setOpen(false)}>Cancel</button><button className="btn-primary">Grant role</button></div>
        </form>
      </Modal>
    </>
  );
}
