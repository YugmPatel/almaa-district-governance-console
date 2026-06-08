import { FormEvent, useState } from "react";
import { Plus, ShieldCheck, Trash2, UserPlus } from "lucide-react";
import { api } from "../api/client";
import { Modal } from "../components/Modal";
import { PageHeader } from "../components/PageHeader";
import { RoleBadge } from "../components/RoleBadge";
import { EmptyState, ErrorState, LoadingState } from "../components/States";
import { useAuth } from "../context/AuthContext";
import { useApi } from "../hooks/useApi";
import { School, StaffRole, User } from "../types";

export function StaffRolesPage() {
  const { user, identity, isDistrictAdmin, reloadIdentities } = useAuth();
  const roles = useApi<StaffRole[]>("/api/roles");
  const users = useApi<User[]>("/api/users");
  const schools = useApi<School[]>("/api/schools");
  const [grantOpen, setGrantOpen] = useState(false);
  const [staffOpen, setStaffOpen] = useState(false);
  const [roleType, setRoleType] = useState("school_admin");
  const [staffRoleType, setStaffRoleType] = useState("none");
  const [message, setMessage] = useState("");
  const schoolScoped = roleType === "school_admin" || roleType === "viewer";
  const staffSchoolScoped = staffRoleType === "school_admin" || staffRoleType === "viewer";

  async function createStaff(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const raw = Object.fromEntries(new FormData(event.currentTarget)) as Record<string, string>;
    const payload = {
      first_name: raw.first_name,
      last_name: raw.last_name,
      email: raw.email,
      role_type: staffRoleType === "none" ? null : staffRoleType,
      school_id: staffSchoolScoped ? raw.school_id : null,
    };
    try {
      await api("/api/users", { method: "POST", body: JSON.stringify(payload) }, identity!);
      setStaffOpen(false);
      await Promise.all([roles.reload(), users.reload(), reloadIdentities()]);
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Unable to create staff member");
    }
  }

  async function grantRole(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const raw = Object.fromEntries(new FormData(event.currentTarget)) as Record<string, string>;
    const payload = {
      user_id: raw.user_id,
      role_type: raw.role_type,
      school_id: schoolScoped ? raw.school_id : null,
    };
    try {
      await api("/api/roles", { method: "POST", body: JSON.stringify(payload) }, identity!);
      setGrantOpen(false);
      await Promise.all([roles.reload(), users.reload(), reloadIdentities()]);
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Unable to grant role");
    }
  }

  async function revoke(role: StaffRole) {
    if (!confirm(`Revoke ${role.role_type} from ${role.user.name}?`)) return;
    try {
      await api(`/api/roles/${role.id}`, { method: "DELETE" }, identity!);
      await Promise.all([roles.reload(), users.reload(), reloadIdentities()]);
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
        actions={isDistrictAdmin && (
          <div className="flex flex-wrap gap-2">
            <button className="btn-secondary" onClick={() => { setMessage(""); setStaffRoleType("none"); setStaffOpen(true); }}>
              <UserPlus className="h-4 w-4" /> Add staff
            </button>
            <button className="btn-primary" onClick={() => { setMessage(""); setGrantOpen(true); }}>
              <Plus className="h-4 w-4" /> Grant role
            </button>
          </div>
        )}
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
      <Modal open={staffOpen} onClose={() => setStaffOpen(false)} title="Add staff member" description="Create a staff record that can receive governance role grants.">
        <form className="space-y-4" onSubmit={createStaff}>
          <div className="grid gap-4 sm:grid-cols-2">
            <div><label className="label">First name</label><input className="input" name="first_name" required /></div>
            <div><label className="label">Last name</label><input className="input" name="last_name" required /></div>
          </div>
          <div><label className="label">Email</label><input className="input" name="email" type="email" required /></div>
          <div><label className="label">Initial role</label><select className="input" name="role_type" value={staffRoleType} onChange={(event) => setStaffRoleType(event.target.value)}><option value="none">No role yet</option><option value="district_admin">District Admin</option><option value="school_admin">School Admin</option><option value="teacher">Teacher</option><option value="viewer">Viewer</option><option value="curriculum_lead">Curriculum Lead</option></select></div>
          {staffSchoolScoped && <div><label className="label">School scope</label><select className="input" name="school_id" required defaultValue=""><option value="" disabled>Select a school</option>{schools.data?.map((school) => <option key={school.id} value={school.id}>{school.name}</option>)}</select></div>}
          {staffRoleType === "teacher" && <p className="rounded-xl bg-slate-50 p-3 text-xs leading-5 text-slate-500">Teacher visibility is based on class ownership. Assign a class to this teacher from the Classes page.</p>}
          {message && <p className="text-sm text-red-600">{message}</p>}
          <div className="flex justify-end gap-2 pt-2"><button type="button" className="btn-secondary" onClick={() => setStaffOpen(false)}>Cancel</button><button className="btn-primary">Create staff member</button></div>
        </form>
      </Modal>
      <Modal open={grantOpen} onClose={() => setGrantOpen(false)} title="Grant staff role" description="Create a scoped authorization grant and audit event.">
        <form className="space-y-4" onSubmit={grantRole}>
          <div><label className="label">User</label><select className="input" name="user_id" required>{users.data?.map((item) => <option key={item.id} value={item.id}>{item.name} - {item.title}</option>)}</select></div>
          <div><label className="label">Role type</label><select className="input" name="role_type" required value={roleType} onChange={(event) => setRoleType(event.target.value)}><option value="district_admin">District Admin</option><option value="school_admin">School Admin</option><option value="teacher">Teacher</option><option value="viewer">Viewer</option><option value="curriculum_lead">Curriculum Lead</option></select></div>
          {schoolScoped && <div><label className="label">School scope</label><select className="input" name="school_id" required defaultValue=""><option value="" disabled>Select a school</option>{schools.data?.map((school) => <option key={school.id} value={school.id}>{school.name}</option>)}</select></div>}
          {roleType === "teacher" && <p className="rounded-xl bg-slate-50 p-3 text-xs leading-5 text-slate-500">Teacher visibility is based on class ownership. Assign a class to this teacher from the Classes page.</p>}
          <div className="rounded-xl bg-slate-50 p-3 text-xs leading-5 text-slate-500"><ShieldCheck className="mr-2 inline h-4 w-4 text-forest-600" />The API validates role and scope combinations before saving.</div>
          {message && <p className="text-sm text-red-600">{message}</p>}
          <div className="flex justify-end gap-2 pt-2"><button type="button" className="btn-secondary" onClick={() => setGrantOpen(false)}>Cancel</button><button className="btn-primary">Grant role</button></div>
        </form>
      </Modal>
    </>
  );
}
