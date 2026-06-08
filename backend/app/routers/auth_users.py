import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session, selectinload

from ..audit_service import write_audit
from ..auth import get_current_user_from_header
from ..database import get_db
from ..models import ClassRoom, School, StaffRole, User
from ..permissions import district_ids, has_role, require_district_admin, school_ids
from ..schemas import CurrentUserOut, UserCreate, UserOut


router = APIRouter(prefix="/api", tags=["auth and users"])


@router.get("/me", response_model=CurrentUserOut)
def me(current_user: User = Depends(get_current_user_from_header)):
    return current_user


@router.get("/mock-users", response_model=list[CurrentUserOut])
def mock_users(db: Session = Depends(get_db)):
    return db.query(User).options(selectinload(User.roles)).order_by(User.name).all()


@router.get("/users", response_model=list[UserOut])
def users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    if has_role(current_user, "district_admin") or has_role(current_user, "curriculum_lead"):
        return db.query(User).order_by(User.name).all()
    if has_role(current_user, "school_admin"):
        ids = {
            role.user_id
            for role in db.query(StaffRole)
            .filter(StaffRole.school_id.in_(school_ids(current_user)))
            .all()
        }
        ids.update(
            row.teacher_id
            for row in db.query(ClassRoom)
            .filter(ClassRoom.school_id.in_(school_ids(current_user)))
            .all()
        )
        return db.query(User).filter(User.id.in_(ids)).order_by(User.name).all()
    return [current_user]


@router.post("/users", response_model=UserOut, status_code=201)
def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    require_district_admin(current_user)
    email = str(payload.email).lower()
    if db.query(User).filter(func.lower(User.email) == email).first():
        raise HTTPException(status_code=409, detail="Email already belongs to a staff member.")
    district_id = next(iter(district_ids(current_user)))
    school = db.get(School, payload.school_id) if payload.school_id else None
    if payload.school_id and not school:
        raise HTTPException(status_code=404, detail="School not found.")
    if school and school.district_id != district_id:
        raise HTTPException(status_code=403, detail="School is outside your district scope.")
    user = User(
        id=f"user_{uuid.uuid4().hex[:10]}",
        name=f"{payload.first_name} {payload.last_name}",
        email=email,
        title="Staff Member",
    )
    db.add(user)
    write_audit(
        db,
        actor=current_user,
        action="user.created",
        resource_type="user",
        resource_id=user.id,
        resource_name=user.name,
        after={"name": user.name, "email": user.email},
        metadata={"reason": "Created staff member"},
    )
    if payload.role_type:
        role = StaffRole(
            id=f"role_{uuid.uuid4().hex[:10]}",
            user_id=user.id,
            role_type=payload.role_type,
            district_id=district_id,
            school_id=payload.school_id,
            created_by=current_user.id,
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
                "user_id": user.id,
                "role_type": role.role_type,
                "district_id": district_id,
                "school_id": role.school_id,
            },
        )
    db.commit()
    db.refresh(user)
    return user


@router.get("/users/teachers", response_model=list[UserOut])
def teachers(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    query = (
        db.query(User)
        .join(StaffRole, StaffRole.user_id == User.id)
        .filter(StaffRole.role_type == "teacher")
    )
    if has_role(current_user, "district_admin") or has_role(current_user, "curriculum_lead"):
        return query.order_by(User.name).all()
    if has_role(current_user, "school_admin"):
        teacher_ids = {
            row.teacher_id
            for row in db.query(ClassRoom)
            .filter(ClassRoom.school_id.in_(school_ids(current_user)))
            .all()
        }
        return query.filter(User.id.in_(teacher_ids)).order_by(User.name).all()
    return query.filter(User.id == current_user.id).all()
