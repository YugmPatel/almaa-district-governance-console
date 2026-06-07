from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from ..auth import get_current_user_from_header
from ..database import get_db
from ..models import AcademicTerm, AuditEvent, ClassRoom, School, StaffRole, User
from ..permissions import has_role, school_ids
from ..schemas import DashboardSummary
from ..serializers import audit_out


router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    schools_query = db.query(School)
    classes_query = db.query(ClassRoom)
    users_query = db.query(User)
    audit_query = db.query(AuditEvent).options(joinedload(AuditEvent.actor))

    if has_role(current_user, "district_admin") or has_role(current_user, "curriculum_lead"):
        pass
    elif has_role(current_user, "school_admin") or has_role(current_user, "viewer"):
        scoped = school_ids(current_user)
        schools_query = schools_query.filter(School.id.in_(scoped))
        classes_query = classes_query.filter(ClassRoom.school_id.in_(scoped))
        audit_query = audit_query.filter(AuditEvent.school_id.in_(scoped))
        user_ids = {
            role.user_id
            for role in db.query(StaffRole).filter(StaffRole.school_id.in_(scoped)).all()
        }
        user_ids.update(row.teacher_id for row in classes_query.all())
        users_query = users_query.filter(User.id.in_(user_ids))
    else:
        classes_query = classes_query.filter(ClassRoom.teacher_id == current_user.id)
        school_scope = {
            row.school_id for row in classes_query.all() if row.school_id is not None
        }
        class_scope = {row.id for row in classes_query.all()}
        schools_query = schools_query.filter(School.id.in_(school_scope))
        users_query = users_query.filter(User.id == current_user.id)
        audit_query = audit_query.filter(
            AuditEvent.resource_type == "class",
            AuditEvent.resource_id.in_(class_scope),
        )

    term_ids = {row.term_id for row in classes_query.all() if row.term_id}
    if has_role(current_user, "district_admin") or has_role(current_user, "curriculum_lead"):
        active_terms = db.query(AcademicTerm).filter(AcademicTerm.status == "active").count()
    else:
        active_terms = (
            db.query(AcademicTerm)
            .filter(AcademicTerm.id.in_(term_ids), AcademicTerm.status == "active")
            .count()
        )
    events = audit_query.order_by(AuditEvent.created_at.desc()).limit(5).all()
    return DashboardSummary(
        total_schools=schools_query.count(),
        active_terms=active_terms,
        total_classes=classes_query.count(),
        total_users=users_query.count(),
        recent_audit_events=[audit_out(event) for event in events],
    )

