import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from ..audit_service import write_audit
from ..auth import get_current_user_from_header
from ..database import get_db
from ..models import School, StaffRole, User
from ..permissions import can_grant_role, district_ids, has_role, school_ids
from ..schemas import RoleCreate, RoleOut


router = APIRouter(prefix="/api/roles", tags=["roles"])


@router.get("", response_model=list[RoleOut])
def list_roles(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    query = db.query(StaffRole).options(
        joinedload(StaffRole.user), joinedload(StaffRole.school)
    )
    if has_role(current_user, "district_admin") or has_role(current_user, "curriculum_lead"):
        pass
    elif has_role(current_user, "school_admin") or has_role(current_user, "viewer"):
        query = query.filter(StaffRole.school_id.in_(school_ids(current_user)))
    else:
        query = query.filter(StaffRole.user_id == current_user.id)
    return query.order_by(StaffRole.role_type, StaffRole.created_at).all()


@router.post("", response_model=RoleOut, status_code=201)
def grant_role(
    payload: RoleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    if not can_grant_role(current_user, payload.model_dump()):
        raise HTTPException(status_code=403, detail="You cannot grant this role or scope.")
    user = db.get(User, payload.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    district_id = next(iter(district_ids(current_user)))
    school = db.get(School, payload.school_id) if payload.school_id else None
    if payload.school_id and not school:
        raise HTTPException(status_code=404, detail="School not found.")
    if school and school.district_id != district_id:
        raise HTTPException(status_code=403, detail="School is outside your district scope.")
    duplicate = (
        db.query(StaffRole)
        .filter(
            StaffRole.user_id == payload.user_id,
            StaffRole.role_type == payload.role_type,
            StaffRole.district_id == district_id,
            StaffRole.school_id == payload.school_id,
        )
        .first()
    )
    if duplicate:
        raise HTTPException(status_code=409, detail="This role grant already exists.")
    role = StaffRole(
        id=f"role_{uuid.uuid4().hex[:10]}",
        created_by=current_user.id,
        user_id=payload.user_id,
        role_type=payload.role_type,
        district_id=district_id,
        school_id=payload.school_id,
    )
    db.add(role)
    write_audit(
        db,
        actor=current_user,
        action="role.granted",
        resource_type="staff_role",
        resource_id=role.id,
        resource_name=f"{user.name}: {role.role_type}",
        school_id=role.school_id,
        after={
            "user_id": payload.user_id,
            "role_type": payload.role_type,
            "district_id": district_id,
            "school_id": payload.school_id,
        },
    )
    db.commit()
    return (
        db.query(StaffRole)
        .options(joinedload(StaffRole.user), joinedload(StaffRole.school))
        .filter(StaffRole.id == role.id)
        .one()
    )


@router.delete("/{role_id}", status_code=204)
def revoke_role(
    role_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    role = db.get(StaffRole, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found.")
    scope = {
        "role_type": role.role_type,
        "district_id": role.district_id,
        "school_id": role.school_id,
    }
    if not can_grant_role(current_user, scope):
        raise HTTPException(status_code=403, detail="You cannot revoke this role.")
    if role.user_id == current_user.id and role.role_type == "district_admin":
        raise HTTPException(status_code=400, detail="You cannot revoke your active admin role.")
    user = db.get(User, role.user_id)
    write_audit(
        db,
        actor=current_user,
        action="role.revoked",
        resource_type="staff_role",
        resource_id=role.id,
        resource_name=f"{user.name}: {role.role_type}",
        school_id=role.school_id,
        before=scope,
    )
    db.delete(role)
    db.commit()
