import { ChevronDown, LogOut, Shield } from "lucide-react";
import { Navigate, Outlet, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { RoleBadge, roleLabel } from "./RoleBadge";
import { Sidebar } from "./Sidebar";

export function Layout() {
  const { user, identities, identity, role, loading, selectIdentity } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  if (loading) return <div className="grid min-h-screen place-items-center text-sm text-slate-500">Loading console...</div>;
  if (!user) return <Navigate to="/login" replace state={{ from: location }} />;

  return (
    <div className="min-h-screen">
      <Sidebar />
      <div className="lg:pl-64">
        <header className="sticky top-0 z-20 flex h-17 items-center justify-between border-b border-slate-200 bg-white/90 px-5 py-3 backdrop-blur md:px-8">
          <div className="flex items-center gap-2 text-sm font-semibold text-slate-600">
            <Shield className="h-4 w-4 text-forest-600" />
            Governance Console
          </div>
          <div className="flex items-center gap-3">
            {role && <RoleBadge role={role} />}
            <div className="relative hidden sm:block">
              <select
                className="appearance-none rounded-lg border border-slate-200 bg-white py-2 pl-3 pr-9 text-sm font-semibold text-slate-700 outline-none"
                value={identity?.key ?? ""}
                onChange={(event) => selectIdentity(event.target.value)}
                aria-label="Switch identity context"
              >
                {identities.map((item) => (
                  <option key={item.key} value={item.key}>
                    {item.user.name} — {roleLabel(item.role)}
                  </option>
                ))}
              </select>
              <ChevronDown className="pointer-events-none absolute right-3 top-2.5 h-4 w-4 text-slate-400" />
            </div>
            <button
              className="rounded-lg p-2 text-slate-400 hover:bg-slate-100"
              title="Return to role switcher"
              onClick={() => navigate("/login")}
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </header>
        <main className="px-5 py-7 md:px-8 md:py-9">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
