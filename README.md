# Finance DataLink — Financial Document Processing Platform

A privacy-first financial document processing platform for bookkeepers, accountants, and finance teams.
Extract structured data from invoices, receipts, bank statements, purchase orders, tax documents, and payroll documents — all as PDF or scanned documents.

Built with FastAPI, Next.js, PostgreSQL, and Stripe. The platform processes documents in real time without permanently storing uploaded files.

> **Current support:** Invoices (PDF)
> **Coming soon:** Receipts, Bank Statements, Purchase Orders, Tax Documents, Payroll

## Tech Stack

- **Backend:** Python 3.14+, FastAPI, SQLAlchemy, asyncpg
- **Frontend:** Next.js, TypeScript, Tailwind CSS
- **Database:** PostgreSQL (via Supabase)
- **Payments:** Stripe
- **OCR:** EasyOCR, PyMuPDF
- **Excel:** OpenPyXL, Pandas

## Project Structure

```
docufin/
├── backend/
│   ├── app/
│   │   ├── api/          # API route handlers
│   │   ├── models/       # SQLAlchemy database models
│   │   ├── services/     # Business logic services
│   │   ├── utils/        # Utility functions
│   │   ├── config.py     # Application configuration
│   │   └── main.py       # FastAPI application entry point
│   └── requirements.txt  # Python dependencies
├── frontend/             # Next.js application
├── database/             # Database migrations
├── docs/                 # Documentation
├── tests/                # Test suite
├── .env                  # Environment variables (gitignored)
├── .env.example          # Environment variables template
├── setup.ps1             # Windows setup script
└── setup.sh              # Unix/Mac setup script
```

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 18+ (for frontend development)
- PostgreSQL (or Supabase account)

### Setup

#### Windows (PowerShell)

```powershell
.\setup.ps1
```

#### macOS / Linux

```bash
chmod +x setup.sh
./setup.sh
```

### Manual Setup

1. **Clone the repository**

```bash
git clone https://github.com/ahmedsei/invoice_pdf_to_excel.git
cd invoice_pdf_to_excel
```

2. **Create and activate virtual environment**

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

3. **Install backend dependencies**

```bash
pip install -r backend/requirements.txt
```

4. **Configure environment variables**

```bash
cp .env.example .env
# Edit .env with your configuration values
```

5. **Start the backend server**

```bash
uvicorn backend.app.main:app --reload --port 8000
```

6. **Start the frontend development server**

```bash
cd frontend
npm install
npm run dev
```

7. **Open the application**

Visit [http://localhost:3000](http://localhost:3000)

## Development Workflow

### Backend

```bash
# Activate virtual environment
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # macOS/Linux

# Start development server with hot reload
uvicorn backend.app.main:app --reload --port 8000

# Run tests
pytest tests/

# Run tests with coverage
pytest tests/ --cov=backend/app
```

### Frontend

```bash
cd frontend

# Start development server
npm run dev

# Build for production
npm run build

# Lint
npm run lint
```

### Environment Variables

Copy `.env.example` to `.env` and configure:

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://...` |
| `STRIPE_SECRET_KEY` | Stripe API secret key | `sk_test_...` |
| `STRIPE_PUBLISHABLE_KEY` | Stripe publishable key | `pk_test_...` |
| `SECRET_KEY` | Application secret key | `change-me-in-production` |
| `DEBUG` | Debug mode | `true` |
| `MAX_UPLOAD_SIZE_MB` | Max upload file size | `20` |

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API health check |
| GET | `/health` | Health check for monitoring |
| POST | `/api/v1/extract` | Upload and process a financial document |
| POST | `/api/v1/export` | Generate Excel file from processed data |
| GET | `/api/v1/download/{job_id}` | Download generated Excel file |
| POST | `/api/v1/users` | Create or identify a user |
| GET | `/api/v1/users/{user_id}/usage` | Get user usage statistics |
| POST | `/api/v1/payments/create-checkout` | Create Stripe checkout session |

## Roadmap

- [x] Invoice PDF processing
- [ ] Receipt processing
- [ ] Bank statement processing
- [ ] Purchase order processing
- [ ] Tax document processing
- [ ] Payroll document processing
- [ ] Batch document processing
- [ ] Team collaboration features
- [ ] API access for integrations

## License

MIT
