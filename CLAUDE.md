# ShieldScan

## What This Is
Web vulnerability scanner with a Next.js frontend and FastAPI backend. Performs 12 passive security checks (HTTP headers, TLS, CORS, cookies, DNS, etc.) against target URLs and produces actionable security reports with scores.

## Tech Stack
- **Backend**: FastAPI 0.109, Python 3.11, async SQLAlchemy 2.0, PostgreSQL 16, Redis 7
- **Frontend**: Next.js 14 (App Router), TypeScript 5, Tailwind CSS
- **Auth**: JWT tokens (python-jose), bcrypt password hashing
- **Scanner**: httpx (async HTTP), dnspython (DNS checks), arq (background jobs)
- **Payments**: Stripe (one-time checkout), reportlab (PDF reports)
- **Infra**: Docker Compose for local dev

## Project Structure
```
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── api/v1/              # auth.py, scans.py, billing.py, deps.py
│   │   ├── core/                # config, database, security, redis, limiter
│   │   ├── models/              # User, Scan, Finding, Payment (SQLAlchemy)
│   │   ├── schemas/             # Pydantic v2 request/response
│   │   ├── services/            # Business logic
│   │   ├── scanner/             # Real scanning engine (12 checks)
│   │   └── workers.py           # arq background scan jobs
│   ├── alembic/                 # DB migrations
│   └── tests/
├── frontend/
│   ├── app/                     # Next.js pages
│   ├── components/              # React components
│   └── lib/                     # API client, auth context, types
└── docker-compose.yml
```

## Running Locally
```bash
cp .env.example .env
docker-compose up -d
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

## Database
```bash
cd backend && alembic upgrade head
alembic revision --autogenerate -m "description"
```

## Testing
```bash
cd backend && pytest -v
cd frontend && npm run build
```

## Key APIs
| Endpoint | Purpose |
|----------|---------|
| `POST /api/v1/auth/register` | User registration |
| `POST /api/v1/auth/login` | JWT login |
| `POST /api/v1/auth/refresh` | Token refresh |
| `GET /api/v1/auth/me` | Current user profile + tier |
| `POST /api/v1/scans` | Create scan (quota-checked) |
| `GET /api/v1/scans` | List scans |
| `GET /api/v1/scans/{id}` | Scan detail + findings (gated) |
| `GET /api/v1/scans/{id}/report` | PDF report download (pro) |
| `GET /api/v1/scans/{id}/stream` | SSE progress stream |
| `POST /api/v1/billing/checkout` | Stripe checkout session |
| `POST /api/v1/billing/webhook` | Stripe webhook handler |
| `GET /api/v1/billing/status` | User billing status |

## Billing (Freemium)
- Free tier: 3 scans/month, findings visible but fix code + evidence locked
- Pro tier ($49 one-time): unlimited scans, framework-specific fixes, PDF reports, raw evidence
- Stripe Checkout for payments, webhook for fulfillment
- Stripe config optional — scanner works without Stripe configured

## Security
- SSRF protection: blocks private IPs, localhost, Docker internal networks
- JWT with JTI revocation via Redis blacklist
- Rate limiting: 10 scans/hour per user, 5 login attempts/min
- Non-root Docker containers
- All secrets via .env (production validation on startup)
- Scan timeouts: 10s per check, 120s total
- Stripe webhook signature verification
