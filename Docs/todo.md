# Invoice PDF → Excel Extractor SaaS

## MVP Development To-Do Roadmap (Zero Retention Architecture)

### Version 1.1

---

# Project Objective

Build a privacy-first SaaS platform that converts invoice PDFs into structured Excel files using PDF extraction and OCR while ensuring:

* Uploaded invoices are never permanently stored
* Extracted financial data is not retained
* Users receive instant Excel downloads
* The system can scale globally
* Monetisation is implemented from MVP stage

---

# Phase 1 — Backend Foundation (COMPLETE ✅)

## Core API Setup

- [x] Health check endpoint `GET /api/v1/health`
- [x] API versioning structure `/api/v1/`
- [x] Error handling system with standardized JSON format
- [x] Logging system with structured output
- [x] CORS middleware configuration
- [x] Config management with pydantic-settings

---

# Phase 2 — Invoice Processing Engine (COMPLETE ✅)

## PDF Processing Service

- [x] Create `app/services/__init__.py`
- [x] Create `app/services/pdf_service.py`
  - [x] PDF validation (MIME type, extension, size limit 20MB)
  - [x] Digital PDF text extraction (pdfminer.six — pure Python, no DLL issues)
  - [x] Scanned PDF detection
  - [x] Temporary file handling with secure cleanup
  - [x] Memory-first processing approach
  - [x] PyMuPDF fallback for page rendering (OCR only, optional dependency)

## OCR Service

- [x] Create `app/services/ocr_service.py`
  - [x] EasyOCR integration
  - [x] OpenCV image preprocessing
  - [x] OCR fallback for scanned invoices
  - [x] Temporary image cleanup after processing

## Extraction Service

- [x] Create `app/services/extraction_service.py`
  - [x] Invoice number detection
  - [x] Invoice date extraction
  - [x] Vendor name identification
  - [x] Customer information extraction
  - [x] Line items parsing
  - [x] Tax and total amount extraction
  - [x] Confidence scoring
  - [x] Missing field detection

## Excel Service

- [x] Create `app/services/excel_service.py`
  - [x] Convert extracted data to DataFrame (pandas)
  - [x] Generate Excel file in memory (openpyxl)
  - [x] Format Excel output (headers, columns, styling)
  - [x] Return file for download


---

# Phase 3 — Database Setup (COMPLETE ✅)

## SQLAlchemy Models & Migrations

- [x] Create `database/__init__.py` — Package init
- [x] Create `database/base.py` — SQLAlchemy declarative base
- [x] Create `database/session.py` — Async engine & session factory
- [x] Create `app/models/__init__.py` — Package init
- [x] Create `app/models/user.py` — User model (id, email, created_at, updated_at, status)
- [x] Create `app/models/subscription.py` — Subscription model (id, user_id, plan_name, stripe_subscription_id, status, start_date, end_date)
- [x] Create `app/models/payment.py` — Payment model (id, user_id, stripe_payment_id, amount, currency, payment_type, status, created_at)
- [x] Create `app/models/download.py` — Download model (id, user_id, filename, payment_type, processing_status, created_at)
- [x] Create `app/models/usage_record.py` — UsageRecord model (id, user_id, invoice_count, period_start, period_end)
- [x] Initialize Alembic migrations
- [x] Create initial migration with all tables
- [x] Add indexes (email, user_id, created_at, status)


---

# Phase 4 — API Layer (COMPLETE ✅)

## Schemas

- [x] Create `app/schemas/__init__.py`
- [x] Create `app/schemas/extract.py` — Pydantic models for extract API
- [x] Create `app/schemas/user.py` — Pydantic models for user API
- [x] Create `app/schemas/payment.py` — Pydantic models for payment API

## User Service

- [x] Create `app/services/user_service.py`
  - [x] Create/identify user by email
  - [x] Get user usage stats
  - [x] Check free quota
  - [x] Track usage

## Payment Service

- [x] Create `app/services/payment_service.py`
  - [x] Stripe client initialization
  - [x] Create checkout session
  - [x] Handle webhook events
  - [x] Manage subscription status

## API Endpoints

- [x] Create `app/api/v1/extract.py` — `POST /api/v1/extract`
  - [x] File validation (type, size, malicious content)
  - [x] Email-based user identification
  - [x] Usage tracking and quota checking
  - [x] Job ID generation
  - [x] Synchronous processing pipeline
- [x] Create `app/api/v1/export.py` — `POST /api/v1/export`
  - [x] Job ID validation
  - [x] Excel generation trigger
  - [x] Return download URL
- [x] Create `app/api/v1/download.py` — `GET /api/v1/download/{job_id}`
  - [x] One-time download
  - [x] Secure cleanup after download
  - [x] Proper content-type headers
- [x] Create `app/api/v1/users.py` — User endpoints
  - [x] `POST /api/v1/users` — Create/identify user
  - [x] `GET /api/v1/users/{user_id}/usage` — Get usage stats
- [x] Create `app/api/v1/payments.py` — Payment endpoints
  - [x] `POST /api/v1/payments/create-checkout` — Create Stripe session
  - [x] `POST /api/v1/payments/webhook` — Stripe webhook handler

## Update main.py

- [x] Register all new routers
- [x] Add rate limiting middleware
- [x] Add startup database check

---

# Phase 5 — Frontend Application (COMPLETE ✅)

## Project Setup

- [x] Initialize Next.js 16 with TypeScript
- [x] Configure Tailwind CSS v4
- [x] Install shadcn/ui components (button, card, input, label, separator, badge, progress, toast)
- [x] Set up project structure (app router, components, lib)

## Pages

- [x] Landing page (`/`) — Hero, features, pricing preview
- [x] Upload page (`/upload`) — File upload, processing status, preview
- [x] Dashboard (`/dashboard`) — Usage stats, plan info, billing period
- [x] Pricing page (`/pricing`) — Plan comparison, Stripe checkout
- [x] Privacy page (`/privacy`) — Privacy policy
- [x] Terms page (`/terms`) — Terms of service
- [x] Success page (`/success`) — Stripe checkout callback

## Components

- [x] FileUpload — Drag-and-drop PDF upload with validation
- [x] ProcessingStatus — Progress bar indicator
- [x] ExtractionPreview — Invoice data table with confidence badges
- [x] DownloadButton — Excel download trigger
- [x] PricingCards — Plan comparison cards with Stripe integration
- [x] UsageIndicator — Remaining conversions progress bar
- [x] Navbar — Sticky navigation with email capture
- [x] Footer — Site footer with links

## Services

- [x] API client (axios wrapper with all endpoints)
- [x] Extract service (upload PDF, get extracted data)
- [x] Export service (generate Excel)
- [x] User service (create user, get usage stats)
- [x] Payment service (Stripe checkout session)


# Phase 6 — Testing & Security

## Testing

- [ ] Unit tests for all services
- [ ] API endpoint tests for all routes
- [ ] PDF processing tests (digital + scanned)
- [ ] OCR fallback tests
- [ ] Excel generation tests
- [ ] Error handling tests
- [ ] Rate limiting tests
- [ ] Zero retention verification tests

## Security

- [ ] Input validation on all endpoints
- [ ] File upload validation
- [ ] Rate limiting middleware
- [ ] Secure headers
- [ ] Environment variable validation

---

# Phase 7 — Deployment

## Frontend (Vercel)

- [ ] Connect GitHub repository
- [ ] Configure environment variables
- [ ] Deploy frontend
- [ ] Custom domain setup

## Backend (Render/Fly.io)

- [ ] Docker configuration
- [ ] Deploy API
- [ ] Configure secrets
- [ ] Connect database

## Database (Supabase)

- [ ] Create Supabase project
- [ ] Run migrations
- [ ] Configure connection pooling

---

# MVP Completion Criteria

The MVP is complete when:

✓ Users can upload invoices
✓ Digital PDFs are processed
✓ Scanned PDFs work through OCR
✓ Excel files download successfully
✓ Payments work
✓ Usage limits work
✓ No invoice documents are permanently stored
✓ System is deployed publicly
✓ Privacy policy matches actual architecture

---

# Core Product Principle

> "Convert invoices into Excel quickly while keeping your financial documents private."

Zero retention is not only a technical choice; it is a competitive advantage.
