# API Specification Document

## Invoice PDF → Excel Extractor SaaS

### REST API Design v1.0 (MVP)

---

# 1. Introduction

## 1.1 Purpose

This document defines the REST API endpoints, request formats, responses, authentication requirements, and error handling rules for the Invoice PDF → Excel Extractor SaaS.

The API serves as the communication layer between:

* Web frontend
* Backend services
* Payment providers
* Database systems

---

# 2. API Technology

Backend Framework:

FastAPI

API Style:

RESTful API

Data Format:

JSON

File Transfer:

Multipart/form-data

Authentication:

MVP: Email-based identification

Future: JWT authentication

---

# 3. Base URL Structure

Development:

```
http://localhost:8000/api/v1
```

Production:

```
https://api.financedatalink.com/api/v1
```

---

# 4. API Versioning

All endpoints use:

```
/api/v1/
```

Example:

```
/api/v1/extract
```

Reason:

Allows future versions without breaking existing clients.

---

# 5. API Authentication

## MVP Authentication

The system identifies users through email.

Example request:

```json
{
  "email": "user@example.com"
}
```

## Future Authentication

Possible implementation:

```
Authorization: Bearer <token>
```

---

# 6. Invoice Processing APIs

## Endpoint 1: Extract Invoice Data

### Purpose

Upload invoice PDF for processing and extraction. This is a single synchronous endpoint that handles the entire pipeline.

### Request

```
POST /api/v1/extract
```

Content-Type:

```
multipart/form-data
```

### Request Body

| Field | Type   | Required |
| ----- | ------ | -------- |
| file  | PDF    | Yes      |
| email | String | Yes      |

Example:

```
invoice.pdf
user@example.com
```

### Processing Flow

```
Upload PDF
    ↓
Validate File
    ↓
Detect PDF Type
    ↓
Extract/OCR
    ↓
Parse Invoice
    ↓
Return Results
    ↓
Temporary Data Held for Preview
```

### Success Response

Status:

```
200 OK
```

Response:

```json
{
  "job_id": "job_abc123",
  "status": "completed",
  "data": {
    "invoice_number": "INV-1001",
    "date": "2026-07-20",
    "vendor": "ABC Ltd",
    "currency": "USD",
    "total": 450,
    "items": [
      {
        "description": "Laptop",
        "quantity": 1,
        "price": 450
      }
    ]
  }
}
```

### Error Response

Example:

```json
{
  "success": false,
  "error": "Invalid PDF file"
}
```

---

## Endpoint 2: Get Job Status

### Purpose

Check the status of an extraction job. Used for monitoring asynchronous processing in future iterations.

### Request

```
GET /api/v1/jobs/{job_id}/status
```

### Response

```json
{
  "job_id": "job_abc123",
  "status": "completed",
  "progress": 100
}
```

Possible statuses:

* processing
* completed
* failed

**Note:** Job IDs expire after the session ends. No job history is retained.

---

## Endpoint 3: Export to Excel

### Purpose

Generate a downloadable Excel file from a completed extraction job.

### Request

```
POST /api/v1/export
```

### Request Body

```json
{
  "job_id": "job_abc123",
  "email": "user@example.com"
}
```

### Response

```json
{
  "success": true,
  "download_url": "/api/v1/download/job_abc123"
}
```

---

## Endpoint 4: Download Excel

### Purpose

Download the generated Excel file.

### Request

```
GET /api/v1/download/{job_id}
```

### Response

Binary file:

```
invoice.xlsx
```

**Note:** The download link is temporary. After download, the job data is destroyed. Re-download is not available.

---

# 7. User APIs

## Endpoint 5: Create/Retrieve User

### Purpose

Register or identify user.

### Request

```
POST /api/v1/users
```

Body:

```json
{
  "email": "user@example.com"
}
```

### Response

```json
{
  "user_id": "usr_123",
  "plan": "free",
  "remaining": 5
}
```

---

## Endpoint 6: Get User Usage

### Request

```
GET /api/v1/users/{user_id}/usage
```

### Response

```json
{
  "plan": "starter",
  "used": 50,
  "limit": 150,
  "remaining": 100
}
```

---

# 8. Payment APIs

## Endpoint 7: Create Checkout Session

### Purpose

Start Stripe payment.

### Request

```
POST /api/v1/payments/create-checkout
```

Body:

```json
{
  "user_id": "usr_123",
  "plan": "professional"
}
```

### Response

```json
{
  "checkout_url": "https://stripe.com/checkout/session"
}
```

---

## Endpoint 8: Stripe Webhook

### Purpose

Receive payment updates.

### Request

```
POST /api/v1/payments/webhook
```

Stripe events:

* checkout.session.completed
* subscription.created
* subscription.updated
* subscription.deleted

Example:

```json
{
  "type": "checkout.session.completed",
  "customer": "cus_123"
}
```

---

# 9. Health Check API

### Purpose

Monitoring.

### Request

```
GET /api/v1/health
```

### Response

```json
{
  "status": "healthy",
  "database": "connected",
  "version": "1.0"
}
```

---

# 10. Error Handling Standard

All errors follow:

```json
{
  "success": false,
  "error": {
    "code": "INVALID_FILE",
    "message": "Only PDF files are accepted"
  }
}
```

---

# 11. HTTP Status Codes

| Code | Meaning        |
| ---- | -------------- |
| 200  | Success        |
| 201  | Created        |
| 400  | Bad request    |
| 401  | Unauthorized   |
| 403  | Forbidden      |
| 404  | Not found      |
| 413  | File too large |
| 429  | Too many requests |
| 500  | Server error   |

---

# 12. Rate Limits

MVP:

Upload/Extract:

10 requests/hour/user

Payment:

5 requests/hour/user

---

# 13. API Security

Required:

* HTTPS only
* Input validation
* File validation
* API rate limiting
* Secure environment variables
* CORS configuration

---

# 14. Zero Data Retention & API Design

The API is designed around **zero data retention**:

* Extraction jobs are ephemeral — they exist only for the duration of the session
* Job IDs expire after the download completes
* No invoice data is accessible via API after the session ends
- No historical extraction data is available
- Re-download of previously processed invoices is not supported

---

# 15. Future API Expansion

Future endpoints:

Batch Processing

```
POST /api/v1/batch/extract
```

Cloud Destinations

```
POST /api/v1/cloud-destinations/connect
POST /api/v1/cloud-destinations/append
```


Developer API

```
POST /api/v2/extract
```

User API Keys

```
POST /api/v1/api-keys
```

---

# 16. API Development Standards

Code requirements:

* Clear endpoint naming
* Pydantic validation models
* Automatic OpenAPI documentation
* Unit tests
* Logging

FastAPI automatically provides:

```
/docs
```

for interactive API testing.

---

# 17. Final API Architecture Summary

| Component      | Technology                    |
| -------------- | ----------------------------- |
| Framework      | FastAPI                       |
| Communication  | REST                          |
| Data Format    | JSON                          |
| File Upload    | Multipart                     |
| Documentation  | OpenAPI/Swagger               |
| Authentication | Email MVP                     |
| Payments       | Stripe Webhooks               |
| Versioning     | /api/v1                       |
| Data Retention | **Zero — job-based, ephemeral** |
