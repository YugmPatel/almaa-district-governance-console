from datetime import date

from sqlalchemy.orm import Session

from .database import Base, SessionLocal, engine
from .models import AcademicTerm, AuditEvent, ClassRoom, District, School, StaffRole, User


def add_baseline_data(db: Session) -> None:
    district = District(
        id="district_redwood",
        name="Redwood Unified School District",
        state="California",
    )
    schools = [
        School(
            id="school_northview",
            district_id=district.id,
            name="Northview High School",
            school_code="NVHS",
            address="1450 Redwood Avenue",
            status="active",
        ),
        School(
            id="school_cedar",
            district_id=district.id,
            name="Cedar Valley Middle School",
            school_code="CVMS",
            address="820 Cedar Lane",
            status="active",
        ),
        School(
            id="school_silver_oak",
            district_id=district.id,
            name="Silver Oak University",
            school_code="SOU",
            address="2400 Silver Oak Drive",
            status="active",
        ),
    ]
    terms = [
        AcademicTerm(
            id="term_spring_2026",
            district_id=district.id,
            name="Spring 2026",
            start_date=date(2026, 1, 12),
            end_date=date(2026, 5, 29),
            status="archived",
        ),
        AcademicTerm(
            id="term_fall_2026",
            district_id=district.id,
            name="Fall 2026",
            start_date=date(2026, 8, 17),
            end_date=date(2026, 12, 18),
            status="active",
        ),
    ]
    users = [
        User(id="user_001", name="Dana Mitchell", email="dana@redwood.edu", title="District Administrator"),
        User(id="user_002", name="Marcus Lee", email="marcus@redwood.edu", title="Principal"),
        User(id="user_003", name="Priya Shah", email="priya@redwood.edu", title="Curriculum Lead"),
        User(id="user_004", name="Elena Garcia", email="elena@redwood.edu", title="Science Teacher"),
        User(id="user_005", name="James Carter", email="james@redwood.edu", title="Science Teacher"),
        User(id="user_006", name="Robin Chen", email="robin@redwood.edu", title="Board Observer"),
    ]
    roles = [
        StaffRole(id="role_001", user_id="user_001", role_type="district_admin", district_id=district.id, school_id=None, created_by="user_001"),
        StaffRole(id="role_002", user_id="user_002", role_type="school_admin", district_id=district.id, school_id="school_northview", created_by="user_001"),
        StaffRole(id="role_003", user_id="user_003", role_type="curriculum_lead", district_id=district.id, school_id=None, created_by="user_001"),
        StaffRole(id="role_004", user_id="user_004", role_type="teacher", district_id=district.id, school_id=None, created_by="user_001"),
        StaffRole(id="role_005", user_id="user_005", role_type="teacher", district_id=district.id, school_id=None, created_by="user_001"),
        StaffRole(id="role_006", user_id="user_006", role_type="viewer", district_id=district.id, school_id="school_northview", created_by="user_001"),
        StaffRole(id="role_007", user_id="user_002", role_type="school_admin", district_id=district.id, school_id="school_silver_oak", created_by="user_001"),
    ]
    classes = [
        ClassRoom(id="class_biology", district_id=district.id, school_id="school_northview", term_id="term_fall_2026", name="Biology Lab 9A", subject="Biology", grade_level="9", teacher_id="user_004", status="active"),
        ClassRoom(id="class_chemistry", district_id=district.id, school_id=None, term_id=None, name="Chemistry Foundations", subject="Chemistry", grade_level="10", teacher_id="user_004", status="active"),
        ClassRoom(id="class_earth", district_id=district.id, school_id="school_cedar", term_id="term_fall_2026", name="Earth Science 7B", subject="Earth Science", grade_level="7", teacher_id="user_005", status="active"),
        ClassRoom(id="class_physics", district_id=district.id, school_id=None, term_id="term_spring_2026", name="Physics Inquiry Lab", subject="Physics", grade_level="11", teacher_id="user_005", status="active"),
    ]
    db.add(district)
    db.add_all(schools + terms + users)
    db.flush()
    db.add_all(roles)
    db.flush()
    db.add_all(classes)
    db.flush()
    events = [
        AuditEvent(id="audit_seed_001", district_id=district.id, school_id="school_northview", actor_user_id="user_001", action="school.created", resource_type="school", resource_id="school_northview", resource_name="Northview High School", before_value=None, after_value='{"school_code":"NVHS"}', event_metadata='{"source":"seed"}'),
        AuditEvent(id="audit_seed_002", district_id=district.id, school_id="school_cedar", actor_user_id="user_001", action="school.created", resource_type="school", resource_id="school_cedar", resource_name="Cedar Valley Middle School", before_value=None, after_value='{"school_code":"CVMS"}', event_metadata='{"source":"seed"}'),
        AuditEvent(id="audit_seed_003", district_id=district.id, school_id=None, actor_user_id="user_001", action="term.created", resource_type="term", resource_id="term_fall_2026", resource_name="Fall 2026", before_value=None, after_value='{"status":"active"}', event_metadata='{"source":"seed"}'),
        AuditEvent(id="audit_seed_004", district_id=district.id, school_id="school_northview", actor_user_id="user_001", action="role.granted", resource_type="staff_role", resource_id="role_002", resource_name="Marcus Lee: school_admin", before_value=None, after_value='{"school_id":"school_northview"}', event_metadata='{"source":"seed"}'),
        AuditEvent(id="audit_seed_005", district_id=district.id, school_id="school_northview", actor_user_id="user_001", action="class.assigned", resource_type="class", resource_id="class_biology", resource_name="Biology Lab 9A", before_value='{"school_id":null,"term_id":null}', after_value='{"school_id":"school_northview","term_id":"term_fall_2026"}', event_metadata='{"source":"seed"}'),
        AuditEvent(id="audit_seed_006", district_id=district.id, school_id="school_silver_oak", actor_user_id="user_001", action="school.created", resource_type="school", resource_id="school_silver_oak", resource_name="Silver Oak University", before_value=None, after_value='{"school_code":"SOU"}', event_metadata='{"source":"seed"}'),
        AuditEvent(id="audit_seed_007", district_id=district.id, school_id="school_silver_oak", actor_user_id="user_001", action="role.granted", resource_type="staff_role", resource_id="role_007", resource_name="Marcus Lee: school_admin", before_value=None, after_value='{"school_id":"school_silver_oak"}', event_metadata='{"source":"seed"}'),
    ]
    db.add_all(events)
    db.commit()


def seed(db: Session) -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    add_baseline_data(db)


def ensure_seeded() -> bool:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.query(District).first() is not None:
            return False
        add_baseline_data(db)
    return True


def main():
    with SessionLocal() as db:
        seed(db)
    print("Seeded Redwood Unified governance data.")


if __name__ == "__main__":
    main()
