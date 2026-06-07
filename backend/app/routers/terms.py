import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..audit_service import write_audit
from ..auth import get_current_user_from_header
from ..database import get_db
from ..models import AcademicTerm, ClassRoom, User
from ..permissions import has_role, require_district_admin
from ..schemas import TermCreate, TermOut, TermUpdate


router = APIRouter(prefix="/api/terms", tags=["terms"])


@router.get("", response_model=list[TermOut])
def list_terms(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    query = db.query(AcademicTerm)
    if has_role(current_user, "teacher"):
        term_ids = {
            value[0]
            for value in db.query(ClassRoom.term_id)
            .filter(
                ClassRoom.teacher_id == current_user.id,
                ClassRoom.term_id.is_not(None),
            )
            .all()
        }
        query = query.filter(AcademicTerm.id.in_(term_ids))
    return query.order_by(AcademicTerm.start_date.desc()).all()


@router.post("", response_model=TermOut, status_code=201)
def create_term(
    payload: TermCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    require_district_admin(current_user)
    district_id = next(role.district_id for role in current_user.roles if role.district_id)
    term = AcademicTerm(
        id=f"term_{uuid.uuid4().hex[:10]}",
        district_id=district_id,
        **payload.model_dump(),
    )
    db.add(term)
    write_audit(
        db,
        actor=current_user,
        action="term.created",
        resource_type="term",
        resource_id=term.id,
        resource_name=term.name,
        after=payload.model_dump(mode="json"),
    )
    db.commit()
    db.refresh(term)
    return term


@router.patch("/{term_id}", response_model=TermOut)
def update_term(
    term_id: str,
    payload: TermUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    require_district_admin(current_user)
    term = db.get(AcademicTerm, term_id)
    if not term:
        raise HTTPException(status_code=404, detail="Term not found.")
    values = payload.model_dump(exclude_none=True)
    before = {key: str(getattr(term, key)) for key in values}
    for key, value in values.items():
        setattr(term, key, value)
    write_audit(
        db,
        actor=current_user,
        action="term.updated",
        resource_type="term",
        resource_id=term.id,
        resource_name=term.name,
        before=before,
        after={key: str(value) for key, value in values.items()},
    )
    db.commit()
    db.refresh(term)
    return term

