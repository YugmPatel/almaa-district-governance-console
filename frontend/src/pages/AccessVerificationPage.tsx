import { CheckCircle2, ServerCog, XCircle } from "lucide-react";
import { PageHeader } from "../components/PageHeader";
import { ErrorState, LoadingState } from "../components/States";
import { useApi } from "../hooks/useApi";
import { VerificationItem } from "../types";

export function AccessVerificationPage() {
  const { data, loading, error } = useApi<VerificationItem[]>("/api/verification/checklist");
  const passed = data?.filter((item) => item.status === "PASS").length ?? 0;
  return (
    <>
      <PageHeader
        eyebrow="Reviewer evidence"
        title="Access verification"
        description="These checks are calculated from seeded roles, class ownership, and the same backend permission helpers used by protected routes."
        actions={data && <span className="rounded-full bg-emerald-100 px-3 py-1.5 text-xs font-bold text-emerald-800">{passed}/{data.length} checks passing</span>}
      />
      {loading ? <LoadingState label="Running backend access checks..." /> : error ? <ErrorState message={error} /> : (
        <div className="space-y-3">
          {data?.map((item) => (
            <div key={item.id} className="panel flex items-start gap-4 p-5">
              {item.status === "PASS" ? <CheckCircle2 className="mt-0.5 h-6 w-6 shrink-0 text-emerald-600" /> : <XCircle className="mt-0.5 h-6 w-6 shrink-0 text-red-600" />}
              <div className="flex-1">
                <div className="flex flex-wrap items-center gap-2">
                  <h2 className="font-bold">{item.description}</h2>
                  <span className={`rounded-full px-2 py-0.5 text-xs font-bold ${item.status === "PASS" ? "bg-emerald-50 text-emerald-700" : "bg-red-50 text-red-700"}`}>{item.status}</span>
                </div>
                <p className="mt-2 flex items-start gap-2 text-sm leading-6 text-slate-500"><ServerCog className="mt-1 h-4 w-4 shrink-0" />{item.evidence}</p>
              </div>
            </div>
          ))}
        </div>
      )}
    </>
  );
}

