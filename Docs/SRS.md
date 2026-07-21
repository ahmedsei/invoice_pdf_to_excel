# Software Requirements Specification (SRS)

## Invoice PDF → Excel Extractor SaaS

**Version:** 1.0 (MVP)

---

# 1. Introduction

## 1.1 Purpose

This document defines the functional and non-functional requirements for the Invoice PDF → Excel Extractor SaaS.

The purpose of the system is to enable users worldwide to upload invoice PDF documents, automatically extract structured invoice data, preview the results, and download the extracted information as a Microsoft Excel (.xlsx) file.

The application will operate as a subscription-based Software-as-a-Service (SaaS) platform with a freemium pricing model.

---

## 1.2 Scope

The MVP will support:

* Uploading invoice PDF files
* Automatic invoice data extraction
* OCR support for scanned invoices
* Excel generation
* Email-based user identification
* Usage tracking
* Subscription and pay-as-you-go billing
* Secure cloud deployment
* **Zero data retention — no permanent storage of invoice contents**

The MVP will **not** include:

* Team accounts
* Accounting software integrations
* Batch processing
* API access
* Mobile applications
* AI-trained custom invoice templates

---

## 1.3 Business Objective

The software aims to:

* Reduce manual invoice data entry
* Save time for businesses
* Provide affordable invoice automation
* Generate recurring subscription revenue

---

# 2. Overall Description

## 2.1 Product Perspective

The application is a cloud-based web platform consisting of:

* Next.js frontend
* FastAPI backend
* PostgreSQL database
* OCR processing engine
* Stripe payment system

Users access the service through a web browser without installing software.

---

## 2.2 Target Users

### Primary Users

* Small businesses
* Freelancers
* Accountants
* Finance assistants
* Bookkeepers

---

### Secondary Users

* Consultants
* Procurement teams
* Startups

---

## 2.3 User Roles

### Free User

Permissions:

* Upload invoices
* Preview extracted data
* Download Excel
* Limited to 5 invoices

---

### Paid User

Permissions:

* All Free features
* Higher usage limits based on plan
* Access to subscription benefits

---

### Administrator

Permissions:

* View users
* View subscriptions
* Monitor system health
* Review extraction failures
* Manage plans

---

# 3. Functional Requirements

## FR-001 Upload Invoice

The system shall allow users to upload PDF invoice files.

Requirements:

* Accept PDF format only
* Maximum size: 20 MB
* Validate file before processing

---

## FR-002 Detect PDF Type

The system shall determine whether the uploaded PDF contains selectable text.

If:

Text PDF

→ Extract directly.

Otherwise

→ Send to OCR pipeline.

---

## FR-003 OCR Processing

The system shall process scanned invoices using OCR when necessary.

The OCR engine shall:

* Detect printed text
* Preserve reading order
* Support multiple invoice layouts

---

## FR-004 Invoice Data Extraction

The system shall extract:

* Invoice Number
* Invoice Date
* Vendor Name
* Customer Name (if present)
* Currency
* Tax amount (if available)
* Subtotal
* Total
* Line items

---

## FR-005 Preview Results

The system shall display extracted data before download.

The preview shall include:

* Invoice summary
* Line-item table
* Extraction status

---

## FR-006 Excel Generation

The system shall generate a downloadable Microsoft Excel file.

The workbook shall contain:

Worksheet 1:

Invoice Summary

Worksheet 2:

Line Items

---

## FR-007 User Identification

The system shall identify users using their email address.

The system shall:

* Create new users automatically
* Retrieve existing user records
* Display remaining usage

---

## FR-008 Usage Tracking

The system shall record:

* User email
* Invoice processed
* Download timestamp
* Payment type

---

## FR-009 Free Tier Enforcement

The system shall allow five free invoice downloads per user.

Once the limit is reached:

The system shall require payment before additional downloads.

---

## FR-010 Payments

The system shall integrate Stripe Checkout.

Supported purchases:

* Pay-as-you-go
* Monthly subscriptions

---

## FR-011 Subscription Validation

Before every download, the system shall verify:

* Free quota
* Active subscription
* Available invoice credits

---

## FR-012 Download

If the user is eligible:

The system shall immediately generate and download the Excel file.

---

## FR-013 Error Handling

The system shall display appropriate messages for:

* Invalid PDFs
* OCR failures
* Unsupported documents
* Payment failures
* Network issues

---

## FR-014 Data Retention Requirements

### FR-DATA-001 — No Permanent Storage of Invoice Files

The system shall not permanently store uploaded invoice files. All invoice PDFs shall be processed in memory and securely deleted immediately after processing completes.

### FR-DATA-002 — Immediate Deletion of Temporary Files

The system shall delete temporary invoice files immediately after processing. Maximum temporary retention shall not exceed 5 minutes.

### FR-DATA-003 — No Retention of Extracted Data

The system shall not retain extracted invoice information after the download completes. Extracted data exists only for the duration of the preview and download session.

### FR-DATA-004 — Log Content Restriction

System logs shall not contain invoice contents, extracted financial data, or any personally identifiable information from invoices.

---

# 4. Non-Functional Requirements

## Performance

Invoice upload:

< 2 seconds

Average extraction:

< 10 seconds

Excel generation:

< 2 seconds

---

## Availability

Target uptime:

99.5%

---

## Scalability

The application shall support:

* Thousands of users
* Horizontal backend scaling
* Future background processing

---

## Security

The system shall:

* Use HTTPS
* Encrypt sensitive data in transit
* Validate uploads
* Protect API keys
* Store no invoice contents permanently

---

## Usability

The application shall:

* Require no installation
* Work on desktop and mobile browsers
* Provide a simple upload workflow

---

## Reliability

Temporary processing failures shall not corrupt user data.

---

# 5. Business Rules

## Free Plan

* 5 invoice downloads

---

## Pay-As-You-Go

* $5
* 20 invoice credits

Unused credits remain available until used.

---

## Starter

* $10/month
* 150 invoices/month

Unused invoices do not roll over.

---

## Professional

* $35/month
* 600 invoices/month

---

## Business

* $99/month
* 1,500 invoices/month

---

# 6. External Interfaces

## Stripe

Purpose:

Payments

---

## Supabase

Purpose:

Database

---

## EasyOCR

Purpose:

OCR

---

## PyMuPDF

Purpose:

Native PDF extraction

---

## OpenPyXL

Purpose:

Excel generation

---

# 7. Data Requirements

The system shall store:

### Users

* Email
* Plan
* Usage count

---

### Downloads

* Download date
* Invoice filename
* Payment type
* Processing status

---

### Subscriptions

* Stripe customer ID
* Plan
* Renewal date
* Status

---

The system shall NOT store:

* Invoice contents
* Invoice images
* Extracted invoice data
* Customer financial data
* File storage URLs

---

# 8. Error Handling Requirements

The system shall gracefully handle:

* Corrupt PDFs
* Password-protected PDFs
* Empty uploads
* OCR timeout
* Stripe timeout
* Database connection failures

Users shall receive clear, actionable error messages.

---

# 9. Acceptance Criteria

The MVP shall be considered complete when:

* Users can upload PDF invoices.
* The system correctly extracts key invoice fields.
* OCR successfully processes scanned invoices.
* Users can preview extracted information.
* Excel files download successfully.
* Free limits are enforced.
* Stripe payments function correctly.
* Subscription status is validated before downloads.
* The application is publicly deployed.
* Basic monitoring and logging are operational.
* **No invoice content is permanently stored.**
* **Temporary files are securely deleted after processing.**

---

# 10. Assumptions & Constraints

## Assumptions

* Users have internet access.
* Uploaded documents are invoices.
* Stripe is available in supported regions.
* PDFs are under 20 MB.

## Constraints

* OCR accuracy depends on document quality.
* Some complex invoice layouts may require future improvements.
* Initial release supports English-language invoices only.
* **Zero data retention means no invoice history or re-download capability.**

---

# 11. Future Requirements (Post-MVP)

The following features are explicitly out of scope for Version 1.0 but planned for future releases:

* Batch invoice processing
* AI-powered template learning
* Public REST API
* Accounting software integrations (QuickBooks, Xero, Zoho Books)
* Team workspaces and role management
* Multi-language invoice support
* Mobile applications
* Analytics dashboard
* Webhooks for enterprise customers
* Enterprise SSO
* Document classification beyond invoices

---

# 12. Revision History

| Version | Date            | Description                                                              |
| ------- | --------------- | ------------------------------------------------------------------------ |
| 1.0     | Initial Release | Defines the MVP requirements for the Invoice PDF → Excel Extractor SaaS. |
