from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from .models import ClassRoom, StaffRole, User


def get_user_roles(user: User) -> list[StaffRole]:
    return list(user.roles)


def has_role(user: User, role_type: str) -> bool:
    return any(role.role_type == role_type for role in user.roles)


def district_ids(user: User) -> set[str]:
    return {role.district_id for role in user.roles if role.district_id}


def school_ids(user: User) -> set[str]:
    return {role.school_id for role in user.roles if role.school_id}


def require_district_admin(user: User) -> None:
    if not has_role(user, "district_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="District Admin permission is required.",
        )


def can_view_school(user: User, school_id: str, db: Session) -> bool:
    if has_role(user, "district_admin") or has_role(user, "curriculum_lead"):
        return True
    if school_id in school_ids(user):
        return True
    if has_role(user, "teacher"):
        return (
            db.query(ClassRoom)
            .filter(
                ClassRoom.school_id == school_id,
                ClassRoom.teacher_id == user.id,
            )
            .first()
            is not None
        )
    return False


def can_manage_school(user: User, school_id: str) -> bool:
    return has_role(user, "district_admin") or (
        has_role(user, "school_admin") and school_id in school_ids(user)
    )


def can_view_class(user: User, class_id: str, db: Session) -> bool:
    classroom = db.get(ClassRoom, class_id)
    if not classroom:
        return False
    if has_role(user, "district_admin") or has_role(user, "curriculum_lead"):
        return True
    if classroom.school_id and classroom.school_id in school_ids(user):
        return True
    return has_role(user, "teacher") and classroom.teacher_id == user.id


def can_transfer_class(user: User, class_id: str, db: Session) -> bool:
    return has_role(user, "district_admin") and db.get(ClassRoom, class_id) is not None


def can_grant_role(user: User, role_scope: dict[str, str | None]) -> bool:
    if has_role(user, "district_admin"):
        return True
    if has_role(user, "school_admin"):
        return (
            role_scope.get("school_id") in school_ids(user)
            and role_scope.get("role_type") not in {"district_admin", "curriculum_lead"}
        )
    return False

