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

# Phase 2 — Database Setup (COMPLETE ✅)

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

# Phase 3 — Invoice Processing Engine (COMPLETE ✅)

## PDF Processing Service

- [x] Create `app/services/__init__.py`
- [x] Create `app/services/pdf_service.py`
  - [x] PDF validation (MIME type, extension, size limit 20MB)
  - [x] Digital PDF text extraction (PyMuPDF)
  - [x] Scanned PDF detection
  - [x] Temporary file handling with secure cleanup
  - [x] Memory-first processing approach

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

# Phase 4 — API Layer

## Schemas

- [ ] Create `app/schemas/__init__.py`
- [ ] Create `app/schemas/extract.py` — Pydantic models for extract API
- [ ] Create `app/schemas/user.py` — Pydantic models for user API
- [ ] Create `app/schemas/payment.py` — Pydantic models for payment API

## User Service

- [ ] Create `app/services/user_service.py`
  - [ ] Create/identify user by email
  - [ ] Get user usage stats
  - [ ] Check free quota
  - [ ] Track usage

## Payment Service

- [ ] Create `app/services/payment_service.py`
  - [ ] Stripe client initialization
  - [ ] Create checkout session
  - [ ] Handle webhook events
  - [ ] Manage subscription status

## API Endpoints

- [ ] Create `app/api/v1/extract.py` — `POST /api/v1/extract`
  - [ ] File validation (type, size, malicious content)
  - [ ] Email-based user identification
  - [ ] Usage tracking and quota checking
  - [ ] Job ID generation
  - [ ] Synchronous processing pipeline
- [ ] Create `app/api/v1/export.py` — `POST /api/v1/export`
  - [ ] Job ID validation
  - [ ] Excel generation trigger
  - [ ] Return download URL
- [ ] Create `app/api/v1/download.py` — `GET /api/v1/download/{job_id}`
  - [ ] One-time download
  - [ ] Secure cleanup after download
  - [ ] Proper content-type headers
- [ ] Create `app/api/v1/users.py` — User endpoints
  - [ ] `POST /api/v1/users` — Create/identify user
  - [ ] `GET /api/v1/users/{user_id}/usage` — Get usage stats
- [ ] Create `app/api/v1/payments.py` — Payment endpoints
  - [ ] `POST /api/v1/payments/create-checkout` — Create Stripe session
  - [ ] `POST /api/v1/payments/webhook` — Stripe webhook handler

## Update main.py

- [ ] Register all new routers
- [ ] Add rate limiting middleware
- [ ] Add startup database check

---

# Phase 5 — Frontend Application

## Project Setup

- [ ] Initialize Next.js 15+ with TypeScript
- [ ] Configure Tailwind CSS
- [ ] Install shadcn/ui components
- [ ] Set up project structure

## Pages

- [ ] Landing page (`/`) — Hero, features, pricing preview
- [ ] Upload page (`/upload`) — File upload, processing status, preview
- [ ] Dashboard (`/dashboard`) — Usage stats, download history
- [ ] Pricing page (`/pricing`) — Plan comparison, checkout
- [ ] Privacy page (`/privacy`) — Privacy policy
- [ ] Terms page (`/terms`) — Terms of service
- [ ] Success page (`/success`) — Stripe checkout callback

## Components

- [ ] FileUpload — Drag-and-drop PDF upload
- [ ] ProcessingStatus — Progress indicator
- [ ] ExtractionPreview — Invoice data table
- [ ] DownloadButton — Excel download trigger
- [ ] PricingCards — Plan comparison cards
- [ ] UsageIndicator — Remaining conversions
- [ ] Navbar — Navigation
- [ ] Footer — Site footer with links

## Services

- [ ] API client (axios/fetch wrapper)
- [ ] Extract service
- [ ] Export service
- [ ] User service
- [ ] Payment service

---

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
