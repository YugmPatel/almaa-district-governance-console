import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from ..audit_service import write_audit
from ..auth import get_current_user_from_header
from ..database import get_db
from ..models import AcademicTerm, ClassRoom, School, StaffRole, User
from ..permissions import can_transfer_class, district_ids, has_role, require_district_admin, school_ids
from ..schemas import ClassAssign, ClassCreate, ClassOut, ClassTransfer


router = APIRouter(prefix="/api/classes", tags=["classes"])


def class_query(db: Session):
    return db.query(ClassRoom).options(
        joinedload(ClassRoom.school),
        joinedload(ClassRoom.term),
        joinedload(ClassRoom.teacher),
    )


@router.get("", response_model=list[ClassOut])
def list_classes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    query = class_query(db)
    if has_role(current_user, "district_admin") or has_role(current_user, "curriculum_lead"):
        pass
    elif has_role(current_user, "school_admin") or has_role(current_user, "viewer"):
        scoped = school_ids(current_user)
        if scoped:
            query = query.filter(ClassRoom.school_id.in_(scoped))
        else:
            query = query.filter(ClassRoom.teacher_id == current_user.id)
    else:
        query = query.filter(ClassRoom.teacher_id == current_user.id)
    return query.order_by(ClassRoom.name).all()


@router.post("", response_model=ClassOut, status_code=201)
def create_class(
    payload: ClassCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    require_district_admin(current_user)
    district_id = next(iter(district_ids(current_user)))
    teacher = db.get(User, payload.teacher_id) if payload.teacher_id else None
    school = db.get(School, payload.school_id) if payload.school_id else None
    term = db.get(AcademicTerm, payload.term_id) if payload.term_id else None
    if payload.teacher_id and not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found.")
    if teacher and not db.query(StaffRole).filter(
        StaffRole.user_id == teacher.id,
        StaffRole.role_type == "teacher",
        StaffRole.district_id == district_id,
    ).first():
        raise HTTPException(status_code=400, detail="Selected owner must have a teacher role.")
    if payload.school_id and not school:
        raise HTTPException(status_code=404, detail="School not found.")
    if payload.term_id and not term:
        raise HTTPException(status_code=404, detail="Academic term not found.")
    if school and school.district_id != district_id:
        raise HTTPException(status_code=403, detail="School is outside your district scope.")
    if term and term.district_id != district_id:
        raise HTTPException(status_code=403, detail="Academic term is outside your district scope.")
    classroom = ClassRoom(
        id=f"class_{uuid.uuid4().hex[:10]}",
        district_id=district_id,
        status="active",
        **payload.model_dump(),
    )
    db.add(classroom)
    write_audit(
        db,
        actor=current_user,
        action="class.created",
        resource_type="class",
        resource_id=classroom.id,
        resource_name=classroom.name,
        school_id=classroom.school_id,
        after=payload.model_dump(),
    )
    db.commit()
    return class_query(db).filter(ClassRoom.id == classroom.id).one()


@router.patch("/{class_id}/assign", response_model=ClassOut)
def assign_class(
    class_id: str,
    payload: ClassAssign,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    if not has_role(current_user, "district_admin"):
        raise HTTPException(status_code=403, detail="Only District Admins can assign classes.")
    classroom = db.get(ClassRoom, class_id)
    school = db.get(School, payload.school_id)
    term = db.get(AcademicTerm, payload.term_id)
    if not classroom:
        raise HTTPException(status_code=404, detail="Class not found.")
    if not school or not term:
        raise HTTPException(status_code=404, detail="School or term not found.")
    before = {"school_id": classroom.school_id, "term_id": classroom.term_id}
    classroom.school_id = school.id
    classroom.term_id = term.id
    write_audit(
        db,
        actor=current_user,
        action="class.assigned",
        resource_type="class",
        resource_id=classroom.id,
        resource_name=classroom.name,
        school_id=school.id,
        before=before,
        after={"school_id": school.id, "term_id": term.id},
    )
    db.commit()
    return class_query(db).filter(ClassRoom.id == class_id).one()


@router.patch("/{class_id}/transfer", response_model=ClassOut)
def transfer_class(
    class_id: str,
    payload: ClassTransfer,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    if not can_transfer_class(current_user, class_id, db):
        raise HTTPException(status_code=403, detail="You cannot transfer this class.")
    classroom = db.get(ClassRoom, class_id)
    teacher = db.get(User, payload.new_teacher_id)
    teacher_role = (
        db.query(StaffRole)
        .filter(
            StaffRole.user_id == payload.new_teacher_id,
            StaffRole.role_type == "teacher",
        )
        .first()
    )
    if not teacher or not teacher_role:
        raise HTTPException(status_code=400, detail="New owner must have a teacher role.")
    school_id = payload.new_school_id or classroom.school_id
    term_id = payload.new_term_id or classroom.term_id
    if payload.new_school_id and not db.get(School, payload.new_school_id):
        raise HTTPException(status_code=404, detail="New school not found.")
    if payload.new_term_id and not db.get(AcademicTerm, payload.new_term_id):
        raise HTTPException(status_code=404, detail="New term not found.")
    before = {
        "teacher_id": classroom.teacher_id,
        "school_id": classroom.school_id,
        "term_id": classroom.term_id,
    }
    classroom.teacher_id = teacher.id
    classroom.school_id = school_id
    classroom.term_id = term_id
    after = {
        "teacher_id": classroom.teacher_id,
        "school_id": classroom.school_id,
        "term_id": classroom.term_id,
    }
    write_audit(
        db,
        actor=current_user,
        action="class.transferred",
        resource_type="class",
        resource_id=classroom.id,
        resource_name=classroom.name,
        school_id=school_id,
        before=before,
        after=after,
        metadata={"reason": payload.reason},
    )
    db.commit()
    return class_query(db).filter(ClassRoom.id == class_id).one()
