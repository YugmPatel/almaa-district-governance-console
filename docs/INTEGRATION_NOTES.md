# Integration Notes

## Mapping to Almaa EDU

The prototype treats Almaa's current classroom records as the source of truth
for teaching activity. The governance layer adds references and controls around
those records:

- Existing class creation, rosters, lessons, assignments, submissions,
  gradebook, and analytics remain unchanged.
- Governance supplies district, school, term, and accountable teacher links.
- Existing user accounts receive scoped staff grants.
- Ownership changes call the same class service Almaa already uses, with an
  audit event written in the same transaction or durable event workflow.

## Data Almaa would provide

- Existing user IDs and identity-provider subjects
- Existing class IDs, teacher ownership, subjects, and grade metadata
- District and school identifiers from SIS/customer onboarding
- Academic calendar data
- Existing organization membership, if already modeled

## New production data

- `districts`
- `schools` with stable external/SIS identifiers
- `academic_terms`
- `staff_role_grants` with district or school scope
- `school_id`, `district_id`, and `term_id` on classroom records
- append-only `audit_events`

Production PostgreSQL should add foreign-key indexes, uniqueness constraints
for active role grants, JSONB audit payloads, and schema migrations.

## Real authentication and authorization

`X-User-Id` plus `X-Role-Type` are only a prototype identity-context shim. A
production request would:

1. Validate an OIDC/JWT session at the gateway or API.
2. Resolve the token subject to an Almaa user.
3. Load effective role grants from a cache or authorization service.
4. apply district/school/class scope in repository queries.
5. re-check mutation capability in the domain service.

Frontend capability flags improve usability, but backend checks remain the
authority. Object-level access must be checked before returning a school,
class, role, or audit record.

## Production audit generation

For a monolith, write the domain change and an outbox row in one database
transaction, then publish an immutable audit event asynchronously. For a
service architecture, include actor, tenant, request ID, before/after snapshot,
reason, and source service in a shared event schema.

Sensitive student content should not be copied into audit payloads. Retention,
export, and legal-hold policies should be configurable by district.

## Procurement-readiness enhancements

- SSO/SAML and SCIM lifecycle management
- SIS sync for schools, terms, staff, and class placement
- Delegated custom roles and fine-grained capabilities
- approval workflows for high-impact transfers and role grants
- bulk import, dry-run, and rollback reports
- audit export, retention policy, and anomaly alerts
- district data residency and retention controls
- support impersonation with explicit reason and audit markers
- accessibility review and keyboard-complete workflows
- managed PostgreSQL, migrations, observability, and rate limits
