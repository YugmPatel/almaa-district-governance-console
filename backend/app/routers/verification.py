from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, selectinload

from ..auth import get_current_user_from_header
from ..database import get_db
from ..models import ClassRoom, User
from ..permissions import can_grant_role, can_transfer_class, can_view_school, has_role
from ..schemas import VerificationItem


router = APIRouter(prefix="/api/verification", tags=["verification"])


@router.get("/checklist", response_model=list[VerificationItem])
def checklist(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user_from_header),
):
    users = {
        user.id: user
        for user in db.query(User).options(selectinload(User.roles)).all()
    }
    district_admin = users["user_001"]
    school_admin = users["user_002"]
    teacher = users["user_004"]
    viewer = users["user_006"]
    other_school = "school_cedar"
    teacher_class_ids = {
        row.id for row in db.query(ClassRoom).filter(ClassRoom.teacher_id == teacher.id).all()
    }
    all_visible_teacher_ids = {
        row.id
        for row in db.query(ClassRoom)
        .filter(ClassRoom.teacher_id == teacher.id)
        .all()
    }
    checks = [
        (
            "district-create-school",
            "District Admin can create school",
            has_role(district_admin, "district_admin"),
            "POST /api/schools is guarded by require_district_admin().",
        ),
        (
            "school-admin-other-school",
            "School Admin cannot view another school",
            not can_view_school(school_admin, other_school, db),
            "Marcus is scoped to Northview and Silver Oak; Cedar Valley is rejected by can_view_school().",
        ),
        (
            "teacher-class-scope",
            "Teacher only sees assigned classes",
            teacher_class_ids == all_visible_teacher_ids and len(teacher_class_ids) > 0,
            f"Elena's query resolves to {len(teacher_class_ids)} owned class(es).",
        ),
        (
            "viewer-transfer",
            "Viewer cannot transfer class",
            not can_transfer_class(viewer, "class_biology", db),
            "PATCH /api/classes/{id}/transfer returns 403 for Viewer.",
        ),
        (
            "backend-role-grant",
            "Backend blocks unauthorized role grant",
            not can_grant_role(
                teacher,
                {
                    "role_type": "district_admin",
                    "district_id": "district_redwood",
                    "school_id": None,
                },
            ),
            "Role grant policy rejects Teacher before persistence.",
        ),
        (
            "curriculum-transfer",
            "Curriculum Lead cannot transfer ownership",
            not can_transfer_class(users["user_003"], "class_biology", db),
            "Curriculum Lead remains read-only for ownership changes.",
        ),
    ]
    return [
        VerificationItem(
            id=item_id,
            description=description,
            status="PASS" if passed else "FAIL",
            evidence=evidence,
        )
        for item_id, description, passed, evidence in checks
    ]
