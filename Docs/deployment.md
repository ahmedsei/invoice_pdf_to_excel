# Deployment & DevOps Guide

## Invoice PDF → Excel Extractor SaaS

### Version 1.0 (MVP)

---

# 1. Introduction

## 1.1 Purpose

This document defines the deployment architecture, infrastructure setup, environment management, monitoring, and operational procedures for the Invoice PDF → Excel Extractor SaaS.

The goal is to deploy a secure, reliable, and scalable SaaS platform accessible globally.

---

# 2. Deployment Objectives

The production environment must provide:

* Global accessibility
* Low operational cost
* Automatic deployments
* Secure configuration
* Monitoring
* Scalability path

---

# 3. Production Architecture

```text
                 Global Users

                     |
                     |
              Cloudflare DNS

                     |
        ┌────────────┴────────────┐

        ▼                         ▼

  Next.js Frontend          FastAPI Backend

      Vercel                 Render/Fly.io

                                |
                 ┌──────────────┼──────────────┐

                 ▼              ▼              ▼

             Supabase       OCR Engine      Stripe

            PostgreSQL       Python        Payments

```

---

# 4. Hosting Strategy

## Frontend Hosting

### Platform

Vercel

---

## Responsibilities

Handles:

* Website delivery
* Static assets
* Frontend builds
* CDN distribution
* HTTPS certificates

---

## Benefits

* Global CDN
* GitHub integration
* Automatic deployments
* Free SSL

---

# Backend Hosting

## Platform

Recommended:

Primary:

Render

Alternative:

Fly.io

---

## Responsibilities

Handles:

* FastAPI application
* Invoice processing
* OCR workload
* API requests
* Stripe webhooks

---

# Database Hosting

## Platform

Supabase PostgreSQL

---

Responsibilities:

* User data
* Subscriptions
* Usage tracking
* Payment records

---

# 5. Environment Setup

Production secrets must never exist in source code.

---

## Backend Environment Variables

Example:

```
DATABASE_URL=

STRIPE_SECRET_KEY=

STRIPE_WEBHOOK_SECRET=

SUPABASE_URL=

SUPABASE_KEY=

CORS_ORIGINS=

ENVIRONMENT=production
```

---

## Frontend Environment Variables

Example:

```
NEXT_PUBLIC_API_URL=

NEXT_PUBLIC_STRIPE_KEY=
```

---

# 6. Docker Strategy

The backend will use Docker.

Purpose:

* Consistent environments
* Easier deployment
* Future scaling

---

## Backend Docker Structure

```
backend/

Dockerfile

requirements.txt

app/

 main.py

```

---

## Docker Flow

```
Developer Machine

        |

        |

Docker Image

        |

        |

Cloud Server

        |

        |

Running API
```

---

# 7. CI/CD Pipeline

## Continuous Integration

Every code change:

```
Developer

↓

GitHub Push

↓

Automated Tests

↓

Build Verification

↓

Merge
```

---

## Continuous Deployment

After successful merge:

```
GitHub

↓

Vercel/Render

↓

Automatic Deployment

↓

Production
```

---

# 8. Git Workflow

Recommended:

```
main

production code


develop

testing branch


feature/*

new features

```

---

Example:

```
feature/ocr-engine

↓

develop

↓

main

↓

Production
```

---

# 9. Deployment Process

## First Deployment

### Step 1

Push code to GitHub

---

### Step 2

Create Vercel project

Connect:

GitHub repository

---

### Step 3

Create Render backend service

Connect:

Backend folder

---

### Step 4

Create Supabase database

Run migrations.

---

### Step 5

Configure environment variables.

---

### Step 6

Deploy.

---

### Step 7

Test production workflow:

```
Upload PDF

↓

Extract

↓

Generate Excel

↓

Download

↓

Payment
```

---

# 10. Database Migration Strategy

Database changes must use migrations.

Tool:

Alembic

---

Example:

```
migration_001_users

migration_002_payments

migration_003_usage_tracking

```

---

Never manually modify production tables.

---

# 11. File Storage Strategy

## Zero Data Retention — Memory-First Processing

The MVP uses a **memory-first processing** approach with encrypted temporary storage only when absolutely required.

### Data Lifecycle

```
Upload PDF
    ↓
Processing container memory
    ↓
Temporary filesystem (if required — encrypted)
    ↓
Excel generation
    ↓
Download
    ↓
Secure deletion of all temporary data
```

### Key Principles

* **Memory-first:** Invoices are processed in application memory whenever possible
* **Encrypted temp storage:** If temporary filesystem storage is required (e.g., for OCR preprocessing), it uses an encrypted temporary directory
* **Automatic cleanup:** Temporary files are securely deleted immediately after processing completes
* **Maximum retention:** No temporary data is retained for more than 5 minutes
* **No permanent storage:** Invoice contents are never written to persistent storage

### Security Measures

* Temporary directories are encrypted
* File handles are properly closed after processing
* Memory buffers are cleared after use
* Secure deletion (overwrite + delete) for any temp files

---

# 12. Monitoring

## Application Monitoring

Tool:

Sentry

Tracks:

* Errors
* Exceptions
* Failed requests

---

## Availability Monitoring

Tools:

* Better Stack
* UptimeRobot

Tracks:

* Downtime
* API availability

---

## Business Monitoring

Track:

* Users
* Revenue
* Processing volume
* Failed extractions

---

# 13. Logging Strategy

Backend logs:

Include:

* Request ID
* User ID
* Processing time
* Errors

Example:

```
2026-07-20

Invoice processed

User:
abc@email.com

Time:
4.5 seconds

Status:
Success

```

---

Do not log:

* Invoice contents
* Extracted financial data
* Personally identifiable information from invoices

---

# 14. Security Operations

## Required

* HTTPS everywhere
* Secret management
* Dependency updates
* Database backups
* Rate limiting

---

## Regular Maintenance

Monthly:

* Update dependencies
* Review security alerts
* Check logs

---

# 15. Backup Strategy

## Database

Supabase managed backups.

---

## Code

GitHub repository.

---

## Configuration

Environment variables stored securely.

---

# 16. Scaling Strategy

## Stage 1

0–5,000 users

Infrastructure:

* Single backend instance
* Supabase
* Basic monitoring

---

## Stage 2

5,000–50,000 users

Add:

* Redis
* Background workers
* Queue system
* Separate OCR workers

---

## Stage 3

50,000+ users

Add:

* Kubernetes
* Multiple API servers
* Dedicated processing servers
* Encrypted temp storage with immediate cleanup

---

# 17. Cost Expectations

## MVP Stage

Expected:

Frontend:

$0

Backend:

$0–15/month

Database:

$0

Monitoring:

$0

Domain:

~$10–20/year

Estimated:

$0–30/month

---

## Growth Stage

Expected:

$100–500/month

depending on:

* Users
* OCR volume
* Processing time

---

# 18. Disaster Recovery

If backend fails:

* Restart service
* Restore deployment

If database fails:

* Restore backup

If payment fails:

* Stripe maintains transaction records

---

# 19. Production Launch Checklist

Before launch:

## Infrastructure

✓ Domain connected

✓ HTTPS active

✓ Environment variables configured

✓ Database migrated

---

## Application

✓ Upload works

✓ OCR works

✓ Excel downloads

✓ Payments work

---

## Zero Data Retention

✓ No permanent file storage configured

✓ Temporary files securely deleted after processing

✓ Logs verified to exclude invoice contents

✓ Memory-first processing confirmed

---

## Monitoring

✓ Error tracking active

✓ Uptime monitoring active

---

# Conclusion

The deployment architecture is designed to:

* Start cheaply
* Serve global users
* Avoid frozen free-tier servers
* Maintain professional engineering practices
* Scale when revenue justifies infrastructure investment
* **Enforce zero data retention for maximum privacy and compliance**

The MVP infrastructure should remain simple until user demand requires complexity.
