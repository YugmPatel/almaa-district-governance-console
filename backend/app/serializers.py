import json

from .models import AuditEvent
from .schemas import AuditOut


def parse_json(value: str | None):
    if value is None:
        return None
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return value


def audit_out(event: AuditEvent) -> AuditOut:
    return AuditOut(
        id=event.id,
        district_id=event.district_id,
        school_id=event.school_id,
        actor_user_id=event.actor_user_id,
        actor_name=event.actor.name,
        action=event.action,
        resource_type=event.resource_type,
        resource_id=event.resource_id,
        resource_name=event.resource_name,
        before_value=parse_json(event.before_value),
        after_value=parse_json(event.after_value),
        metadata=parse_json(event.event_metadata),
        created_at=event.created_at,
    )

