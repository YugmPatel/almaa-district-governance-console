import { Building2, CalendarCheck, GraduationCap, UsersRound } from "lucide-react";
import { AuditTable } from "../components/AuditTable";
import { PageHeader } from "../components/PageHeader";
import { ErrorState, LoadingState } from "../components/States";
import { useAuth } from "../context/AuthContext";
import { useApi } from "../hooks/useApi";
import { DashboardSummary } from "../types";

const cards = [
  { key: "total_schools", label: "Schools in scope", icon: Building2, tone: "bg-blue-50 text-blue-700" },
  { key: "active_terms", label: "Active terms", icon: CalendarCheck, tone: "bg-amber-50 text-amber-700" },
  { key: "total_classes", label: "Classes in scope", icon: GraduationCap, tone: "bg-violet-50 text-violet-700" },
  { key: "total_users", label: "Visible staff", icon: UsersRound, tone: "bg-forest-50 text-forest-700" },
] as const;

export function DashboardPage() {
  const { user, role } = useAuth();
  const { data, loading, error } = useApi<DashboardSummary>("/api/dashboard/summary");

  if (loading) return <LoadingState />;
  if (error || !data) return <ErrorState message={error ?? "Summary unavailable"} />;
  return (
    <>
      <PageHeader
        eyebrow="District overview"
        title={`Welcome back, ${user?.name.split(" ")[0]}.`}
        description={`This dashboard reflects your ${role?.replace("_", " ")} scope. Counts and recent activity are filtered by the backend before they reach the console.`}
      />
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {cards.map((card) => (
          <div key={card.key} className="panel p-5">
            <div className={`mb-5 grid h-10 w-10 place-items-center rounded-xl ${card.tone}`}>
              <card.icon className="h-5 w-5" />
            </div>
            <p className="text-3xl font-bold">{data[card.key]}</p>
            <p className="mt-1 text-sm text-slate-500">
              {card.key === "active_terms" && role !== "district_admin" && role !== "curriculum_lead"
                ? "Active terms in class scope"
                : card.label}
            </p>
          </div>
        ))}
      </div>
      <div className="mt-7">
        <div className="mb-4 flex items-end justify-between">
          <div>
            <h2 className="text-lg font-bold">Recent governance activity</h2>
            <p className="mt-1 text-sm text-slate-500">Latest auditable actions within your visible scope.</p>
          </div>
        </div>
        {data.recent_audit_events.length > 0 ? (
          <AuditTable events={data.recent_audit_events} compact />
        ) : (
          <div className="panel p-8 text-center text-sm text-slate-500">No recent audit events in your scope.</div>
        )}
      </div>
    </>
  );
}
