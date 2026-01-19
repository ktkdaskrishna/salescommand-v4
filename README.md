# SalesCommand v4 - Production-Ready Microservices Build

This repo is a **production-ready rebuild** of your `sales` v3.2 application as:
- **FastAPI microservices** (domain-separated)
- an **Nginx gateway** that serves the React SPA and proxies `/api/*`
- a **worker** that bootstraps the database and runs the Odoo background sync

## What changed vs the scaffold

### Production improvements
- ✅ **Single origin deployment**: the React UI is built into static assets and served by the gateway.
  - UI: `/`
  - APIs: `/api/...`
  - This removes most CORS issues.
- ✅ **Multi-stage Docker builds**: smaller, safer images.
- ✅ **Non-root Python containers**
- ✅ **Healthchecks** on all HTTP services
- ✅ **DB index initialization only once** (worker), not in every service
- ✅ Dev + Prod compose files

---

## Services

All services expose an internal FastAPI server on port `8000`.
The gateway routes paths so the frontend remains compatible with v3.2.

| Service | Responsibility | Routes (behind gateway) |
|---|---|---|
| **identity** | Auth, refresh, `/auth/me`, Microsoft SSO completion | `/api/auth/*` |
| **admin** | Users, roles, permissions, approvals, admin logs | `/api/admin/*`, `/api/admin-logs/*` |
| **config** | Pipeline config, widgets/nav, targets, bluesheet weights | `/api/config/*` |
| **integrations** | Odoo hub, mapping, sync, webhooks, AI mapping | `/api/integrations/*`, `/api/webhooks/*`, `/api/ai-mapping/*`, `/api/odoo/*` |
| **datalake** | Data-lake browse APIs | `/api/data-lake/*` |
| **sales** | Opportunities, accounts, activities, invoices/receivables, goals/teams/etc | `/api/opportunities*`, `/api/accounts*`, `/api/activities*`, ... |
| **dashboard** | CQRS v2 dashboard + v2 activities read models | `/api/v2/dashboard/*`, `/api/v2/activities/*`, `/api/integrations/cqrs/*` |
| **personal** | MS365 user-scoped APIs | `/api/my/*` |
| **worker** | DB bootstrap + Odoo background sync scheduler | no HTTP |
| **gateway** | SPA + API gateway | `/` + `/api/*` |

---

## Production run (Docker)

1) Create env file:

```bash
cp .env.example .env
```

2) **IMPORTANT**: set strong secrets in `.env`:
- `JWT_SECRET` (do not leave as `change-me`)
- set `CORS_ORIGINS` to your real domain (or keep `*` only for testing)

3) Start:

```bash
docker compose up --build
```

4) Open:
- App + API Gateway: `http://localhost:8000/`
- Gateway health: `http://localhost:8000/healthz`

### Default bootstrap credentials (fresh DB)
The worker will create a default superadmin only if there are no users.

- Email: `superadmin@salescommand.com`
- Password: `demo123`

Override via env:
- `BOOTSTRAP_SUPERADMIN_EMAIL`
- `BOOTSTRAP_SUPERADMIN_PASSWORD`
- `BOOTSTRAP_SUPERADMIN_NAME`

---

## Development run (hot reload)

Use the dev compose (keeps the CRA dev server on port 3000):

```bash
docker compose -f docker-compose.dev.yml up --build
```

Open:
- UI: `http://localhost:3000`
- API gateway: `http://localhost:8000/api/health`

---

## Deployment notes

- Put the `gateway` container behind a real edge load balancer / ingress (TLS termination).
- Scale services horizontally (stateless) as needed.
- For a full production setup, add:
  - centralized logging (ELK / Loki)
  - metrics (Prometheus + Grafana)
  - tracing (OpenTelemetry)
  - per-service DB separation (optional)

---

## Screenshots automation

See `tools/screenshots/` for a Playwright script that can log in and capture every major screen.

