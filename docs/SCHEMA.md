# Database Schema

## District

`id`, `name`, `state`, `created_at`, `updated_at`

Top-level tenant and governance boundary. All schools, terms, classes, and audit
events belong to a district.

## School

`id`, `district_id`, `name`, `school_code`, `address`, `status`,
`created_at`, `updated_at`

`district_id` links each school to its owning district. `school_code` is unique
and supports stable imports from a district SIS.

## AcademicTerm

`id`, `district_id`, `name`, `start_date`, `end_date`, `status`,
`created_at`, `updated_at`

Terms are district-owned so classes can be grouped consistently across schools.
Status supports planned, active, and archived lifecycle states.

## User

`id`, `name`, `email`, `title`, `created_at`, `updated_at`

Identity is separate from authorization. In production, this row would map to
Almaa's identity provider subject and staff profile.

## StaffRole

`id`, `user_id`, `role_type`, `district_id`, `school_id`, `created_at`,
`updated_at`, `created_by`

A grant combines capability with scope. District grants use `district_id`;
school grants also carry `school_id`. Multiple rows allow one user to hold
different responsibilities without adding role columns to `User`.

Supported roles:

- `district_admin`
- `school_admin`
- `curriculum_lead`
- `teacher`
- `viewer`

## Class

`id`, `district_id`, `school_id`, `term_id`, `name`, `subject`,
`grade_level`, `teacher_id`, `status`, `created_at`, `updated_at`

This represents an existing Almaa classroom, not a replacement classroom
system. Nullable `school_id` and `term_id` allow legacy classroom records to be
discovered and brought under governance incrementally.

## AuditEvent

`id`, `district_id`, `school_id`, `actor_user_id`, `action`,
`resource_type`, `resource_id`, `resource_name`, `before_value`,
`after_value`, `metadata`, `created_at`

Audit rows are append-only at the application level. `district_id` and optional
`school_id` permit fast scope filtering. Before/after and metadata are JSON text
in SQLite and would naturally become JSONB in PostgreSQL.

## Relationships

```text
District 1 ── * School
District 1 ── * AcademicTerm
District 1 ── * Class
District 1 ── * StaffRole
District 1 ── * AuditEvent
School   1 ── * Class
School   1 ── * StaffRole
Term     1 ── * Class
User     1 ── * StaffRole
User     1 ── * Class (teacher ownership)
User     1 ── * AuditEvent (actor)
```

This model supports district governance by keeping organizational scope,
authorization grants, classroom placement, and accountability explicit and
queryable.

