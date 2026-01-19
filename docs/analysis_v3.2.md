# SalesCommand v3.2 — Repo & Feature Analysis

This document is based on a direct read of the v3.2 codebase.

## 1) What the system is

SalesCommand is a Sales Intelligence / Sales Operations platform built around:
- **FastAPI + MongoDB** backend
- **React** frontend
- **Odoo ERP/CRM integration** (accounts, opportunities, activities, users, departments, invoices)
- An **enterprise Data Lake** (raw → canonical → serving)
- A **CQRS read-model layer** to support “manager visibility” (subordinate opportunity visibility, etc.)

## 2) Key architecture patterns

### 2.1 Data Lake (Raw → Canonical → Serving)
The backend maintains a data lake with:
- **Raw zone**: source payloads as received from Odoo and other integrations
- **Canonical zone**: normalized records mapped to the platform’s canonical schema
- **Serving zone**: denormalized/read-optimized views consumed by the UI

Supporting services:
- `services/data_lake/manager.py` and `data_lake/manager.py`
- `/api/data-lake/*` endpoints (browse/health)

### 2.2 Integration Registry + Odoo Sync Pipeline
Odoo integration is treated as a first-class integration:
- Configure/test connection
- Fetch field lists for models
- Maintain entity mappings + field mappings
- Run sync jobs (manual + scheduled)
- Optionally accept webhook events

Supporting code:
- `routes/integrations.py`
- `routes/webhooks.py`
- `services/odoo/*` and `integrations/odoo/*`
- `sync_engine/*` (worker, pipelines)

### 2.3 CQRS + Projections for manager visibility
To ensure managers can see their team’s pipeline without huge runtime joins, the app builds “read models”:
- `user_profiles` projection: hierarchy, department, role
- `user_access_matrix` projection: precomputed “who can see who”
- `opportunity_view` projection: opportunities enriched with `visible_to_user_ids`
- `activity_view` projection: activities enriched, categorized
- `dashboard_metrics` projection: per-user aggregated dashboard metrics

Supporting code:
- `event_store/*`
- `projections/*`
- `api/v2_dashboard.py`, `api/v2_activities.py`

### 2.4 RBAC (roles, permissions, data scopes)
RBAC is implemented with:
- Roles (e.g., super_admin, sales_director, account_manager, presales)
- Permissions per module/action
- Data scope rules: `all | team | own`

Supporting code:
- `services/rbac/service.py`
- `routes/admin.py` + `routes/config.py`

## 3) Feature inventory (frontend)

React routing (`frontend/src/App.js`) exposes these primary screens:

### Public
- `/login`
- `/pending-approval` (Microsoft SSO users that need admin approval)

### Main (protected)
- `/dashboard` — CQRS v2 dashboard (manager rollups, pipeline, activities)
- `/accounts` — accounts list
- `/opportunities` — opportunities list/kanban
- `/invoices` — receivables/invoices
- `/activity` — activity timeline
- `/goals` — goals & progress
- `/teams` — team management
- `/portfolios` — portfolio dashboarding
- `/initiatives` — initiatives tracking
- `/kpis` — KPIs management
- `/target-progress` — target progress report
- `/field-mapping` — field mapping UI
- `/data-lake` — data lake browsing
- `/my-outlook` — Microsoft 365 emails/calendar
- `/admin` — admin panel (users/roles + integration hub + targets + configs)
- `/profile` — user profile

**Odoo Integration Hub** (inside `/admin?tab=integrations`) provides:
- API config + test connection
- Field mapping (manual + AI assist)
- Webhooks config + status
- Data lake stats & health
- Sync trigger + job history

## 4) Feature inventory (backend modules)

Below is a “feature → backend module” mapping.

### 4.1 Authentication & user session
- Email/password login + refresh
- `/auth/me` user profile
- Microsoft OAuth completion + approval flow
- Optional “relink Odoo user” functionality

Code:
- `routes/auth.py`
- `services/auth/jwt_handler.py`

### 4.2 Admin & audit
- Permissions CRUD
- Roles CRUD
- Department CRUD
- Users CRUD + approve/reject pending
- Bulk role/department assignment
- Admin logs (errors, sessions, API calls)

Code:
- `routes/admin.py`
- `routes/admin_logs.py`

### 4.3 Sales domain
- Opportunities CRUD, stage changes, probability calculation
- Activities CRUD + stats + completion
- Accounts list/create + 360 view
- Receivables / invoice list
- KPI CRUD
- Incentive calculator
- Commission templates

Code:
- `routes/sales.py`

### 4.4 Goals, teams, portfolios, initiatives
- Goals CRUD + progress updates + assign-to-team
- Team CRUD + members
- Portfolio dashboards
- Initiative progress & status

Code:
- `routes/goals.py`, `routes/teams.py`, `routes/portfolios.py`, `routes/initiatives.py`

### 4.5 Config (business & UI config)
- Widget registry, navigation items
- Role definitions (UI + permissions)
- User dashboard layout
- Service lines, pipeline stages
- Blue sheet weights
- Targets + progress report

Code:
- `routes/config.py`

### 4.6 Integrations & Odoo
- Integration registry
- Odoo config/test
- Entity/field mappings
- Sync trigger, status, logs
- Schema drift detection
- Background sync controls
- Webhook ingestion

Code:
- `routes/integrations.py`
- `routes/webhooks.py`
- `services/odoo/*`, `integrations/odoo/*`, `sync_engine/*`

### 4.7 CQRS v2 Dashboard
- Dashboard summary metrics
- Opportunities list with access enforcement
- User profile
- Hierarchy tree
- Activities summary

Code:
- `api/v2_dashboard.py`, `api/v2_activities.py`
- `projections/*`

## 5) Function sets (API contracts)

The full endpoint list is auto-extracted into:
- `docs/endpoint_inventory.md`

Most important “frontend-critical” groups:

### Auth (identity)
- `POST /api/auth/login`
- `POST /api/auth/refresh`
- `GET  /api/auth/me`
- `GET  /api/auth/microsoft/config`
- `POST /api/auth/microsoft/complete`

### Dashboard v2
- `GET /api/v2/dashboard/`
- `GET /api/v2/dashboard/opportunities`
- `GET /api/v2/dashboard/users/profile`
- `GET /api/v2/dashboard/users/hierarchy`

### Activities v2
- `GET /api/v2/activities/`
- `GET /api/v2/activities/dashboard-summary`
- `GET /api/v2/activities/{activity_id}`

### Integrations (Odoo)
- `POST /api/integrations/odoo/configure`
- `POST /api/integrations/odoo/test`
- `GET  /api/integrations/odoo/fields/{model}`
- `POST /api/integrations/odoo/sync-all`
- `POST /api/integrations/odoo/sync/{mapping_id}`
- `GET  /api/integrations/odoo/sync-logs`
- `GET  /api/integrations/odoo/data-lake-stats`
- `GET  /api/integrations/odoo/schema-drift`

### Data lake
- `GET /api/data-lake/health`
- `GET /api/data-lake/raw`
- `GET /api/data-lake/canonical`
- `GET /api/data-lake/serving`

### Sales domain
- `GET /api/opportunities`
- `GET /api/opportunities/kanban`
- `GET /api/opportunities/{opp_id}`
- `PATCH /api/opportunities/{opp_id}/stage`
- `GET /api/accounts`
- `GET /api/accounts/{account_id}/360`
- `GET /api/activities`
- `POST /api/activities`
- `PATCH /api/activities/{activity_id}/complete`
- `GET /api/receivables`

## 6) Data model / collections (Mongo)

The repo uses MongoDB heavily. Major collections include:

### Identity & RBAC
- `users`
- `refresh_tokens` (if enabled)
- `roles`, `permissions`, `departments`

### Config
- `widgets` (dashboard widgets registry)
- `navigation_items`
- `user_dashboard_layouts`
- `service_lines`
- `pipeline_stages`
- `bluesheet_weights`
- `targets`, `role_targets`

### Data lake
- `data_lake_raw`
- `data_lake_canonical`
- `data_lake_serving`

### Integrations
- `integrations` (registry + configs)
- `integration_mappings`
- `sync_jobs`, `sync_logs`, `sync_schedules`
- `webhook_events`

### CQRS / projections
- `events`
- `user_profiles`
- `user_access_matrix`
- `opportunity_view`
- `activity_view`
- `dashboard_metrics`

### Sales domain extras
- `commission_templates`
- `kpis`
- `goals`, `teams`, `portfolios`, `initiatives`

## 7) Key end-to-end flows

### 7.1 Configure Odoo → sync → dashboard
1. Admin configures Odoo connection (`/integrations/odoo/configure`)
2. Admin tests connection (`/integrations/odoo/test`)
3. System defines/updates entity mappings + field mappings
4. Sync job runs (manual trigger, scheduled, or webhook)
5. Sync writes Raw zone records
6. Field mapper creates Canonical records
7. Serving zone built for fast UI access
8. CQRS projections rebuilt (access matrix + opportunity visibility)
9. Dashboard queries read projections + serving zone

### 7.2 Manager visibility
1. User profile projection builds a hierarchy (manager/subordinate)
2. Access matrix projection precomputes visibility
3. Opportunity projection stamps `visible_to_user_ids` for each opportunity
4. Dashboard uses a single query filtered by visibility

## 8) Codebase inconsistencies (what causes “AI-generated instability”)

The codebase contains multiple overlapping implementations for some concerns:

- **Duplicate Data Lake managers**: `data_lake/*` and `services/data_lake/*`
- **Duplicate Odoo connectors/pipelines**: `services/odoo/*` and `integrations/odoo/*`
- Some unused or legacy API modules under `api/` that are not mounted by the main server
- Some endpoints contain unreachable code blocks / early returns (artifact of iterative generation)

These are solvable by enforcing:
- single source of truth per subsystem
- contract tests + CI
- module ownership boundaries (per microservice)

## 9) Microservices mapping

A minimal, safe microservices split that keeps the UI unchanged:

- **identity-service**: `/api/auth/*`
- **admin-service**: `/api/admin/*`, `/api/admin-logs/*`
- **config-service**: `/api/config/*`
- **integrations-service**: `/api/integrations/*`, `/api/webhooks/*`, `/api/ai-mapping/*`
- **datalake-service**: `/api/data-lake/*`
- **sales-service**: `/api/opportunities*`, `/api/accounts*`, `/api/activities*`, `/api/goals*`, `/api/teams*`, etc.
- **dashboard-service**: `/api/v2/dashboard/*`, `/api/v2/activities/*`, `/api/integrations/cqrs/*`
- **personal-service**: `/api/my/*`
- **worker**: background sync

An Nginx API gateway routes requests by path.

This repo implements that scaffold in `services/*`.
