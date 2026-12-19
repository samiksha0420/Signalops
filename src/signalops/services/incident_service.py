# This will store all the business logic like the database interactions, etc. for the incident service.

from datetime import datetime, timezone
from uuid import uuid4, UUID

from signalops.schemas.incident import (
    IncidentCreate,
    IncidentResponse,
    IncidentStatus,
)

from datetime import datetime, timezone
from signalops.schemas.incident import IncidentUpdate

# Temporary in-memory storage
_incidents: dict[UUID, IncidentResponse] = {}


def create_incident(payload: IncidentCreate) -> IncidentResponse:

    # Generate the current UTC time
    now = datetime.now(timezone.utc)

    # Build the incident response object
    # like in the pydantic we declared the datatypes so here we get the actual thing that need to be declared like the current time and all with the respected methods
    incident = IncidentResponse(
        id=uuid4(),
        **payload.model_dump(),
        # the payload.model_dump() will return a dictionary of the fields and values of the IncidentCreate model, which we can then unpack into the IncidentResponse constructor.
        status=IncidentStatus.OPEN,
        created_at=now,
        updated_at=now,
        last_resolved_at=None,
    )

    # Store the incident temporarily
    _incidents[incident.id] = incident

    return incident

# Notice that the service doesn't know anything about HTTP status codes or FastAPI routes.



# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# GET List of all the incidents
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------


from signalops.schemas.incident import (
    IncidentListResponse,
    IncidentSummary,
    IncidentSortField,
    SortOrder,
    Severity,
    IncidentStatus,
    Environment,
)


def list_incidents(
    severity: Severity | None = None,
    status: IncidentStatus | None = None,
    service: str | None = None,
    environment: Environment | None = None,
    page: int = 1,
    page_size: int = 20,
    sort_by: IncidentSortField = IncidentSortField.CREATED_AT,
    order: SortOrder = SortOrder.DESC,
) -> IncidentListResponse:

    # Get all incidents from temporary storage
    incidents = list(_incidents.values())

    # Apply filters
    if severity is not None:
        incidents = [
            incident for incident in incidents
            if incident.severity == severity
        ]

    if status is not None:
        incidents = [
            incident for incident in incidents
            if incident.status == status
        ]

    if service is not None:
        incidents = [
            incident for incident in incidents
            if incident.service == service
        ]

    if environment is not None:
        incidents = [
            incident for incident in incidents
            if incident.environment == environment
        ]

    # Calculate total after filtering, before pagination
    total = len(incidents)

    # Sort incidents
    if sort_by == IncidentSortField.SEVERITY:
        severity_rank = {
            Severity.CRITICAL: 4,
            Severity.HIGH: 3,
            Severity.MEDIUM: 2,
            Severity.LOW: 1,
        }

        incidents.sort(
            key=lambda incident: severity_rank[incident.severity],
            reverse=(order == SortOrder.DESC),
        )
    else:
        incidents.sort(
            key=lambda incident: getattr(incident, sort_by.value),
            reverse=(order == SortOrder.DESC),
        )

    # Calculate pagination
    start = (page - 1) * page_size
    end = start + page_size

    paginated_incidents = incidents[start:end]

    # Convert full incidents into summary objects
    items = [
        IncidentSummary(
            id=incident.id,
            title=incident.title,
            severity=incident.severity,
            service=incident.service,
            environment=incident.environment,
            status=incident.status,
            created_at=incident.created_at,
        )
        for incident in paginated_incidents
    ]

    total_pages = (total + page_size - 1) // page_size

    return IncidentListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# GET a single incidents
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

def get_incident(incident_id: UUID) -> IncidentResponse | None:

    incident = _incidents.get(incident_id)

    return incident


# -------------------------
# PATCH update the incident 
# -------------------------
class InvalidStatusTransition(Exception):
    pass

ALLOWED_TRANSITIONS = {
    IncidentStatus.OPEN: {
        IncidentStatus.INVESTIGATING,
    },
    IncidentStatus.INVESTIGATING: {
        IncidentStatus.RESOLVED,
    },
    IncidentStatus.RESOLVED: {
        IncidentStatus.CLOSED,
        IncidentStatus.INVESTIGATING,
    },
    IncidentStatus.CLOSED: set(),
}


def update_incident(
    incident_id: UUID,
    payload: IncidentUpdate,
) -> IncidentResponse | None:

    # Find the existing incident
    incident = _incidents.get(incident_id)

    if incident is None:
        return None

    # Get only the fields supplied by the client
    changes = payload.model_dump(exclude_unset=True)

    now = datetime.now(timezone.utc)

    # Validate a requested status transition
    if "status" in changes:

        new_status = changes["status"]

        if new_status != incident.status:
            allowed = ALLOWED_TRANSITIONS[incident.status]

            if new_status not in allowed:
                raise InvalidStatusTransition(
                    f"Cannot change status from "
                    f"{incident.status.value} to {new_status.value}."
                )

            # Record the most recent resolution time
            if new_status == IncidentStatus.RESOLVED:
                changes["last_resolved_at"] = now

    # Keep only fields whose values actually changed
    actual_changes = {
        key: value
        for key, value in changes.items()
        if getattr(incident, key) != value
    }

    # Do not update updated_at for a no-op PATCH
    if not actual_changes:
        return incident

    # Update the modification timestamp
    actual_changes["updated_at"] = now

    # Build a new validated response object
    updated_data = incident.model_dump()
    updated_data.update(actual_changes)

    updated_incident = IncidentResponse(**updated_data)

    # Replace the old incident in storage
    _incidents[incident_id] = updated_incident

    return updated_incident
ALLOWED_TRANSITIONS = {
    IncidentStatus.OPEN: {
        IncidentStatus.INVESTIGATING,
    },
    IncidentStatus.INVESTIGATING: {
        IncidentStatus.RESOLVED,
    },
    IncidentStatus.RESOLVED: {
        IncidentStatus.CLOSED,
        IncidentStatus.INVESTIGATING,
    },
    IncidentStatus.CLOSED: set(),
}


def update_incident(
    incident_id: UUID,
    payload: IncidentUpdate,
) -> IncidentResponse | None:

    # Find the existing incident
    incident = _incidents.get(incident_id)

    if incident is None:
        return None

    # Get only the fields supplied by the client
    changes = payload.model_dump(exclude_unset=True)

    now = datetime.now(timezone.utc)

    # Validate a requested status transition
    if "status" in changes:

        new_status = changes["status"]

        if new_status != incident.status:
            allowed = ALLOWED_TRANSITIONS[incident.status]

            if new_status not in allowed:
                raise InvalidStatusTransition(
                    f"Cannot change status from "
                    f"{incident.status.value} to {new_status.value}."
                )

            # Record the most recent resolution time
            if new_status == IncidentStatus.RESOLVED:
                changes["last_resolved_at"] = now

    # Keep only fields whose values actually changed
    actual_changes = {
        key: value
        for key, value in changes.items()
        if getattr(incident, key) != value
    }

    # Do not update updated_at for a no-op PATCH
    if not actual_changes:
        return incident

    # Update the modification timestamp
    actual_changes["updated_at"] = now

    # Build a new validated response object
    updated_data = incident.model_dump()
    updated_data.update(actual_changes)

    updated_incident = IncidentResponse(**updated_data)

    # Replace the old incident in storage
    _incidents[incident_id] = updated_incident

    return updated_incident
