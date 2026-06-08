export type RoleType =
  | "district_admin"
  | "school_admin"
  | "curriculum_lead"
  | "teacher"
  | "viewer";

export interface Role {
  id: string;
  role_type: RoleType;
  district_id: string | null;
  school_id: string | null;
}

export interface User {
  id: string;
  name: string;
  email: string;
  title: string;
  roles?: Role[];
}

export interface School {
  id: string;
  district_id: string;
  name: string;
  school_code: string;
  address: string | null;
  status: string;
  created_at: string;
}

export interface Term {
  id: string;
  district_id: string;
  name: string;
  start_date: string;
  end_date: string;
  status: string;
  created_at: string;
}

export interface StaffRole extends Role {
  user_id: string;
  created_by: string;
  created_at: string;
  user: User;
  school: School | null;
}

export interface Classroom {
  id: string;
  district_id: string;
  school_id: string | null;
  term_id: string | null;
  name: string;
  subject: string;
  grade_level: string;
  teacher_id: string | null;
  status: string;
  school: School | null;
  term: Term | null;
  teacher: User | null;
}

export interface AuditEvent {
  id: string;
  district_id: string;
  school_id: string | null;
  actor_user_id: string;
  actor_name: string;
  action: string;
  resource_type: string;
  resource_id: string;
  resource_name: string;
  before_value: Record<string, unknown> | null;
  after_value: Record<string, unknown> | null;
  metadata: Record<string, unknown> | null;
  created_at: string;
}

export interface DashboardSummary {
  total_schools: number;
  active_terms: number;
  total_classes: number;
  total_users: number;
  recent_audit_events: AuditEvent[];
}

export interface VerificationItem {
  id: string;
  description: string;
  status: "PASS" | "FAIL";
  evidence: string;
}
