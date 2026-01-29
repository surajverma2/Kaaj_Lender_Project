# Lender Matching Platform

A production-quality fintech application that parses lender credit policies, evaluates loan applications against those policies, and ranks lenders by fit score.

## Features

- **Lender Policy Management**: Extensible rule engine supporting 19+ credit policy criteria
- **Loan Application CRUD**: Complete application management with business, guarantor, and credit data
- **Intelligent Matching Engine**: Evaluates applications against all lender programs with fit scoring (0-100)
- **Underwriting Workflow**: Automated matching with detailed reasoning for eligibility decisions
- **Modern UI**: Clean, professional fintech interface built with React + TypeScript + TailwindCSS

## Tech Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: PostgreSQL (local installation)
- **ORM**: SQLAlchemy + Alembic migrations
- **Validation**: Pydantic schemas
- **Testing**: Pytest

### Frontend
- **Framework**: React 18 + TypeScript
- **Build Tool**: Vite
- **Styling**: TailwindCSS (light theme, clean fintech aesthetic)
- **State Management**: React Query + Zustand
- **Routing**: React Router v6
- **Tables**: TanStack Table
- **Forms**: React Hook Form + Zod

## Project Structure

```
Project_Bus/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI application
│   │   ├── config.py               # Settings
│   │   ├── db/
│   │   │   ├── base.py             # SQLAlchemy base
│   │   │   ├── session.py          # DB session
│   │   │   └── seeds/              # Seed data with lender policies
│   │   ├── models/                 # Database models
│   │   ├── schemas/                # Pydantic schemas
│   │   ├── routers/                # API endpoints
│   │   ├── services/
│   │   │   ├── rule_engine.py      # Extensible rule evaluation
│   │   │   ├── matching_service.py # Lender matching logic
│   │   │   └── underwriting_service.py # Workflow orchestration
│   │   └── utils/
│   ├── alembic/                    # Database migrations
│   ├── tests/                      # Pytest tests
│   ├── requirements.txt            # Python dependencies
│   └── .env.example                # Environment variables template
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── layout/             # Sidebar, Header, AppLayout
│   │   │   ├── shared/             # Reusable components
│   │   │   └── ui/                 # UI primitives
│   │   ├── pages/
│   │   │   ├── Dashboard/
│   │   │   ├── Applications/
│   │   │   └── Lenders/
│   │   ├── services/               # API client
│   │   ├── types/                  # TypeScript types
│   │   └── main.tsx
│   └── package.json
├── scripts/
│   ├── create_db.sql               # Database setup script
│   ├── reset_db.sql                # Database reset script
│   └── seed_data.sh                # Seed lender policies
├── setup.sh                        # Automated setup script
└── README.md
```

## Quick Start

### Prerequisites

- **Python 3.10+**: [Download Python](https://www.python.org/downloads/)
- **Node.js 18+**: [Download Node.js](https://nodejs.org/)
- **PostgreSQL 15+**: [Download PostgreSQL](https://www.postgresql.org/download/)

#### Install PostgreSQL

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

**macOS:**
```bash
brew install postgresql@15
brew services start postgresql@15
```

**Windows:**
Download and install from [PostgreSQL Downloads](https://www.postgresql.org/download/windows/)

### Automated Setup

Run the setup script to automatically configure everything:

```bash
chmod +x setup.sh
./setup.sh
```

This will:
1. Check prerequisites
2. Create PostgreSQL database and user
3. Set up Python virtual environment
4. Install backend dependencies
5. Run database migrations
6. Seed lender policies
7. Install frontend dependencies

### Manual Setup

If you prefer manual setup or the automated script fails:

#### 1. Database Setup

Create the database and user:

```bash
# Run as postgres superuser
sudo -u postgres psql -f scripts/create_db.sql
```

Or manually:

```bash
sudo -u postgres psql
```

```sql
CREATE USER lender_user WITH PASSWORD 'lender_pass_2026';
CREATE DATABASE lender_matching OWNER lender_user;
GRANT ALL PRIVILEGES ON DATABASE lender_matching TO lender_user;
\c lender_matching
GRANT ALL ON SCHEMA public TO lender_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO lender_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO lender_user;
\q
```

#### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env if you changed database credentials

# Run migrations
alembic upgrade head

# Seed lender policies
python -m app.db.seeds.lender_policies
```

#### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install
```

### Running the Application

#### Start Backend

```bash
cd backend
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uvicorn app.main:app --reload
```

Backend will be available at:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

#### Start Frontend (in a new terminal)

```bash
cd frontend
npm run dev
```

Frontend will be available at: http://localhost:5173

## Configuration

### Environment Variables

Backend `.env` file:

```env
DATABASE_URL=postgresql://lender_user:lender_pass_2026@localhost:5432/lender_matching
SECRET_KEY=8kN9mP2qR5tU7wX0zA3cF6hJ9lM2nQ5sT8vY1bD4eG7jK0mN3pR6
ENVIRONMENT=development
DEBUG=True
```

Frontend `.env` file:

```env
VITE_API_URL=http://localhost:8000/api
```

### Database Credentials

- **Database**: `lender_matching`
- **User**: `lender_user`
- **Password**: `lender_pass_2026`
- **Host**: `localhost`
- **Port**: `5432`

## Lender Policies

The platform includes pre-loaded policies from 3 lenders:

### 1. Citizens Bank - Equipment Finance Program 2025
- **Tier 1**: $75K max, 2+ years in business, 700+ Transunion, homeownership required
- **Tier 2 Start-up**: $50K max, start-ups welcome, 700+ Transunion
- **Tier 2 Non-Homeowner**: $50K max, no homeownership requirement
- **Excluded**: California

### 2. Advantage+ Financing - Non-Trucking up to $75K
- **Requirements**: 3+ years experience, 680+ FICO, 660+ PayNet
- **Loan Range**: $10K - $75K, max 60 months
- **Down Payment**: 10% (20% for start-ups)

### 3. Falcon Equipment Finance - Credit Tiers A/B/C
- **Tier A**: Best rates, 680+ FICO, 660+ PayNet, 3+ years
- **Tier B**: Good rates, 660+ FICO, 640+ PayNet
- **Tier C**: Fair rates, 640+ FICO, 2+ years
- **Industry Caps**: Trucking $180K, Commercial $250K, Manufacturing $350K

## API Endpoints

### Applications
- `GET /api/applications` - List applications
- `POST /api/applications` - Create application
- `GET /api/applications/{id}` - Get application details
- `PUT /api/applications/{id}` - Update application
- `DELETE /api/applications/{id}` - Delete application

### Lenders
- `GET /api/lenders` - List lenders
- `POST /api/lenders` - Create lender
- `GET /api/lenders/{id}` - Get lender with programs
- `GET /api/lenders/{lender_id}/programs` - List programs
- `GET /api/lenders/programs/{program_id}` - Get program with rules
- `POST /api/lenders/programs/{program_id}/rules` - Create rule

### Underwriting
- `POST /api/underwriting/start` - Start underwriting workflow
- `GET /api/underwriting/runs/{run_id}` - Get run status
- `GET /api/underwriting/runs/{run_id}/results` - Get match results

## Testing

### Backend Tests

```bash
cd backend
source .venv/bin/activate
pytest tests/ -v --cov=app
```

### Test Coverage
- Rule engine evaluators
- Matching service fit score calculation
- Underwriting workflow

## Development Commands

### Database Management

**Reset database:**
```bash
sudo -u postgres psql -f scripts/reset_db.sql
cd backend
alembic upgrade head
python -m app.db.seeds.lender_policies
```

**Create new migration:**
```bash
cd backend
alembic revision --autogenerate -m "description"
alembic upgrade head
```

**Reseed data:**
```bash
./scripts/seed_data.sh
```

### Backend Development

**Run with auto-reload:**
```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Run tests:**
```bash
pytest tests/ -v
pytest tests/ --cov=app --cov-report=html
```

### Frontend Development

**Run dev server:**
```bash
cd frontend
npm run dev
```

**Build for production:**
```bash
npm run build
npm run preview
```

**Lint:**
```bash
npm run lint
```

## UI Design Principles

- **Clean & Professional**: Modern fintech aesthetic, no flashy gradients
- **Light Theme**: Slate/gray neutrals with indigo primary accent
- **Typography**: Inter font family
- **Spacing**: Generous whitespace, consistent 4px grid
- **Components**: Rounded-2xl cards, subtle shadows, soft borders
- **Status Badges**: Color-coded (green=eligible, red=ineligible, blue=running)

## Rule Engine

The platform supports 19 extensible rule types:

**Credit Scores**: MIN_FICO, MIN_PAYNET, MIN_TRANSUNION

**Business Criteria**: MIN_YEARS_IN_BUSINESS, MIN_REVENUE, MIN_TRADELINES

**Loan Criteria**: LOAN_AMOUNT_RANGE, TERM_RANGE, MAX_LTV, MIN_DOWN_PAYMENT

**Equipment Criteria**: EQUIPMENT_TYPE_ALLOWED, EQUIPMENT_AGE_MAX

**Geographic/Industry**: STATE_ALLOWED, STATE_EXCLUDED, INDUSTRY_EXCLUDED

**Credit History**: NO_BANKRUPTCY, NO_CHARGEOFF, MAX_DELINQUENCIES, HOMEOWNERSHIP_REQUIRED

## Fit Score Algorithm

Score range: 0-100

**Components**:
- **Required Rules** (60%): Percentage of required rules passed
- **Preferred Rules** (20%): Percentage of preferred rules passed
- **Weighted Score** (20%): Weighted pass rate based on rule weights

## Troubleshooting

### PostgreSQL Connection Issues

**Error: "connection refused"**
```bash
# Check if PostgreSQL is running
sudo systemctl status postgresql

# Start PostgreSQL
sudo systemctl start postgresql
```

**Error: "authentication failed"**
- Verify credentials in `.env` match database user
- Check `pg_hba.conf` for authentication method

### Backend Issues

**Error: "ModuleNotFoundError"**
```bash
# Ensure virtual environment is activated
source .venv/bin/activate
pip install -r requirements.txt
```

**Error: "alembic.util.exc.CommandError"**
```bash
# Reset database and run migrations
sudo -u postgres psql -f scripts/reset_db.sql
alembic upgrade head
```

### Frontend Issues

**Error: "Cannot find module"**
```bash
# Reinstall dependencies
rm -rf node_modules package-lock.json
npm install
```

## License

Proprietary - All rights reserved

## Contact

For questions or support, contact the development team.
