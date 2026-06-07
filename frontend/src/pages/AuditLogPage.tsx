import { useMemo, useState } from "react";
import { Search } from "lucide-react";
import { AuditTable } from "../components/AuditTable";
import { PageHeader } from "../components/PageHeader";
import { EmptyState, ErrorState, LoadingState } from "../components/States";
import { useApi } from "../hooks/useApi";
import { AuditEvent } from "../types";

export function AuditLogPage() {
  const { data, loading, error } = useApi<AuditEvent[]>("/api/audit-events");
  const [search, setSearch] = useState("");
  const [action, setAction] = useState("");
  const [resourceType, setResourceType] = useState("");
  const filtered = useMemo(() => (data ?? []).filter((event) => {
    const text = `${event.resource_name} ${event.actor_name} ${event.action}`.toLowerCase();
    return text.includes(search.toLowerCase()) && (!action || event.action === action) && (!resourceType || event.resource_type === resourceType);
  }), [data, search, action, resourceType]);
  const actions = [...new Set((data ?? []).map((item) => item.action))];
  const resourceTypes = [...new Set((data ?? []).map((item) => item.resource_type))];

  return (
    <>
      <PageHeader eyebrow="Accountability" title="Audit log" description="A searchable record of important district governance actions, including actor, affected resource, before/after state, and reason." />
      <div className="panel mb-5 grid gap-3 p-4 md:grid-cols-[1fr_220px_220px]">
        <div className="relative"><Search className="absolute left-3 top-3 h-4 w-4 text-slate-400" /><input value={search} onChange={(event) => setSearch(event.target.value)} className="input pl-9" placeholder="Search actor, action, or resource..." /></div>
        <select className="input" value={action} onChange={(event) => setAction(event.target.value)}><option value="">All actions</option>{actions.map((item) => <option key={item} value={item}>{item}</option>)}</select>
        <select className="input" value={resourceType} onChange={(event) => setResourceType(event.target.value)}><option value="">All resource types</option>{resourceTypes.map((item) => <option key={item} value={item}>{item}</option>)}</select>
      </div>
      {loading ? <LoadingState /> : error ? <ErrorState message={error} /> : filtered.length ? <AuditTable events={filtered} /> : <EmptyState message="No audit events match your current scope and filters." />}
    </>
  );
}

