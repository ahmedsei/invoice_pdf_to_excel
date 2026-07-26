# Development Implementation Plan (DIP)

## Invoice PDF → Excel Extractor SaaS

### MVP Version 1.0

---

# 1. Introduction

## 1.1 Purpose

This document defines the implementation strategy, development sequence, milestones, and working methodology for building the Invoice PDF → Excel Extractor SaaS MVP.

The goal is to transform the product requirements and architecture into a working commercial product while balancing:

* Speed of development
* Learning objectives
* Code quality
* Scalability
* Business validation

---

# 2. Development Philosophy

## MVP First

The priority is not building the perfect system.

The priority is:

> Build the smallest reliable version that solves a real customer problem and can generate revenue.

---

## Build → Learn → Improve Cycle

The development cycle:

```
Design Feature
      ↓
Understand Concept
      ↓
Implement
      ↓
Test
      ↓
Deploy
      ↓
Collect Feedback
      ↓
Improve
```

---

# 3. Development Strategy

## Solo Founder Approach

The project will be developed as:

* One developer
* Continuous learning
* Incremental improvement

---

## Development Priorities

### Priority 1 — Core Value

Must exist before launch:

✓ Upload PDF
✓ Extract invoice data
✓ OCR support
✓ Generate Excel
✓ Download result

---

### Priority 2 — Monetisation

Required before serious marketing:

✓ Usage limits
✓ Payment system
✓ Subscription plans
✓ User tracking

---

### Priority 3 — Growth Features

After validation:

* Dashboard improvements
* Batch processing
* Integrations
* Advanced AI extraction

---

# 4. Implementation Order

The system will be built in this order:

```
1. Backend Foundation (FastAPI)
     ↓
2. Invoice Processing Engine
     ↓
3. Database (PostgreSQL + SQLAlchemy)
     ↓
4. API Layer (Extract, Export, Download)
     ↓
5. Payment System (Stripe)
     ↓
6. Frontend Application (Next.js)
     ↓
7. Testing & Security
     ↓
8. Deployment
```

---

# 5. Development Phases

---

# Phase 1: Backend Foundation

## Objectives

Create the FastAPI backend with all core infrastructure.

## Tasks

### Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app, lifespan, middleware
│   ├── config.py             # Pydantic settings
│   ├── api/
│   │   ├── __init__.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── health.py     # GET /api/v1/health
│   │       ├── extract.py    # POST /api/v1/extract
│   │       ├── export.py     # POST /api/v1/export
│   │       ├── download.py   # GET /api/v1/download/{job_id}
│   │       ├── users.py      # POST /api/v1/users, GET /api/v1/users/{id}/usage
│   │       └── payments.py   # POST /api/v1/payments/create-checkout, webhook
│   ├── services/
│   │   ├── __init__.py
│   │   ├── pdf_service.py    # PDF validation, text extraction
│   │   ├── ocr_service.py    # OCR processing with EasyOCR
│   │   ├── extraction_service.py  # Invoice field parsing
│   │   ├── excel_service.py  # Excel generation
│   │   ├── user_service.py   # User CRUD, usage tracking
│   │   └── payment_service.py # Stripe integration
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py           # SQLAlchemy User model
│   │   ├── subscription.py   # SQLAlchemy Subscription model
│   │   ├── payment.py        # SQLAlchemy Payment model
│   │   ├── download.py       # SQLAlchemy Download model
│   │   └── usage_record.py   # SQLAlchemy UsageRecord model
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── extract.py        # Pydantic models for extract API
│   │   ├── user.py           # Pydantic models for user API
│   │   └── payment.py        # Pydantic models for payment API
│   ├── database/
│   │   ├── __init__.py
│   │   ├── session.py        # Database session management
│   │   └── base.py           # SQLAlchemy declarative base
│   └── utils/
│       ├── __init__.py
│       ├── logging.py        # Logging configuration
│       └── exceptions.py     # Custom exceptions & handlers
├── requirements.txt
└── .env.example
```

### Core API Setup

- [x] Health check endpoint `GET /api/v1/health`
- [x] API versioning structure `/api/v1/`
- [x] Error handling system with standardized JSON format
- [x] Logging system with structured output
- [x] CORS middleware configuration
- [x] Config management with pydantic-settings

### Database Setup

- [x] SQLAlchemy engine and session factory
- [x] Alembic migration configuration
- [x] User model (id, email, created_at, updated_at, status)
- [x] Subscription model (id, user_id, plan_name, stripe_subscription_id, status, start_date, end_date)
- [x] Payment model (id, user_id, stripe_payment_id, amount, currency, payment_type, status, created_at)
- [x] Download model (id, user_id, filename, payment_type, processing_status, created_at)
- [x] UsageRecord model (id, user_id, invoice_count, period_start, period_end)
- [x] Initial migration

---

# Phase 2: Invoice Processing Engine

## Objectives

Build the complete PDF-to-Excel pipeline.

## Tasks

### PDF Processing Service

- [x] PDF validation (MIME type, extension, size limit 20MB)
- [x] Digital PDF text extraction (pdfminer.six — pure Python, no DLL issues)
- [x] Scanned PDF detection
- [x] Temporary file handling with secure cleanup
- [x] Memory-first processing approach
- [x] PyMuPDF fallback for page rendering (OCR only, optional dependency)

### OCR Service

- [x] EasyOCR integration
- [x] OpenCV image preprocessing
- [x] OCR fallback for scanned invoices
- [x] Temporary image cleanup after processing

### Extraction Service

- [x] Invoice number detection
- [x] Invoice date extraction
- [x] Vendor name identification
- [x] Customer information extraction
- [x] Line items parsing
- [x] Tax and total amount extraction
- [x] Confidence scoring
- [x] Missing field detection

### Excel Service

- [x] Convert extracted data to DataFrame (pandas)
- [x] Generate Excel file in memory (openpyxl)
- [x] Format Excel output (headers, columns, styling)
- [x] Return file for download

---

# Phase 3: Database

## Objectives

Set up PostgreSQL database with all tables and migrations.

## Tasks

### Database Setup

- [x] PostgreSQL connection configuration
- [x] SQLAlchemy async engine setup
- [x] Session dependency injection
- [x] Alembic migration initialization

### Migrations

- [x] Create users table
- [x] Create subscriptions table
- [x] Create payments table
- [x] Create downloads table
- [x] Create usage_records table
- [x] Add indexes (email, user_id, created_at, status)

### Seed Data

- [ ] Default free plan configuration
- [ ] Test user for development

---

# Phase 4: API Layer

## Objectives

Connect the processing engine to REST endpoints.

## Tasks

### Extract Endpoint

- [x] `POST /api/v1/extract` — Upload PDF, process, return extracted data
- [x] File validation (type, size, malicious content)
- [x] Email-based user identification
- [x] Usage tracking and quota checking
- [x] Job ID generation for tracking
- [x] Synchronous processing for MVP

### Export Endpoint

- [x] `POST /api/v1/export` — Generate Excel from job data
- [x] Job ID validation
- [x] Excel generation trigger
- [x] Return download URL

### Download Endpoint

- [x] `GET /api/v1/download/{job_id}` — Download Excel file
- [x] One-time download
- [x] Secure cleanup after download
- [x] Proper content-type headers

### User Endpoints

- [x] `POST /api/v1/users` — Create/identify user by email
- [x] `GET /api/v1/users/{user_id}/usage` — Get usage stats
- [x] Free quota tracking (5 free conversions)
- [x] Abuse prevention

---

# Phase 5: Payment System

## Objectives

Integrate Stripe for monetisation.

## Tasks

### Stripe Backend

- [x] Stripe client initialization
- [x] Create checkout session endpoint
- [x] Stripe webhook handler
- [x] Subscription status management
- [x] Payment record creation

### Plans

- [ ] Free plan: 5 conversions/month
- [ ] Starter plan: 50 conversions/month ($9)
- [ ] Professional plan: 150 conversions/month ($19)
- [ ] Enterprise plan: Unlimited ($49)

### Webhook Events

- [x] checkout.session.completed
- [x] customer.subscription.created
- [x] customer.subscription.updated
- [x] customer.subscription.deleted

---

# Phase 6: Frontend Application (COMPLETE ✅)

## Objectives

Build the Next.js user interface.

## Tasks

### Project Setup

- [x] Initialize Next.js 16 with TypeScript
- [x] Configure Tailwind CSS v4
- [x] Install shadcn/ui components (button, card, input, label, separator, badge, progress, toast)
- [x] Set up project structure (app router, components, lib)

### Pages

- [x] Landing page (`/`) — Hero, features, pricing preview
- [x] Upload page (`/upload`) — File upload, processing status, preview
- [x] Dashboard (`/dashboard`) — Usage stats, plan info, billing period
- [x] Pricing page (`/pricing`) — Plan comparison, Stripe checkout
- [x] Privacy page (`/privacy`) — Privacy policy
- [x] Terms page (`/terms`) — Terms of service
- [x] Success page (`/success`) — Stripe checkout callback

### Components

- [x] FileUpload — Drag-and-drop PDF upload with validation
- [x] ProcessingStatus — Progress bar indicator
- [x] ExtractionPreview — Invoice data table with confidence badges
- [x] DownloadButton — Excel download trigger
- [x] PricingCards — Plan comparison cards with Stripe integration
- [x] UsageIndicator — Remaining conversions progress bar
- [x] Navbar — Sticky navigation with email capture
- [x] Footer — Site footer with links

### Services

- [x] API client (axios wrapper with all endpoints)
- [x] Extract service (upload PDF, get extracted data)
- [x] Export service (generate Excel)
- [x] User service (create user, get usage stats)

---

# Phase 7: Testing & Security

## Objectives

Ensure reliability and security.

## Tasks

### Testing

- [ ] Unit tests for all services
- [ ] API endpoint tests
- [ ] PDF processing tests (digital + scanned)
- [ ] OCR fallback tests
- [ ] Excel generation tests
- [ ] Error handling tests
- [ ] Rate limiting tests

### Security

- [ ] Input validation on all endpoints
- [ ] File upload validation
- [ ] Rate limiting middleware
- [ ] CORS configuration
- [ ] Secure headers
- [ ] Environment variable validation

---

# Phase 8: Deployment

## Objectives

Deploy to production.

## Tasks

### Frontend (Vercel)

- [ ] Connect GitHub repository
- [ ] Configure environment variables
- [ ] Deploy frontend
- [ ] Custom domain setup

### Backend (Render/Fly.io)

- [ ] Docker configuration
- [ ] Deploy API
- [ ] Configure secrets
- [ ] Connect database

### Database (Supabase)

- [ ] Create Supabase project
- [ ] Run migrations
- [ ] Configure connection pooling

---

# 6. Testing Strategy

Testing is continuous.

After every feature:

Check:
* Does it work?
* Does it break existing features?
* Does it handle errors?

---

# 7. Version Control Strategy

Branch structure:

```
main
development
feature/*
```

Commit style:

```
feat: add invoice upload endpoint
fix: correct OCR parsing error
docs: update API documentation
```

---

# 8. Development Milestones

## Milestone 1 — Database Foundation

Success: All SQLAlchemy models created, Alembic migrations working, database connected

## Milestone 2 — Backend Foundation

Success: FastAPI running with database, health check, error handling

## Milestone 3 — Processing Engine

Success: PDF → Excel pipeline works end-to-end

## Milestone 4 — Functional MVP

Success: Frontend can upload, process, preview, and download

## Milestone 5 — Monetised MVP

Success: User can pay and receive credits

## Milestone 6 — Public Launch

Success: External users can use the product

---

# 9. Estimated Timeline

## Full-Time Development

Approximately: 8–12 weeks

## Part-Time Development + Learning

Approximately: 3–6 months

---

# 10. Success Definition

The MVP is complete when:

✓ A user can upload an invoice
✓ The system extracts information
✓ OCR works for scanned documents
✓ Excel downloads successfully
✓ Users can pay
✓ The application is publicly available
✓ The system can support initial customers

---

# Final Implementation Principle

The objective is not to create a perfect SaaS immediately.

The objective is:

> Build a useful product, get real users, learn from real problems, and improve continuously.

The first version should be simple, reliable, and commercially usable.
