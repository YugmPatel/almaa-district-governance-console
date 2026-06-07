from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, selectinload

from ..auth import get_current_user_from_header
from ..database import get_db
from ..models import ClassRoom, StaffRole, User
from ..permissions import has_role, school_ids
from ..schemas import CurrentUserOut, UserOut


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

