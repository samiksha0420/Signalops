# PYDANTIC SCHEMA FOR INCIDENTS

from enum import Enum
from uuid import UUID
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    AwareDatetime,
    field_validator,
)
from pydantic import model_validator

# -------------------------
# Enums
# -------------------------

class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class IncidentStatus(str, Enum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"
    CLOSED = "closed"


class Environment(str, Enum):
    PRODUCTION = "production"
    STAGING = "staging"
    DEVELOPMENT = "development"



class SortOrder(str, Enum):
    ASC = "asc"
    DESC = "desc"


class IncidentSortField(str, Enum):
    CREATED_AT = "created_at"
    UPDATED_AT = "updated_at"
    SEVERITY = "severity"


# -------------------------
# Base schema 
# extra="forbid" rejects fields that aren't part of IncidentCreate.
# so the request body will check with the schema and reject any extra fields.
# -------------------------

class IncidentSchema(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )


# -------------------------
# Request schema
# -------------------------

class IncidentCreate(IncidentSchema):
    title: str = Field(min_length=3, max_length=160)

    description: str | None = Field(
        default=None,
        max_length=5000,
    )

    severity: Severity

    service: str = Field(min_length=2, max_length=100)

    environment: Environment

    @field_validator("description")
    @classmethod
    def description_must_not_be_blank(cls, value):
        if value is not None and not value.strip():
            raise ValueError("Description cannot be blank.")

        return value


# -------------------------
# Response schema
# -------------------------

class IncidentResponse(BaseModel):
    id: UUID
    title: str
    description: str | None
    severity: Severity
    service: str
    environment: Environment
    status: IncidentStatus

    created_at: AwareDatetime
    updated_at: AwareDatetime
    last_resolved_at: AwareDatetime | None



# -------------------------
# GET List of incidents schema
# -------------------------


class IncidentSummary(BaseModel):
    id: UUID
    title: str
    severity: Severity
    service: str
    environment: Environment
    status: IncidentStatus
    created_at: AwareDatetime


class IncidentListResponse(BaseModel):
    items: list[IncidentSummary]
    total: int = Field(ge=0)
    page: int = Field(ge=1)
    page_size: int = Field(ge=1)
    total_pages: int = Field(ge=0)

# -------------------------
# PATCH update the incident schema
# -------------------------


class IncidentUpdate(IncidentSchema):

    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=160,
    )

    description: str | None = Field(
        default=None,
        max_length=5000,
    )

    severity: Severity | None = None

    service: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    environment: Environment | None = None

    status: IncidentStatus | None = None

    @model_validator(mode="before")
    @classmethod
    def validate_update_fields(cls, data):

        if not isinstance(data, dict):
            return data

        if not data:
            raise ValueError("At least one field must be provided.")

        # These fields cannot explicitly be set to null.
        non_nullable_fields = {
            "title",
            "severity",
            "service",
            "environment",
            "status",
        }

        for field in non_nullable_fields:
            if field in data and data[field] is None:
                raise ValueError(f"{field} cannot be null.")

        return data

    @field_validator("description")
    @classmethod
    def description_must_not_be_blank(cls, value):
        if value is not None and not value.strip():
            raise ValueError("Description cannot be blank.")

        return value
