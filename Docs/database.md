# Database Design Document (DDD)

## Invoice PDF → Excel Extractor SaaS

### Version 1.0 (MVP)

---

# 1. Introduction

## 1.1 Purpose

This document defines the database architecture, entities, relationships, constraints, and data management strategy for the Invoice PDF → Excel Extractor SaaS.

The database is responsible for storing:

* User information
* Usage limits
* Subscription status
* Payment records
* Invoice processing metadata
* System activity records

The database is **NOT** responsible for storing:

* Invoice PDF files
* Extracted invoice data
* Document contents
* Financial information from invoices

---

# 2. Database Technology

## Selected Database

**PostgreSQL**

Hosted using:

**Supabase PostgreSQL**

---

## Why PostgreSQL?

Reasons:

* Production-grade relational database
* Strong data integrity
* Excellent Python support
* Scales from MVP to enterprise
* Supports complex queries
* Reliable transactions

---

# 3. Database Design Principles

## Data Minimization

The system stores only required information.

Stored:

✓ User identity
✓ Subscription information
✓ Usage statistics
✓ Processing metadata

Not stored permanently:

✗ Invoice PDF files
✗ Extracted financial documents
✗ Customer invoice contents
✗ Extracted data
✗ File storage URLs

---

## Security First

Database security principles:

* Least privilege access
* Encrypted connections
* Parameterized queries
* Row-level security
* Environment-based credentials

---

# 4. Entity Relationship Diagram (ERD)

High-level relationship:

```
                    USERS
                      |
        ┌─────────────┼─────────────┐
        |             |             |
        ▼             ▼             ▼

  SUBSCRIPTIONS   DOWNLOADS    PAYMENTS
                      |
                      |
                      ▼

                USAGE_RECORDS
```

---

# 5. Database Tables

The MVP contains five core tables:

1. Users
2. Subscriptions
3. Payments
4. Downloads
5. Usage Records

**Note:** There is no `plans` table in the MVP. Plan definitions are configured in Stripe and referenced by name. There are no `invoices`, `documents`, or `extraction_results` tables — invoice content is never stored.

---

# 6. Users Table

## Purpose

Stores user identity and account information.

Table:

```
users
```

---

## Structure

| Column     | Type         | Constraint     | Description      |
| ---------- | ------------ | -------------- | ---------------- |
| id         | UUID         | Primary Key    | Unique user ID   |
| email      | VARCHAR(255) | Unique         | User email       |
| created_at | TIMESTAMP    | Default        | Account creation |
| updated_at | TIMESTAMP    | Default        | Last update      |
| status     | VARCHAR      | Default active | Account status   |

---

## Example

```
id:
550e8400-e29b

email:
user@example.com

status:
active
```

---

# 7. Subscriptions Table

## Purpose

Tracks active paid subscriptions.

Table:

```
subscriptions
```

---

## Structure

| Column                 | Type      | Description      |
| ---------------------- | --------- | ---------------- |
| id                     | UUID      | Primary key      |
| user_id                | UUID      | User reference   |
| plan_name              | VARCHAR   | Plan name        |
| stripe_subscription_id | VARCHAR   | Stripe ID        |
| status                 | VARCHAR   | active/cancelled |
| start_date             | TIMESTAMP | Beginning        |
| end_date               | TIMESTAMP | Renewal/end date |

---

## Relationship

```
users
 |
 |
subscriptions
```

One user can have multiple historical subscriptions.

Only one active subscription allowed.

---

# 8. Payments Table

## Purpose

Stores payment transactions.

Table:

```
payments
```

---

## Structure

| Column            | Type      | Description         |
| ----------------- | --------- | ------------------- |
| id                | UUID      | Payment ID          |
| user_id           | UUID      | User reference      |
| stripe_payment_id | VARCHAR   | Stripe transaction  |
| amount            | DECIMAL   | Payment amount      |
| currency          | VARCHAR   | USD                 |
| payment_type      | VARCHAR   | subscription/credit |
| status            | VARCHAR   | success/failed      |
| created_at        | TIMESTAMP | Date                |

---

# 9. Downloads Table

## Purpose

Tracks every invoice conversion with metadata only.

Table:

```
downloads
```

---

## Structure

| Column             | Type      | Description                     |
| ------------------ | --------- | ------------------------------- |
| id                 | UUID      | Download ID                     |
| user_id            | UUID      | User                            |
| filename           | VARCHAR   | Original filename               |
| payment_type       | VARCHAR   | free/paid/subscription          |
| processing_status  | VARCHAR   | success/failed                  |
| created_at         | TIMESTAMP | Download date                   |

**Important:** The Downloads table does NOT contain:
- `invoice_content` — No invoice data stored
- `extracted_data` — No extracted fields stored
- `file_storage_url` — No file storage references

---

## Example

```
User:
Ahmed

File:
invoice_001.pdf

Type:
free

Status:
success

Date:
2026-07-20
```

---

# 10. Usage Records Table

## Purpose

Tracks invoice usage against user limits.

Table:

```
usage_records
```

---

## Structure

| Column        | Type    | Description    |
| ------------- | ------- | -------------- |
| id            | UUID    | Record ID      |
| user_id       | UUID    | User           |
| invoice_count | INTEGER | Usage amount   |
| period_start  | DATE    | Billing period |
| period_end    | DATE    | End period     |

---

# 11. Relationships

## User → Downloads

Relationship:

One-to-many

Meaning:

One user can have many invoice conversions.

```
User
 |
 |
Many Downloads
```

---

## User → Subscription

Relationship:

One-to-many historically.

One active subscription.

---

## User → Payments

Relationship:

One-to-many.

One user can make multiple payments.

---

## User → Usage Records

Relationship:

One-to-many.

One user has usage records per billing period.

---

# 12. Index Strategy

Indexes improve search speed.

Required indexes:

## Users

```
email
```

Reason:

Login/user lookup.

---

## Downloads

```
user_id
created_at
```

Reason:

Usage history.

---

## Subscriptions

```
user_id
status
```

Reason:

Checking subscription validity.

---

# 13. Database Constraints

## User Email

Must be:

* Unique
* Valid format

---

## Invoice Usage

Cannot:

* Be negative
* Exceed plan limit

---

## Subscription

Only one active subscription per user.

---

# 14. Data Lifecycle

## Upload

Invoice uploaded.

↓

Processed in memory.

↓

Excel generated.

↓

Temporary file securely deleted.

↓

Only activity metadata saved to database.

---

# 15. Backup Strategy

Supabase provides:

* Automated backups
* Point-in-time recovery (paid tiers)

Backup frequency:

Daily minimum.

---

# 16. Future Database Expansion

Future tables (post-MVP):

## Organizations

For teams.

---

## API Keys

For developers.

---

## Audit Logs

For enterprise compliance.

---

## Notifications

For emails and alerts.

---

**Explicitly excluded from future plans:**
- ❌ Invoice storage tables
- ❌ Document storage tables
- ❌ Extraction results tables
- ❌ File storage URL references

---

# 17. Migration Strategy

Database changes will be managed using:

* Alembic migrations
* Version-controlled schema changes

Example:

```
migration_001_create_users

migration_002_add_subscriptions

migration_003_add_payments
```

---

# 18. Final Database Architecture Summary

| Component      | Choice                       |
| -------------- | ---------------------------- |
| Database       | PostgreSQL                   |
| Provider       | Supabase                     |
| ORM            | SQLAlchemy                   |
| Migration Tool | Alembic                      |
| Primary Key    | UUID                         |
| Authentication | Email-based MVP              |
| Storage        | **No invoice content stored** |
| Security       | RLS + encrypted connections  |

---

# Conclusion

This database design provides:

* Simple MVP implementation
* Strong data integrity
* Low operational cost
* Future SaaS scalability
* **Zero retention of invoice content**

The design intentionally avoids unnecessary complexity while keeping a clear migration path toward enterprise-level invoice automation — without ever storing customer invoice data.
