from app.database import Base, SessionLocal, engine
from app.models import District, User
from app.seed import ensure_seeded


def headers(user_id: str, role_type: str | None = None) -> dict[str, str]:
    result = {"X-User-Id": user_id}
    if role_type:
        result["X-Role-Type"] = role_type
    return result


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_ensure_seeded_populates_an_empty_database():
    Base.metadata.drop_all(bind=engine)

    assert ensure_seeded() is True

    with SessionLocal() as db:
        assert db.get(District, "district_redwood") is not None
        users = db.query(User).all()
        assert {user.name for user in users} == {
            "Dana Mitchell",
            "Marcus Lee",
            "Elena Garcia",
            "James Carter",
            "Robin Chen",
            "Priya Shah",
        }
        assert {
            (user.name, role.role_type)
            for user in users
            for role in user.roles
        } == {
            ("Dana Mitchell", "district_admin"),
            ("Marcus Lee", "school_admin"),
            ("Elena Garcia", "teacher"),
            ("James Carter", "teacher"),
            ("Robin Chen", "viewer"),
            ("Priya Shah", "curriculum_lead"),
        }


def test_ensure_seeded_preserves_existing_data():
    with SessionLocal() as db:
        db.add(
            User(
                id="user_reviewer_action",
                name="Reviewer Created",
                email="reviewer.created@redwood.edu",
                title="Staff Member",
            )
        )
        db.commit()

    assert ensure_seeded() is False

    with SessionLocal() as db:
        assert db.get(User, "user_reviewer_action") is not None


def test_mock_users_are_public_and_include_distinct_role_contexts(client):
    response = client.get("/api/mock-users")
    assert response.status_code == 200

    contexts = {
        (user["name"], role["role_type"])
        for user in response.json()
        for role in user["roles"]
    }
    assert contexts == {
        ("Dana Mitchell", "district_admin"),
        ("Priya Shah", "curriculum_lead"),
        ("Marcus Lee", "school_admin"),
        ("Elena Garcia", "teacher"),
        ("James Carter", "teacher"),
        ("Robin Chen", "viewer"),
    }


def test_protected_route_without_headers_is_rejected(client):
    response = client.get("/api/dashboard/summary")
    assert response.status_code == 401


def test_unknown_user_context_is_rejected(client):
    response = client.get(
        "/api/dashboard/summary",
        headers=headers("user_missing", "viewer"),
    )
    assert response.status_code == 401


def test_school_admin_cannot_view_other_school(client):
    response = client.get(
        "/api/schools/school_cedar",
        headers=headers("user_002", "school_admin"),
    )
    assert response.status_code == 403


def test_teacher_only_sees_owned_classes(client):
    response = client.get(
        "/api/classes",
        headers=headers("user_004", "teacher"),
    )
    assert response.status_code == 200
    assert {row["teacher_id"] for row in response.json()} == {"user_004"}


def test_viewer_cannot_transfer_class(client):
    response = client.patch(
        "/api/classes/class_biology/transfer",
        headers=headers("user_006", "viewer"),
        json={"new_teacher_id": "user_005", "reason": "Coverage update"},
    )
    assert response.status_code == 403


def test_robin_seed_has_viewer_context_only(client):
    viewer = client.get(
        "/api/classes",
        headers=headers("user_006", "viewer"),
    )
    teacher = client.get(
        "/api/classes",
        headers=headers("user_006", "teacher"),
    )

    assert viewer.status_code == 200
    assert teacher.status_code == 403
    assert {row["id"] for row in viewer.json()} == {"class_biology"}

    viewer_me = client.get("/api/me", headers=headers("user_006", "viewer"))
    assert {role["role_type"] for role in viewer_me.json()["roles"]} == {"viewer"}


def test_unassigned_role_context_is_rejected(client):
    response = client.get(
        "/api/dashboard/summary",
        headers=headers("user_006", "district_admin"),
    )
    assert response.status_code == 403


def test_role_context_header_is_required(client):
    response = client.get(
        "/api/dashboard/summary",
        headers={"X-User-Id": "user_006"},
    )
    assert response.status_code == 401


def test_admin_transfer_creates_audit_event(client):
    response = client.patch(
        "/api/classes/class_biology/transfer",
        headers=headers("user_001", "district_admin"),
        json={"new_teacher_id": "user_005", "reason": "Balanced staffing"},
    )
    assert response.status_code == 200
    assert response.json()["teacher_id"] == "user_005"
    events = client.get(
        "/api/audit-events?action=class.transferred",
        headers=headers("user_001", "district_admin"),
    ).json()
    assert events[0]["metadata"]["reason"] == "Balanced staffing"


def test_teacher_cannot_grant_role(client):
    response = client.post(
        "/api/roles",
        headers=headers("user_004", "teacher"),
        json={
            "user_id": "user_005",
            "role_type": "district_admin",
            "district_id": "district_redwood",
        },
    )
    assert response.status_code == 403


def test_school_admin_cannot_grant_role(client):
    response = client.post(
        "/api/roles",
        headers=headers("user_002", "school_admin"),
        json={
            "user_id": "user_005",
            "role_type": "viewer",
            "school_id": "school_northview",
        },
    )
    assert response.status_code == 403


def test_district_admin_can_create_staff_member(client):
    response = client.post(
        "/api/users",
        headers=headers("user_001", "district_admin"),
        json={
            "first_name": "Avery",
            "last_name": "Brooks",
            "email": "avery@redwood.edu",
        },
    )
    assert response.status_code == 201
    assert response.json()["name"] == "Avery Brooks"

    events = client.get(
        "/api/audit-events?action=user.created",
        headers=headers("user_001", "district_admin"),
    ).json()
    assert events[0]["resource_id"] == response.json()["id"]
    assert events[0]["metadata"]["reason"] == "Created staff member"
    created = next(
        user
        for user in client.get("/api/mock-users").json()
        if user["id"] == response.json()["id"]
    )
    assert created["roles"] == []


def test_non_admin_cannot_create_staff_member(client):
    response = client.post(
        "/api/users",
        headers=headers("user_006", "viewer"),
        json={
            "first_name": "Avery",
            "last_name": "Brooks",
            "email": "avery@redwood.edu",
        },
    )
    assert response.status_code == 403


def test_duplicate_staff_email_is_rejected(client):
    payload = {
        "first_name": "Duplicate",
        "last_name": "Dana",
        "email": "DANA@REDWOOD.EDU",
    }
    response = client.post(
        "/api/users",
        headers=headers("user_001", "district_admin"),
        json=payload,
    )
    assert response.status_code == 409


def test_new_staff_role_appears_as_mock_identity_context(client):
    staff = client.post(
        "/api/users",
        headers=headers("user_001", "district_admin"),
        json={
            "first_name": "Avery",
            "last_name": "Brooks",
            "email": "avery@redwood.edu",
            "role_type": "teacher",
        },
    ).json()

    mock_users = client.get("/api/mock-users").json()
    created = next(user for user in mock_users if user["id"] == staff["id"])
    assert {item["role_type"] for item in created["roles"]} == {"teacher"}
    events = client.get(
        "/api/audit-events",
        headers=headers("user_001", "district_admin"),
    ).json()
    resource_events = {
        event["action"]
        for event in events
        if event["resource_id"] in {staff["id"], created["roles"][0]["id"]}
    }
    assert resource_events == {"user.created", "role.granted"}


def test_district_admin_can_create_staff_with_viewer_school_scope(client):
    staff = client.post(
        "/api/users",
        headers=headers("user_001", "district_admin"),
        json={
            "first_name": "Taylor",
            "last_name": "Morgan",
            "email": "taylor@redwood.edu",
            "role_type": "viewer",
            "school_id": "school_northview",
        },
    )
    assert staff.status_code == 201

    created = next(
        user
        for user in client.get("/api/mock-users").json()
        if user["id"] == staff.json()["id"]
    )
    assert {
        (role["role_type"], role["school_id"])
        for role in created["roles"]
    } == {("viewer", "school_northview")}


def test_initial_role_failure_does_not_create_staff(client):
    response = client.post(
        "/api/users",
        headers=headers("user_001", "district_admin"),
        json={
            "first_name": "Invalid",
            "last_name": "Scope",
            "email": "invalid@redwood.edu",
            "role_type": "viewer",
            "school_id": "school_missing",
        },
    )
    assert response.status_code == 404
    assert all(
        user["email"] != "invalid@redwood.edu"
        for user in client.get("/api/mock-users").json()
    )


def test_school_scoped_role_requires_school_and_duplicate_is_rejected(client):
    missing_scope = client.post(
        "/api/roles",
        headers=headers("user_001", "district_admin"),
        json={"user_id": "user_006", "role_type": "viewer"},
    )
    assert missing_scope.status_code == 422

    duplicate = client.post(
        "/api/roles",
        headers=headers("user_001", "district_admin"),
        json={
            "user_id": "user_006",
            "role_type": "viewer",
            "school_id": "school_northview",
        },
    )
    assert duplicate.status_code == 409


def test_district_admin_can_create_class_for_teacher_and_school_scope(client):
    response = client.post(
        "/api/classes",
        headers=headers("user_001", "district_admin"),
        json={
            "name": "Environmental Systems",
            "subject": "Science",
            "grade_level": "10",
            "teacher_id": "user_004",
            "school_id": "school_northview",
            "term_id": "term_fall_2026",
        },
    )
    assert response.status_code == 201
    class_id = response.json()["id"]

    teacher_classes = client.get(
        "/api/classes",
        headers=headers("user_004", "teacher"),
    ).json()
    school_admin_classes = client.get(
        "/api/classes",
        headers=headers("user_002", "school_admin"),
    ).json()
    assert class_id in {row["id"] for row in teacher_classes}
    assert class_id in {row["id"] for row in school_admin_classes}

    events = client.get(
        "/api/audit-events?action=class.created",
        headers=headers("user_001", "district_admin"),
    ).json()
    assert events[0]["resource_id"] == class_id


def test_non_admin_cannot_create_class(client):
    response = client.post(
        "/api/classes",
        headers=headers("user_003", "curriculum_lead"),
        json={
            "name": "Environmental Systems",
            "subject": "Science",
            "grade_level": "10",
        },
    )
    assert response.status_code == 403


def test_viewer_cannot_mutate_governance_resources(client):
    viewer_headers = headers("user_006", "viewer")
    responses = [
        client.post(
            "/api/users",
            headers=viewer_headers,
            json={
                "first_name": "Blocked",
                "last_name": "User",
                "email": "blocked@redwood.edu",
            },
        ),
        client.post(
            "/api/roles",
            headers=viewer_headers,
            json={"user_id": "user_006", "role_type": "teacher"},
        ),
        client.post(
            "/api/classes",
            headers=viewer_headers,
            json={"name": "Blocked", "subject": "Science", "grade_level": "9"},
        ),
        client.patch(
            "/api/classes/class_biology/assign",
            headers=viewer_headers,
            json={"school_id": "school_northview", "term_id": "term_fall_2026"},
        ),
        client.patch(
            "/api/classes/class_biology/transfer",
            headers=viewer_headers,
            json={"new_teacher_id": "user_005", "reason": "Blocked verification"},
        ),
    ]
    assert {response.status_code for response in responses} == {403}


def test_seeded_role_scopes_remain_intact(client):
    assert len(client.get("/api/schools", headers=headers("user_001", "district_admin")).json()) == 3
    assert len(client.get("/api/schools", headers=headers("user_003", "curriculum_lead")).json()) == 3

    marcus_schools = client.get(
        "/api/schools",
        headers=headers("user_002", "school_admin"),
    ).json()
    assert {school["id"] for school in marcus_schools} == {
        "school_northview",
        "school_silver_oak",
    }

    james_classes = client.get(
        "/api/classes",
        headers=headers("user_005", "teacher"),
    ).json()
    elena_classes = client.get(
        "/api/classes",
        headers=headers("user_004", "teacher"),
    ).json()
    assert {row["teacher_id"] for row in james_classes} == {"user_005"}
    assert {row["teacher_id"] for row in elena_classes} == {"user_004"}
