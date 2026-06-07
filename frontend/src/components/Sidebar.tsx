import {
  Building2,
  CalendarRange,
  CheckCircle2,
  ClipboardList,
  LayoutDashboard,
  ScrollText,
  ShieldCheck,
} from "lucide-react";
import { NavLink } from "react-router-dom";
import clsx from "clsx";

const nav = [
  { to: "/", label: "Overview", icon: LayoutDashboard },
  { to: "/schools", label: "Schools", icon: Building2 },
  { to: "/terms", label: "Academic terms", icon: CalendarRange },
  { to: "/roles", label: "Staff roles", icon: ShieldCheck },
  { to: "/classes", label: "Classes", icon: ClipboardList },
  { to: "/audit", label: "Audit log", icon: ScrollText },
  { to: "/verification", label: "Access verification", icon: CheckCircle2 },
];

export function Sidebar() {
  return (
    <aside className="fixed inset-y-0 left-0 z-30 hidden w-64 flex-col bg-forest-900 text-white lg:flex">
      <div className="border-b border-white/10 px-6 py-6">
        <div className="flex items-center gap-3">
          <div className="grid h-10 w-10 place-items-center rounded-xl bg-white text-lg font-bold text-forest-900">A</div>
          <div>
            <p className="font-bold">Almaa EDU</p>
            <p className="text-xs text-white/55">District governance</p>
          </div>
        </div>
      </div>
      <nav className="flex-1 space-y-1 px-3 py-5">
        {nav.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === "/"}
            className={({ isActive }) =>
              clsx(
                "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition",
                isActive ? "bg-white text-forest-900" : "text-white/70 hover:bg-white/10 hover:text-white",
              )
            }
          >
            <item.icon className="h-4 w-4" />
            {item.label}
          </NavLink>
        ))}
      </nav>
      <div className="m-4 rounded-xl border border-white/10 bg-white/5 p-4">
        <p className="text-xs font-semibold uppercase tracking-wider text-white/45">District</p>
        <p className="mt-2 text-sm font-semibold leading-5">Redwood Unified School District</p>
      </div>
    </aside>
  );
}

