#  FAST API ENDPOINTS FOR INCIDENTS
from fastapi import APIRouter, status, Query, HTTPException
from uuid import UUID

# imported the pydantic models for the request and response schemas
from signalops.schemas.incident import (
    IncidentCreate,
    IncidentResponse,
    IncidentListResponse,
    Severity,
    IncidentStatus,
    Environment,
    IncidentSortField,
    SortOrder,
    IncidentUpdate,
)

# imported the service function that handles the business logic for creating an incident
from signalops.services.incident_service import (
    create_incident as create_incident_service,
    list_incidents as list_incidents_service,
    get_incident as get_incident_service,

    update_incident as update_incident_service,
    InvalidStatusTransition,
)



router = APIRouter()


# POST operation
@router.post(
    "",
    response_model=IncidentResponse,
    status_code=201,
)
def create_incident(payload: IncidentCreate):  #payload is a request body. FastAPI reads JSON from the HTTP request body and validates it using Pydantic.
    incident = create_incident_service(payload)
    return incident


# GET operation - List incidents
@router.get(
    "",
    response_model=IncidentListResponse,
)
def get_incidents(
    # These are query parameters, not a JSON request body.
    severity: Severity | None = None,
    status: IncidentStatus | None = None,
    service: str | None = None,
    environment: Environment | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    sort_by: IncidentSortField = Query(
        default=IncidentSortField.CREATED_AT
    ),
    order: SortOrder = Query(default=SortOrder.DESC),
):

    incidents = list_incidents_service(
        severity=severity,
        status=status,
        service=service,
        environment=environment,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        order=order,
    )

    return incidents

#  GET operation - Get a single incident by ID
@router.get(
    "/{incident_id}",
    response_model=IncidentResponse,
)
def get_incident(incident_id: UUID):

    incident = get_incident_service(incident_id)

    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found.",
        )

    return incident


# PATCH operation 

@router.patch(
    "/{incident_id}",
    response_model=IncidentResponse,
)
def patch_incident(
    incident_id: UUID,
    payload: IncidentUpdate,
):

    try:
        incident = update_incident_service(
            incident_id,
            payload,
        )

    except InvalidStatusTransition as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found.",
        )

    return incident

