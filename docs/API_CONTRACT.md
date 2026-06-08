# API Contract

Base URL: `http://localhost:8001`

Except for `/health` and `/api/mock-users`, requests require:

```http
X-User-Id: user_001
X-Role-Type: district_admin
```

Errors use `{"detail": "Human-readable reason"}` with `401`, `403`, `404`,
`409`, or `422` as appropriate.

## Concrete authorization examples

All protected requests identify a seeded demo user and active role context
with `X-User-Id` and `X-Role-Type`. The backend validates that the role is
assigned to the user, then applies only grants of that role type when deciding
what the user may see or change.

### Authorized: District Admin lists classes

Dana Mitchell is seeded as `user_001` with the District Admin role:

```bash
curl -H "X-User-Id: user_001" \
  -H "X-Role-Type: district_admin" \
  http://localhost:8001/api/classes
```

The request returns `200 OK` with all classes in the district scope.

### Unauthorized: Viewer attempts a class transfer

Robin Chen is seeded as `user_006` with a read-only Viewer role:

```bash
curl -X PATCH \
  -H "Content-Type: application/json" \
  -H "X-User-Id: user_006" \
  -H "X-Role-Type: viewer" \
  -d '{"new_teacher_id":"user_005","reason":"Attempted unauthorized transfer"}' \
  http://localhost:8001/api/classes/class_biology/transfer
```

The request is rejected with `403 Forbidden` because Viewer cannot transfer
class ownership. Hiding or disabling the transfer control in the frontend is
not the security boundary; the API independently enforces this permission.

## Endpoints

| Method | Endpoint | Purpose | Permission |
| --- | --- | --- | --- |
| GET | `/health` | Service health | Public |
| GET | `/api/me` | Current mock identity and active role grants | Any selected context |
| GET | `/api/mock-users` | Users for role switcher | Public prototype endpoint |
| GET | `/api/dashboard/summary` | Scoped counts and recent activity | Scope-filtered |
| GET | `/api/schools` | Visible schools | Scope-filtered |
| POST | `/api/schools` | Create school | District Admin |
| GET | `/api/schools/{id}` | School detail | Visible school only |
| PATCH | `/api/schools/{id}` | Update school metadata | District Admin or matching School Admin |
| GET | `/api/terms` | Visible terms | Scope-filtered; read-only for non-admin |
| POST | `/api/terms` | Create term | District Admin |
| PATCH | `/api/terms/{id}` | Update term | District Admin |
| GET | `/api/users` | Staff available to current scope | Scope-filtered |
| POST | `/api/users` | Create staff member | District Admin |
| GET | `/api/users/teachers` | Teacher candidates | Scope-filtered |
| GET | `/api/roles` | Visible grants | Scope-filtered |
| POST | `/api/roles` | Grant role | District Admin |
| DELETE | `/api/roles/{id}` | Revoke role | District Admin; active self-admin grant protected |
| GET | `/api/classes` | Existing classes | Scope-filtered |
| POST | `/api/classes` | Create class | District Admin |
| PATCH | `/api/classes/{id}/assign` | Bind school and term | District Admin |
| PATCH | `/api/classes/{id}/transfer` | Transfer ownership and optional placement | District Admin |
| GET | `/api/audit-events` | Filtered audit history | Scope-filtered, read-only |
| GET | `/api/verification/checklist` | Backend-derived policy checks | Any selected user |

## Request and response examples

### Create school

```json
{
  "name": "Redwood Academy",
  "school_code": "RWA",
  "address": "100 District Way",
  "status": "active"
}
```

```json
{
  "id": "school_abc123",
  "district_id": "district_redwood",
  "name": "Redwood Academy",
  "school_code": "RWA",
  "address": "100 District Way",
  "status": "active",
  "created_at": "2026-06-06T18:00:00Z"
}
```

### Create term

```json
{
  "name": "Fall 2027",
  "start_date": "2027-08-16",
  "end_date": "2027-12-17",
  "status": "planned"
}
```

Term responses add `id`, `district_id`, and `created_at`.

### Create staff

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -H "X-User-Id: user_001" \
  -H "X-Role-Type: district_admin" \
  -d '{"first_name":"Avery","last_name":"Brooks","email":"avery@redwood.edu","role_type":"teacher"}' \
  http://localhost:8001/api/users
```

The response contains the generated user ID, full name, normalized email, and
the default `Staff Member` title. `role_type` and `school_id` are optional.
School Admin and Viewer initial roles require a valid `school_id`; Teacher,
District Admin, and Curriculum Lead do not accept one. Staff creation and its
initial role grant commit together and produce `user.created` and
`role.granted` audit events. Duplicate email addresses return `409`.

### Grant role

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -H "X-User-Id: user_001" \
  -H "X-Role-Type: district_admin" \
  -d '{"user_id":"user_005","role_type":"school_admin","school_id":"school_cedar"}' \
  http://localhost:8001/api/roles
```

The response includes the grant plus nested `user` and optional `school`.
District scope is derived from the active District Admin context. School Admin
and Viewer require `school_id`; Teacher uses class ownership scope. Duplicate
identical grants return `409`.

### Create class

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -H "X-User-Id: user_001" \
  -H "X-Role-Type: district_admin" \
  -d '{"name":"Environmental Systems","subject":"Science","grade_level":"10","teacher_id":"user_004","school_id":"school_northview","term_id":"term_fall_2026"}' \
  http://localhost:8001/api/classes
```

Teacher, school, and term are optional. When supplied, each reference is
validated and the new class immediately participates in teacher and school
scope filtering.

### Unauthorized non-admin mutation

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -H "X-User-Id: user_006" \
  -H "X-Role-Type: viewer" \
  -d '{"name":"Blocked Class","subject":"Science","grade_level":"9"}' \
  http://localhost:8001/api/classes
```

The request returns `403 Forbidden`. The same backend restriction applies to
staff creation, role grants, class assignment, and class transfer.

### Assign class

```json
{
  "school_id": "school_northview",
  "term_id": "term_fall_2026"
}
```

The response is the class with nested teacher, school, and term. The operation
creates `class.assigned` audit history with the previous and new placement.

### Transfer class

```json
{
  "new_teacher_id": "user_005",
  "new_school_id": "school_cedar",
  "new_term_id": "term_fall_2026",
  "reason": "District staffing realignment"
}
```

`new_school_id` and `new_term_id` may be omitted to retain current placement.
The new owner must have a Teacher role. The audit event contains before/after
teacher, school, and term IDs plus the reason.

### Filter audit events

```http
GET /api/audit-events?action=class.transferred&actor=user_001&resource_type=class
```

```json
[
  {
    "id": "audit_abc123",
    "actor_name": "Dana Mitchell",
    "action": "class.transferred",
    "resource_type": "class",
    "resource_id": "class_biology",
    "resource_name": "Biology Lab 9A",
    "before_value": {"teacher_id": "user_004"},
    "after_value": {"teacher_id": "user_005"},
    "metadata": {"reason": "District staffing realignment"},
    "created_at": "2026-06-06T18:00:00Z"
  }
]
```

### Dashboard summary

```json
{
  "total_schools": 3,
  "active_terms": 1,
  "total_classes": 4,
  "total_users": 6,
  "recent_audit_events": []
}
```

Every count is calculated after applying the current user's scope.
