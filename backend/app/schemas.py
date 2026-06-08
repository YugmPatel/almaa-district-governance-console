from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator


RoleType = Literal[
    "district_admin", "school_admin", "curriculum_lead", "teacher", "viewer"
]
SchoolStatus = Literal["active", "inactive"]
TermStatus = Literal["planned", "active", "archived"]


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class DistrictOut(ORMModel):
    id: str
    name: str
    state: str


class SchoolCreate(BaseModel):
    name: str = Field(min_length=2)
    school_code: str = Field(min_length=2)
    address: str | None = None
    status: SchoolStatus = "active"


class SchoolUpdate(BaseModel):
    name: str | None = None
    address: str | None = None
    status: SchoolStatus | None = None


class SchoolOut(ORMModel):
    id: str
    district_id: str
    name: str
    school_code: str
    address: str | None
    status: str
    created_at: datetime


class TermCreate(BaseModel):
    name: str = Field(min_length=2)
    start_date: date
    end_date: date
    status: TermStatus = "planned"

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date")
        return self


class TermUpdate(BaseModel):
    name: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    status: TermStatus | None = None


class TermOut(ORMModel):
    id: str
    district_id: str
    name: str
    start_date: date
    end_date: date
    status: str
    created_at: datetime


class UserOut(ORMModel):
    id: str
    name: str
    email: EmailStr
    title: str


class UserCreate(BaseModel):
    first_name: str = Field(min_length=1)
    last_name: str = Field(min_length=1)
    email: EmailStr
    role_type: RoleType | None = None
    school_id: str | None = None

    @field_validator("first_name", "last_name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("name is required")
        return value

    @model_validator(mode="after")
    def validate_initial_role_scope(self):
        if not self.role_type:
            if self.school_id:
                raise ValueError("school_id requires role_type")
            return self
        school_scoped = self.role_type in {"school_admin", "viewer"}
        if school_scoped and not self.school_id:
            raise ValueError(f"{self.role_type} requires school_id")
        if not school_scoped and self.school_id:
            raise ValueError(f"{self.role_type} does not accept school_id")
        return self


class RoleBrief(ORMModel):
    id: str
    role_type: str
    district_id: str | None
    school_id: str | None


class CurrentUserOut(UserOut):
    roles: list[RoleBrief]


class RoleCreate(BaseModel):
    user_id: str
    role_type: RoleType
    district_id: str | None = None
    school_id: str | None = None

    @model_validator(mode="after")
    def validate_scope(self):
        school_scoped = self.role_type in {"school_admin", "viewer"}
        if school_scoped and not self.school_id:
            raise ValueError(f"{self.role_type} requires school_id")
        if not school_scoped and self.school_id:
            raise ValueError(f"{self.role_type} does not accept school_id")
        return self


class RoleOut(ORMModel):
    id: str
    user_id: str
    role_type: str
    district_id: str | None
    school_id: str | None
    created_by: str
    created_at: datetime
    user: UserOut
    school: SchoolOut | None


class ClassAssign(BaseModel):
    school_id: str
    term_id: str


class ClassCreate(BaseModel):
    name: str = Field(min_length=1)
    subject: str = Field(min_length=1)
    grade_level: str = Field(min_length=1)
    teacher_id: str | None = None
    school_id: str | None = None
    term_id: str | None = None

    @field_validator("name", "subject", "grade_level")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("field is required")
        return value


class ClassTransfer(BaseModel):
    new_teacher_id: str
    new_school_id: str | None = None
    new_term_id: str | None = None
    reason: str = Field(min_length=3)


class ClassOut(ORMModel):
    id: str
    district_id: str
    school_id: str | None
    term_id: str | None
    name: str
    subject: str
    grade_level: str
    teacher_id: str | None
    status: str
    school: SchoolOut | None
    term: TermOut | None
    teacher: UserOut | None


class AuditOut(BaseModel):
    id: str
    district_id: str
    school_id: str | None
    actor_user_id: str
    actor_name: str
    action: str
    resource_type: str
    resource_id: str
    resource_name: str
    before_value: Any | None
    after_value: Any | None
    metadata: Any | None
    created_at: datetime


class DashboardSummary(BaseModel):
    total_schools: int
    active_terms: int
    total_classes: int
    total_users: int
    recent_audit_events: list[AuditOut]


class VerificationItem(BaseModel):
    id: str
    description: str
    status: Literal["PASS", "FAIL"]
    evidence: str
