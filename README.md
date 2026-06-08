# Almaa District Governance Console

A standalone full-stack prototype that adds district governance above Almaa
EDU's existing classroom product. It demonstrates how a district can own
organizational structure, academic terms, staff access, class placement,
ownership transfers, and audit history without rebuilding teacher or student
workflows.

## Architecture Overview

![Almaa District Governance Console Architecture](docs/images/architecture-overview.png)

This prototype is structured as a standalone full-stack governance layer for Almaa EDU. The React admin console sends mock `X-User-Id` and `X-Role-Type` identity-context headers to the FastAPI backend. The backend applies role and scope checks before returning data or allowing mutations. SQLAlchemy models persist districts, schools, terms, users, staff roles, classes, and audit events in a local SQLite database.

## Why this matters for Almaa EDU

Classroom features help educators teach. District adoption also requires
centralized authority: administrators need to know which schools and terms
classes belong to, who can access each scope, who owns a class, and how a
governance decision changed over time. This prototype supplies that control
plane and enforces it in the API rather than relying on hidden frontend
buttons.

## Tech stack

- Frontend: React 18, TypeScript, Vite, Tailwind CSS, React Router
- Backend: FastAPI, Python 3.12, SQLAlchemy 2, Pydantic 2
- Database: SQLite with deterministic mock seed data
- Verification: Pytest backend tests plus an in-product access checklist

## Project structure

```text
backend/        FastAPI service, models, seed, permission policy, tests
frontend/       React admin console
docs/           API, schema, integration, verification, and demo notes
```

## Architecture

```text
React + TypeScript Admin Console
              |
              | X-User-Id + X-Role-Type context headers
              v
       FastAPI REST API
              |
              | permission helpers + scoped query filtering
              v
       SQLAlchemy Models
              |
              v
      SQLite Demo Database
              |
              v
 Audit Events + Verification Checks
```

- **Admin console:** Presents district governance workflows and role-aware
  controls without replacing Almaa's classroom experience.
- **Mock identity context:** `X-User-Id` and `X-Role-Type` select a seeded reviewer role context.
  It substitutes for authentication only, not authorization.
- **FastAPI API:** Applies object-level permission checks and scoped query
  filtering before returning data or accepting a mutation.
- **SQLAlchemy models:** Represent districts, schools, terms, role grants,
  existing classes, and audit events.
- **SQLite database:** Keeps the local reviewer setup portable and can be
  reset to a deterministic state.
- **Audit and verification:** Sensitive governance actions create audit
  records, while the Access Verification page exercises backend policy checks.

## Quick start

### Backend

```bash
cd backend
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

macOS/Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

On the first backend startup, the app creates the SQLite schema and inserts
the clean baseline demo data automatically. Later restarts preserve staff,
classes, role grants, transfers, and other demo actions created by the
reviewer.

OpenAPI documentation: `http://localhost:8001/docs`

### Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

To point the frontend at another backend, set `VITE_API_URL`.

### Reset demo data

The seed command drops and recreates the demo schema, then inserts the same
reviewer data every time:

```bash
cd backend
python -m app.seed
```

Run this whenever you want to discard local demo changes and return to the
clean submission state.

## Demo users

| User          | Role            | Scope                                  |
| ------------- | --------------- | -------------------------------------- |
| Dana Mitchell | District Admin  | Redwood Unified                        |
| Marcus Lee    | School Admin    | Northview High School and Silver Oak University |
| Priya Shah    | Curriculum Lead | District-wide read access              |
| Elena Garcia  | Teacher         | Class ownership scope                  |
| James Carter  | Teacher         | Class ownership scope                  |
| Robin Chen    | Viewer          | Northview read-only                    |

The selected identity context is stored in `localStorage` and sent as
`X-User-Id` plus `X-Role-Type` on API requests. This deliberately replaces
authentication only; authorization and scope resolution are still enforced by
the backend.

## Reviewer Quick Path

1. From `backend`, install dependencies with `pip install -r requirements.txt`
   and start the API with `uvicorn app.main:app --reload --port 8001`. The
   baseline demo database is created automatically on first startup.
2. From `frontend`, install dependencies with `npm install` and start the
   console with `npm run dev`.
3. Open `http://localhost:5173`, select **Dana Mitchell** as District Admin,
   and enter the console.
4. On **Staff roles**, add a staff member and optionally assign an initial
   scoped role in the same flow.
5. On **Classes**, add a class with optional teacher, school, and term.
6. Assign an unplaced class, then transfer a class to another teacher with a
   professional reason.
7. Open **Audit log** and confirm actor, resource, before/after values, and
   reason are traceable.
8. Switch to **Marcus Lee**, **Elena Garcia**, **James Carter**,
   **Robin Chen**, and **Priya Shah** to verify school, class ownership,
   viewer, and broad read-only scopes.
9. Open **Access verification** and confirm **6/6 checks passing**.

The seed includes Northview High School, Cedar Valley Middle School, Silver Oak
University, and Fall 2026. Two classes remain partially unassigned so the
assignment workflow is immediately demonstrable.

## Product Decisions

- District Admin is the only role with full mutation power across the
  governance console.
- School Admin is limited to assigned schools. The API also constrains any
  permitted school-level action to those school IDs.
- Teachers are scoped by current class ownership, not by a district-wide role.
- Viewer is read-only and school-scoped.
- Curriculum Lead has broad read visibility but cannot transfer class
  ownership or change governance data.
- Sensitive governance actions write audit events with actor and change
  context.
- Backend permissions and scoped queries filter data before it reaches the
  frontend.
- Hidden or disabled UI controls improve clarity, but are never treated as a
  security boundary.

## Tests and build verification

```bash
cd backend
python -m pytest

cd ../frontend
npm run build
```

See [docs/VERIFICATION_CHECKLIST.md](docs/VERIFICATION_CHECKLIST.md) for manual
role and audit checks.

## Known tradeoffs

- Prototype identity uses a trusted header and is not production
  authentication.
- A user has one seeded primary role in the UI, although the data model
  supports multiple grants.
- SQLite and synchronous SQLAlchemy keep local setup small; production should
  use managed PostgreSQL and migration tooling.
- Deletion and bulk operations are intentionally excluded.
- The console keeps governance mutation controls District Admin-focused;
  backend policy still scopes any supported School Admin action to assigned
  schools.
- Audit payloads are stored as JSON text for SQLite portability.

## What I would build next

If this feature were continued inside Almaa EDU, I would focus on turning the
prototype governance layer into a production-ready district administration
surface while still preserving the existing classroom workflows.

The next steps would be:

1. **Integrate with Almaa's real identity system**
   Replace prototype role switching with real authentication, SSO, and
   district-managed user identities. The current `X-User-Id` and
   `X-Role-Type` headers are intentionally used only to make role and scope
   behavior easy to review in the standalone prototype.

2. **Connect to existing classroom records**
   Keep classrooms as the source of learning activity, but let this governance
   console manage administrative metadata around them, such as school
   ownership, academic term assignment, staff role access, and class ownership
   transfers.

3. **Add production-grade permission policies**
   Expand the current backend permission helpers into a formal policy layer
   that can support more district roles, delegated permissions, and stricter
   audit requirements.

4. **Improve audit review workflows**
   Add audit detail views, before/after comparisons, filters by
   actor/resource/date, and export support for district administrators.

5. **Support operational onboarding**
   Add safer staff onboarding flows, invite-based access, bulk import from
   SIS/rostering systems, and validation before users receive production
   access.

6. **Prepare for real deployment**
   Move from SQLite to a production database, add migrations,
   environment-based configuration, structured logging, monitoring, and
   API-level rate limiting.

I intentionally kept these items out of the prototype so the submission stays
focused on Instruction Set A: district governance, scoped access, class
ownership, auditability, and reviewer-friendly setup.

## Supporting documentation

- [API contract](docs/API_CONTRACT.md)
- [Database schema](docs/SCHEMA.md)
- [Integration notes](docs/INTEGRATION_NOTES.md)
- [Verification checklist](docs/VERIFICATION_CHECKLIST.md)
- [Demo script](docs/DEMO_SCRIPT.md)
