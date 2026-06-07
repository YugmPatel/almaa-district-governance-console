from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from ..auth import get_current_user_from_header
from ..database import get_db
from ..models import AuditEvent, ClassRoom, User
from ..permissions import has_role, school_ids
from ..schemas import AuditOut
from ..serializers import audit_out


router = APIRouter(prefix="/api/audit-events", tags=["audit"])


@router.get("", response_model=list[AuditOut])
def list_audit_events(
    action: str | None = None,
    actor: str | None = None,
    resource_type: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_header),
):
    query = db.query(AuditEvent).options(joinedload(AuditEvent.actor))
    if has_role(current_user, "district_admin") or has_role(current_user, "curriculum_lead"):
        pass
    elif has_role(current_user, "school_admin") or has_role(current_user, "viewer"):
        scoped = school_ids(current_user)
        if scoped:
            query = query.filter(AuditEvent.school_id.in_(scoped))
        else:
            query = query.filter(AuditEvent.actor_user_id == current_user.id)
    else:
        class_ids = {
            value[0]
            for value in db.query(ClassRoom.id)
            .filter(ClassRoom.teacher_id == current_user.id)
            .all()
        }
        query = query.filter(
            AuditEvent.resource_type == "class",
            AuditEvent.resource_id.in_(class_ids),
        )
    if action:
        query = query.filter(AuditEvent.action == action)
    if actor:
        query = query.filter(AuditEvent.actor_user_id == actor)
    if resource_type:
        query = query.filter(AuditEvent.resource_type == resource_type)
    events = query.order_by(AuditEvent.created_at.desc()).limit(200).all()
    return [audit_out(event) for event in events]

