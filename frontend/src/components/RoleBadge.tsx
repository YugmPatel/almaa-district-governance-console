import { RoleType } from "../types";

const labels: Record<RoleType, string> = {
  district_admin: "District Admin",
  school_admin: "School Admin",
  curriculum_lead: "Curriculum Lead",
  teacher: "Teacher",
  viewer: "Viewer",
};

export function RoleBadge({ role }: { role: RoleType }) {
  return (
    <span className="inline-flex rounded-full bg-forest-50 px-2.5 py-1 text-xs font-semibold text-forest-700">
      {labels[role]}
    </span>
  );
}

export function roleLabel(role?: RoleType | null) {
  return role ? labels[role] : "No role";
}

