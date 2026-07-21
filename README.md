# Invoice PDF → Excel Extractor

A privacy-first SaaS application that converts invoice PDFs into structured Excel spreadsheets using intelligent PDF parsing and OCR. Built with FastAPI, Next.js, PostgreSQL, and Stripe, the platform processes invoices in real time without permanently storing uploaded documents.

## Tech Stack

- **Backend:** Python 3.14+, FastAPI, SQLAlchemy, asyncpg
- **Frontend:** Next.js, TypeScript, Tailwind CSS
- **Database:** PostgreSQL (via Supabase)
- **Payments:** Stripe
- **OCR:** EasyOCR, PyMuPDF
- **Excel:** OpenPyXL, Pandas

## Project Structure

```
invoice_pdf_to_excel/
├── backend/
│   ├── app/
│   │   ├── api/          # API route handlers
│   │   ├── models/       # SQLAlchemy database models
│   │   ├── services/     # Business logic services
│   │   ├── utils/        # Utility functions
│   │   ├── config.py     # Application configuration
│   │   └── main.py       # FastAPI application entry point
│   └── requirements.txt  # Python dependencies
├── frontend/             # Next.js application (coming soon)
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

6. **Open the API documentation**

Visit [http://localhost:8000/docs](http://localhost:8000/docs)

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

## License

MIT
