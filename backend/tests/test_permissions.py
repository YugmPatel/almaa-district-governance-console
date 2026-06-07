def headers(user_id: str) -> dict[str, str]:
    return {"X-User-Id": user_id}


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_school_admin_cannot_view_other_school(client):
    response = client.get(
        "/api/schools/school_cedar",
        headers=headers("user_002"),
    )
    assert response.status_code == 403


def test_teacher_only_sees_owned_classes(client):
    response = client.get("/api/classes", headers=headers("user_004"))
    assert response.status_code == 200
    assert {row["teacher_id"] for row in response.json()} == {"user_004"}


def test_viewer_cannot_transfer_class(client):
    response = client.patch(
        "/api/classes/class_biology/transfer",
        headers=headers("user_006"),
        json={"new_teacher_id": "user_005", "reason": "Coverage update"},
    )
    assert response.status_code == 403


def test_admin_transfer_creates_audit_event(client):
    response = client.patch(
        "/api/classes/class_biology/transfer",
        headers=headers("user_001"),
        json={"new_teacher_id": "user_005", "reason": "Balanced staffing"},
    )
    assert response.status_code == 200
    assert response.json()["teacher_id"] == "user_005"
    events = client.get(
        "/api/audit-events?action=class.transferred",
        headers=headers("user_001"),
    ).json()
    assert events[0]["metadata"]["reason"] == "Balanced staffing"


def test_teacher_cannot_grant_role(client):
    response = client.post(
        "/api/roles",
        headers=headers("user_004"),
        json={
            "user_id": "user_005",
            "role_type": "district_admin",
            "district_id": "district_redwood",
        },
    )
    assert response.status_code == 403

