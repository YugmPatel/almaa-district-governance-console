import { ArrowRight, Building2, CheckCircle2, ShieldCheck } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { RoleBadge } from "../components/RoleBadge";

export function LoginPage() {
  const { identities, identity, loading, identityError, selectIdentity } = useAuth();
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-forest-900 p-5 md:p-10">
      <div className="mx-auto grid min-h-[calc(100vh-5rem)] max-w-6xl overflow-hidden rounded-3xl bg-white shadow-2xl lg:grid-cols-[1.05fr_.95fr]">
        <section className="relative hidden overflow-hidden bg-[#edf4ed] p-12 lg:flex lg:flex-col lg:justify-between">
          <div className="absolute -right-28 -top-24 h-80 w-80 rounded-full border-[56px] border-forest-100/70" />
          <div className="relative flex items-center gap-3">
            <div className="grid h-11 w-11 place-items-center rounded-xl bg-forest-900 text-xl font-bold text-white">A</div>
            <div>
              <p className="font-bold">Almaa EDU</p>
              <p className="text-xs text-slate-500">District Governance Console</p>
            </div>
          </div>
          <div className="relative max-w-md">
            <p className="mb-4 text-xs font-bold uppercase tracking-[.2em] text-forest-600">Instruction Set A</p>
            <h1 className="text-4xl font-bold leading-tight text-ink">Administrative control above the classroom layer.</h1>
            <p className="mt-5 leading-7 text-slate-600">
              Govern schools, terms, access, ownership, and accountability from one district-scoped console.
            </p>
          </div>
          <div className="relative grid grid-cols-3 gap-3">
            {[["Scoped access", ShieldCheck], ["District structure", Building2], ["Verified controls", CheckCircle2]].map(([label, Icon]) => {
              const IconComponent = Icon as typeof ShieldCheck;
              return (
                <div key={label as string} className="rounded-xl border border-forest-100 bg-white/70 p-3">
                  <IconComponent className="mb-2 h-4 w-4 text-forest-600" />
                  <p className="text-xs font-semibold">{label as string}</p>
                </div>
              );
            })}
          </div>
        </section>
        <section className="flex items-center p-7 md:p-12">
          <div className="w-full">
            <p className="text-xs font-bold uppercase tracking-[.18em] text-forest-600">Prototype access</p>
            <h2 className="mt-3 text-3xl font-bold">Choose a governance role</h2>
            <p className="mt-3 text-sm leading-6 text-slate-500">
              Select a seeded identity context to inspect the console through its real API-enforced scope.
            </p>
            <div className="mt-7 space-y-2">
              {loading && <p className="text-sm text-slate-500">Loading mock users...</p>}
              {!loading && identityError && (
                <p className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
                  Unable to load seeded role contexts. Confirm the backend is running on port 8001.
                </p>
              )}
              {identities.map((item) => {
                const selected = item.key === identity?.key;
                return (
                  <button
                    key={item.key}
                    onClick={() => selectIdentity(item.key)}
                    className={`flex w-full items-center justify-between rounded-xl border p-4 text-left transition ${
                      selected ? "border-forest-500 bg-forest-50 ring-2 ring-forest-100" : "border-slate-200 hover:border-slate-300"
                    }`}
                  >
                    <div>
                      <p className="font-semibold text-slate-800">{item.user.name}</p>
                      <p className="mt-1 text-xs text-slate-500">{item.user.title}</p>
                    </div>
                    <RoleBadge role={item.role} />
                  </button>
                );
              })}
            </div>
            <button
              disabled={!identity}
              onClick={() => navigate("/")}
              className="btn-primary mt-6 w-full py-3"
            >
              Enter governance console <ArrowRight className="h-4 w-4" />
            </button>
            <p className="mt-4 text-center text-xs text-slate-400">No password required. Prototype identity and role context are validated by the API.</p>
          </div>
        </section>
      </div>
    </div>
  );
}
