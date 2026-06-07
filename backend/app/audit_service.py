import json
import uuid
from typing import Any

from sqlalchemy.orm import Session

from .models import AuditEvent, User


def write_audit(
    db: Session,
    *,
    actor: User,
    action: str,
    resource_type: str,
    resource_id: str,
    resource_name: str,
    school_id: str | None = None,
    before: Any | None = None,
    after: Any | None = None,
    metadata: Any | None = None,
) -> AuditEvent:
    district_id = next(
        (role.district_id for role in actor.roles if role.district_id),
        "district_redwood",
    )
    event = AuditEvent(
        id=f"audit_{uuid.uuid4().hex[:12]}",
        district_id=district_id,
        school_id=school_id,
        actor_user_id=actor.id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        resource_name=resource_name,
        before_value=json.dumps(before) if before is not None else None,
        after_value=json.dumps(after) if after is not None else None,
        event_metadata=json.dumps(metadata) if metadata is not None else None,
    )
    db.add(event)
    return event

