# Manual Verification Checklist

Start both services, seed the database, and open `http://localhost:5173`.

## District Admin

- [ ] Select Dana Mitchell.
- [ ] Dashboard shows three schools and four classes.
- [ ] Create a school; expect success and a `school.created` audit event.
- [ ] Create a planned term; expect success and a `term.created` event.
- [ ] Add a staff member with no role; expect only a `user.created` audit event.
- [ ] Add a staff member with an initial Teacher role; expect `user.created`
      and `role.granted` events.
- [ ] Add a staff member with an initial Viewer role and school scope.
- [ ] Confirm the new role appears in the role-context selector.
- [ ] Create a class with optional teacher, school, and term; expect a
      `class.created` event.
- [ ] Confirm an assigned teacher sees the new class in Teacher context.
- [ ] Confirm a matching School Admin sees the new class in school scope.
- [ ] Assign Chemistry Foundations to Northview and Fall 2026.
- [ ] Confirm school and term appear in the class table.
- [ ] Transfer Biology Lab 9A to James Carter with a reason.
- [ ] Confirm owner changes and a `class.transferred` event contains before,
      after, and reason.

## School Admin

- [ ] Switch to Marcus Lee.
- [ ] Schools lists Northview High School and Silver Oak University.
- [ ] Classes lists only classes from Marcus's assigned schools.
- [ ] Direct request to `/api/schools/school_cedar` returns `403`.
- [ ] Add staff, grant role, add class, assign, transfer, and revoke controls
      are unavailable or disabled.
- [ ] Audit log contains only Northview- and Silver Oak-related events.

## Curriculum Lead

- [ ] Switch to Priya Shah.
- [ ] School, term, class, and curriculum structure is visible district-wide.
- [ ] Class assignment and transfer controls are disabled.
- [ ] Direct transfer API request returns `403`.

## Teacher

- [ ] Switch to Elena Garcia.
- [ ] Classes lists only classes currently owned by Elena.
- [ ] Schools reflects only schools connected to those classes.
- [ ] Staff roles does not expose other users' district grants.
- [ ] Direct school-create, role-grant, class-assign, and class-transfer
      requests return `403`.
- [ ] Audit history is limited to Elena's visible class resources.

## Robin Viewer

- [ ] Switch to Robin Chen - Viewer.
- [ ] Northview data is visible.
- [ ] Every mutation control is disabled.
- [ ] Direct staff-create, role-grant, class-create, assign, and transfer
      requests return `403`.

## Automated evidence

- [ ] Open **Access verification** and confirm 6/6 checks report PASS.
- [ ] Run `python -m pytest` in `backend`; all permission and audit tests pass.
- [ ] Run `npm run build` in `frontend`; TypeScript and Vite build pass.

## Audit event checks

- [ ] School create records actor, school, and after value.
- [ ] Term create records actor, dates/status, and resource ID.
- [ ] Staff create records actor, new user, email, and creation reason.
- [ ] Role grant records user, role type, and scope.
- [ ] Class create records actor, owner, school, term, and class metadata.
- [ ] Class assignment records previous and new school/term.
- [ ] Class transfer records previous/new teacher, school, term, and reason.
