# REST API Documentation

## Base URL

```text
http://localhost:8000/api/v1
```

Interactive OpenAPI documentation:

```text
http://localhost:8000/docs
```

## Generate Research

**Method:** POST

**Endpoint:** `/research`

### Request Body

```json
{
    "topic": "Applications of artificial intelligence in healthcare"
}
```

The research topic must contain between 5 and 500 characters.

### Response Fields

| Field | Description |
|---|---|
| topic | Submitted research topic |
| status | Completed or unapproved |
| report_id | Unique identifier for an exported report |
| created_at | Report creation timestamp |
| plan | Research objective and generated tasks |
| sources | Retrieved source metadata and scores |
| review | Automated reviewer decision and feedback |
| revision_count | Number of revisions performed |
| report | Final report or unapproved draft |
| warnings | Partial research failure messages |
| markdown_download_url | Markdown download endpoint |
| pdf_download_url | PDF download endpoint |

Approved research responses contain download links. Unapproved drafts do not receive exported report identifiers or download links.

### Example Request Using PowerShell

```powershell
$body = @{
    topic = "Applications of AI in healthcare"
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://localhost:8000/api/v1/research" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

## List Reports

**Method:** GET

**Endpoint:** `/reports`

Returns metadata for previously exported reports, ordered by creation time.

```powershell
Invoke-RestMethod "http://localhost:8000/api/v1/reports"
```

## Retrieve Report

**Method:** GET

**Endpoint:** `/reports/{report_id}`

Returns the selected report's metadata, Markdown content, and download links.

## Download Report

**Method:** GET

**Endpoint:** `/reports/{report_id}/download/{file_format}`

Supported formats:

- `md` — Markdown document
- `pdf` — PDF document

The endpoint returns a downloadable file response.

## Health Check

**Method:** GET

**Endpoint:** `/health`

Returns the current application health status and basic application information.

The health endpoint confirms backend availability but does not verify external API authentication or remaining provider quota.

## Configuration Status

**Method:** GET

**Endpoint:** `/config/status`

Returns non-sensitive information about the configured research environment.

Actual API credentials are not returned.

## HTTP Status Codes

| Code | Description |
|---|---|
| 200 | Request processed successfully |
| 404 | Requested report or file not found |
| 422 | Invalid input or unsupported download format |
| 429 | AI provider quota exceeded |
| 500 | Internal research or storage failure |
| 502 | AI provider rejected the request |
| 503 | AI provider temporarily unavailable |

## Security Considerations

The API is intended for local demonstration and does not currently implement authentication, user-level authorization, or production-grade request throttling.

External API credentials are supplied through environment variables and should never be included in API responses or version control.