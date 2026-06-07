import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..audit_service import write_audit
from ..auth import get_current_user_from_header
from ..database import get_db
from ..models import ClassRoom, School, User
from ..permissions import can_manage_school, can_view_school, has_role, require_district_admin, school_ids
from ..schemas import SchoolCreate, SchoolOut, SchoolUpdate


router = APIRouter(prefix="/api/schools", tags=["schools"])


@router.get("", response_model=list[SchoolOut])
def list_schools(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    query = db.query(School)
    if has_role(current_user, "district_admin") or has_role(current_user, "curriculum_lead"):
        return query.order_by(School.name).all()
    allowed = school_ids(current_user)
    if has_role(current_user, "teacher"):
        allowed.update(
            value[0]
            for value in db.query(ClassRoom.school_id)
            .filter(
                ClassRoom.teacher_id == current_user.id,
                ClassRoom.school_id.is_not(None),
            )
            .all()
        )
    return query.filter(School.id.in_(allowed)).order_by(School.name).all()


@router.post("", response_model=SchoolOut, status_code=201)
def create_school(
    payload: SchoolCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    require_district_admin(current_user)
    district_id = next(role.district_id for role in current_user.roles if role.district_id)
    if db.query(School).filter(School.school_code == payload.school_code).first():
        raise HTTPException(status_code=409, detail="School code already exists.")
    school = School(
        id=f"school_{uuid.uuid4().hex[:10]}",
        district_id=district_id,
        **payload.model_dump(),
    )
    db.add(school)
    write_audit(
        db,
        actor=current_user,
        action="school.created",
        resource_type="school",
        resource_id=school.id,
        resource_name=school.name,
        school_id=school.id,
        after=payload.model_dump(),
    )
    db.commit()
    db.refresh(school)
    return school


@router.get("/{school_id}", response_model=SchoolOut)
def get_school(
    school_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    school = db.get(School, school_id)
    if not school:
        raise HTTPException(status_code=404, detail="School not found.")
    if not can_view_school(current_user, school_id, db):
        raise HTTPException(status_code=403, detail="School is outside your assigned scope.")
    return school


@router.patch("/{school_id}", response_model=SchoolOut)
def update_school(
    school_id: str,
    payload: SchoolUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    school = db.get(School, school_id)
    if not school:
        raise HTTPException(status_code=404, detail="School not found.")
    if not can_manage_school(current_user, school_id):
        raise HTTPException(status_code=403, detail="You cannot manage this school.")
    before = {key: getattr(school, key) for key in payload.model_dump(exclude_none=True)}
    for key, value in payload.model_dump(exclude_none=True).items():
        setattr(school, key, value)
    write_audit(
        db,
        actor=current_user,
        action="school.updated",
        resource_type="school",
        resource_id=school.id,
        resource_name=school.name,
        school_id=school.id,
        before=before,
        after=payload.model_dump(exclude_none=True),
    )
    db.commit()
    db.refresh(school)
    return school

