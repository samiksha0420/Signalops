
# SignalOps — Incident API

Base URL: `/api/v1`

## 1. Create Incident

**Method:** POST

**Endpoint:** `/incidents`

**Description:** Creates a new incident.

### Request Body

```json
{
  "title": "Payment failures in production",
  "description": "Payment requests are intermittently failing.",
  "severity": "critical",
  "service": "payment-service",
  "environment": "production"
}
```

### Success Response

**Status Code:** 201 Created

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Payment failures in production",
  "description": "Payment requests are intermittently failing.",
  "severity": "critical",
  "service": "payment-service",
  "environment": "production",
  "status": "open",
  "created_at": "2026-12-14T10:00:00Z",
  "updated_at": "2026-12-14T10:00:00Z",
  "last_resolved_at": null
}
```

**Possible Errors:**
- 422: Invalid request data.

---

## 2. List Incidents

**Method:** GET

**Endpoint:** `/incidents`

**Description:** Returns a paginated list of incidents.

### Query Parameters

| Parameter | Type | Required | Default |
|---|---|---|---|
| severity | string | No | None |
| status | string | No | None |
| service | string | No | None |
| environment | string | No | None |
| page | integer | No | 1 |
| page_size | integer | No | 20 |
| sort_by | string | No | created_at |
| order | string | No | desc |

### Example Request

`GET /api/v1/incidents?severity=critical&status=open&page=1&page_size=20`

### Success Response

**Status Code:** 200 OK

```json
{
  "items": [],
  "total": 0,
  "page": 1,
  "page_size": 20,
  "total_pages": 0
}
```

---

## 3. Get Incident Details

**Method:** GET

**Endpoint:** `/incidents/{incident_id}`

**Description:** Retrieves the details of one incident.

### Path Parameters

| Parameter | Type | Required |
|---|---|---|
| incident_id | UUID | Yes |

### Success Response

**Status Code:** 200 OK

Returns the complete IncidentResponse object.

**Possible Errors:**
- 404: Incident not found.
- 422: Invalid UUID.

---

## 4. Update Incident

**Method:** PATCH

**Endpoint:** `/incidents/{incident_id}`

**Description:** Partially updates an existing incident.

### Request Body

```json
{
  "severity": "high",
  "description": "Mitigation applied."
}
```

### Success Response

**Status Code:** 200 OK

Returns the updated IncidentResponse object.

**Possible Errors:**
- 404: Incident not found.
- 422: Invalid request data.
- 409: Invalid incident status transition.
