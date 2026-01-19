# SalesCommand - Technical PRD and Migration Checklist

**Version:** 1.0  
**Date:** 2026-01-19  
**Baseline:** `sales` v3.2 (FastAPI monolith + React SPA + MongoDB + Redis)  
**Target:** Microservices v4.0 (API-compatible, deterministic Odoo wrapper)  

---

## 0) Glossary

- **Odoo**: Source ERP/CRM system for accounts (res.partner), opportunities (crm.lead), activities (mail.activity), invoices/AR (account.move), users/employees (res.users/hr.employee), and departments.
- **Data lake**: Three-zone storage pattern:
  - **Raw zone**: unmodified source records
  - **Canonical zone**: normalized platform schema
  - **Serving zone**: UI-optimized denormalized records
- **CQRS**: Command Query Responsibility Segregation. In v3.2, dashboard and activity timeline reads are served from projections/read models.
- **Read model / projection**: Precomputed collection(s) for fast UI queries (eg `opportunity_view`, `dashboard_metrics`).
- **RBAC**: Role-Based Access Control.

---

## 1) Product definition

### 1.1 Problem statement
The current v3.2 implementation delivers key functionality, but it is hard to evolve and operate because:
- Multiple overlapping integration/mapper/data-lake implementations exist in parallel.
- Odoo entity shapes are not consistently normalized, causing UI and projection instability.
- Responsibilities are mixed (integration, domain logic, admin, analytics) inside one FastAPI deployment.

### 1.2 Product goal
Build a **simple, stable Odoo wrapper** that reproduces v3.2 behavior and UI expectations, but with:
- Clear service boundaries (microservices)
- One canonical Odoo ingestion path
- Deterministic data contracts
- Strict API compatibility for the existing frontend

### 1.3 Success metrics
Operational metrics (must be measurable):
- **API p95 latency**
  - Read endpoints (dashboard/opportunities/accounts/activities): p95 <= 250ms (excluding first load cold start)
  - Admin/integration endpoints: p95 <= 500ms
- **Sync reliability**
  - Scheduled sync success rate >= 99%
  - Sync jobs are idempotent (re-running does not duplicate records)
- **Data correctness**
  - No duplicate entities in serving zone for the same `(entity_type, odoo_id)`
  - Soft delete behavior correct: removed Odoo records are marked inactive in serving and excluded from default reads
- **Operability**
  - Every sync job has a correlation id and logs retrievable by job id
  - Health checks for each service and dependency

### 1.4 Non-goals
- Redesigning the product UX beyond parity with v3.2.
- Replacing Odoo as the system of record.
- Multi-tenant support (unless explicitly added later).
- Building new AI features beyond what v3.2 already exposes (AI mapping and any existing AI helpers).

---

## 2) Users, roles, and access model

### 2.1 Personas
- **Super Admin**: configure integrations, field mappings, RBAC, and system settings.
- **Executive**: high-level pipeline visibility, KPIs, and team performance.
- **Sales Manager**: visibility into team pipeline + activities; drill-down into subordinate opportunities.
- **Salesperson / Account Manager**: manage assigned opportunities and accounts, view activity tasks, receivables.

### 2.2 Access rules (baseline parity)
- JWT-authenticated access for all non-login routes.
- RBAC enforced in backend:
  - Admin-only endpoints require `is_super_admin` or explicit admin role.
  - Manager visibility is driven by the **hierarchy/access matrix** read model.
- Default filtering:
  - Non-admin users only see records they are permitted to see.
  - Deleted/inactive records are excluded unless explicitly requested.

### 2.3 Identity invariants (must hold in v4)
- A single authoritative `user_id` is used across:
  - JWT subject
  - RBAC
  - CQRS projections
  - Audit logs
  - All ownership/visibility checks

---

## 3) Scope - screen and feature inventory

The v3.2 frontend is a React SPA with the following primary routes (parity scope):

### 3.1 Authentication
- `/login`
- `/pending-approval`

### 3.2 Core sales experience
- `/dashboard` (CQRS v2 SalesDashboard)
- `/accounts` (list + account 360)
- `/opportunities` (list + stage updates + probability)
- `/activity` (activity timeline)
- `/invoices` (receivables)

### 3.3 Planning and performance
- `/goals`
- `/teams`
- `/portfolios`
- `/initiatives`
- `/kpis`
- `/target-progress`

### 3.4 Integrations and system operations
- `/integrations`
- `/field-mapping`
- `/data-lake`
- `/admin`
- `/my-outlook`
- `/profile`

---

## 4) Functional requirements (module-by-module)

> Format: **What it is**, **User flows**, **APIs**, **Data**, **Acceptance criteria**.

### 4.1 Authentication and sessions

**What it is**
- Email/password login and MS365 SSO integration.
- JWT access token + refresh.
- Pending approval workflow for new SSO users.

**User flows**
1. User opens `/login` and authenticates.
2. If user is pending approval, they are redirected to `/pending-approval`.
3. Approved users land on `/dashboard`.

**APIs (must keep)**
- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/auth/refresh`
- `GET /api/auth/microsoft/config`
- `POST /api/auth/microsoft/complete`
- `POST /api/auth/relink-odoo`

**Data**
- `users` collection stores:
  - `id` (app user id)
  - `email`, `name`
  - `approval_status` (approved/pending/rejected)
  - `role_ids` and/or `is_super_admin`
  - Odoo link fields: `odoo_user_id`, `odoo_employee_id` (if used)

**Acceptance criteria**
- Login returns a JWT that works on subsequent `/api/auth/me` calls.
- Pending users cannot access protected routes and are redirected.
- Refresh token works and rotates or renews access tokens without re-login.
- Relinking Odoo user updates the user record and is reflected in data visibility.

---

### 4.2 RBAC, admin management, and audit logs

**What it is**
- Admin UI and APIs to manage users, roles, permissions, and departments.
- System audit logging for API calls, errors, and sessions.

**User flows**
- Admin creates roles/permissions.
- Admin creates or approves users, assigns roles/departments.
- Admin reviews system logs and resolves errors.

**APIs (must keep)**
- User/role/permission/department APIs under `/api/admin/*`
- Admin logs under `/api/admin/logs/*`

**Data**
- `roles`, `permissions`, `departments`, `users`
- Admin logs collections (eg `api_call_logs`, `system_errors`, session logs)

**Acceptance criteria**
- Only admin users can call admin endpoints.
- Role/permission changes apply to subsequent requests without requiring deploy.
- Every API request can be traced to a session/user via logs.

---

### 4.3 Odoo integration hub

**What it is**
- Configure and verify Odoo connectivity.
- Discover fields for Odoo models.
- Manage field mappings (manual and AI-assisted).
- Trigger sync jobs and view sync logs.

**User flows**
1. Admin enters Odoo connection settings and tests connection.
2. Admin selects entity type and builds field mapping.
3. Admin runs preview to validate mapping.
4. Admin triggers sync and monitors logs.

**APIs (must keep)**
- Integration endpoints under `/api/integrations/*` and Odoo-specific endpoints:
  - `/api/integrations/odoo/configure`, `/test`, `/health`
  - `/api/integrations/odoo/fields/{model}`
  - `/api/integrations/odoo/preview/{mapping_id}`
  - `/api/integrations/odoo/sync/{mapping_id}`, `/sync-all`
  - `/api/integrations/odoo/sync-logs`
- Background sync endpoints:
  - `/api/integrations/background-sync/status`
  - `/api/integrations/background-sync/trigger`
  - `/api/integrations/background-sync/start`, `/stop` (if kept)

**Data**
- `integrations` (connection config metadata; secrets must not be stored in plaintext)
- `field_mappings` or equivalent mapping collection
- `sync_jobs`, `sync_logs` (job status and logs)
- `schema_drift_log`

**Acceptance criteria**
- Connection test reliably reports success/failure with actionable error messages.
- Field discovery returns stable field metadata for requested Odoo model.
- Mapping preview returns sample transformed records.
- Sync job produces raw, canonical, and serving records with job id and correlation id.
- Sync logs are queryable by time range and job id.

---

### 4.4 Data lake viewer

**What it is**
- Admin-facing inspection of data lake zones for debugging and data QA.

**APIs (must keep)**
- `GET /api/data-lake/raw`
- `GET /api/data-lake/canonical`
- `GET /api/data-lake/serving`
- `GET /api/data-lake/serving/{entity_type}`
- `GET /api/data-lake/health`

**Acceptance criteria**
- Raw/canonical/serving endpoints return paginated results.
- Entities are filterable by `entity_type` and `odoo_id`.
- Records show metadata: source, sync_job_id, last_updated, is_active.

---

### 4.5 Sales dashboard (CQRS v2)

**What it is**
- The primary dashboard surface used by all users.
- Provides metrics and an opportunity list.
- Provides manager visibility into subordinate pipelines.

**User flows**
- User opens `/dashboard` and sees pipeline metrics.
- User views opportunity list.
- Manager sees subordinate list and aggregated metrics.
- User can trigger manual sync.
- User selects an opportunity to open the detail panel.

**APIs (must keep)**
- `GET /api/v2/dashboard/`
- `GET /api/v2/dashboard/opportunities`
- `GET /api/v2/dashboard/users/hierarchy`
- `GET /api/v2/dashboard/users/profile`
- `POST /api/integrations/cqrs/sync/trigger`

**Data**
- `dashboard_metrics` read model
- `opportunity_view` read model
- `user_profiles`, `user_access_matrix` read models

**Acceptance criteria**
- Dashboard loads without calling Odoo directly (reads from projections/serving).
- Manager view shows subordinates and includes team opportunities.
- Manual sync triggers a job and dashboard refresh shows updated values.

---

### 4.6 Opportunities

**What it is**
- Opportunity list, detail, stage updates, probability calculation.
- Opportunity detail includes activities and Odoo chatter messages.

**User flows**
- User views opportunity list.
- User updates stage.
- User opens detail panel and sees overview + activities + messages.
- User runs probability calculation.

**APIs (must keep)**
- `GET /api/opportunities`
- `GET /api/opportunities/{opp_id}`
- `PATCH /api/opportunities/{opp_id}/stage`
- `POST /api/opportunities/{opp_id}/calculate-probability`
- `GET /api/opportunities/{opp_id}/messages`
- `GET /api/opportunities/kanban` (if used by UI)

**Data**
- Opportunities in serving zone: `data_lake_serving` with `entity_type = opportunity`.
- Read model: `opportunity_view`.
- Local overlays (optional): probability results, tags, notes.

**Acceptance criteria**
- Opportunity list matches dashboard opportunity list for the same user scope.
- Stage update is validated and persists (either in Odoo or as local overlay, but must be consistent).
- Messages endpoint returns deterministic shape and ordering.

---

### 4.7 Accounts and Account 360

**What it is**
- Accounts list and Account 360 view summarizing pipeline, activities, receivables.

**APIs (must keep)**
- `GET /api/accounts`
- `GET /api/accounts/{account_id}/360`

**Data**
- Accounts in serving zone: `data_lake_serving` with `entity_type = account`.

**Acceptance criteria**
- Account list returns name and key summary fields used by UI.
- Account 360 aggregates opportunities, invoices, and activities consistently.

---

### 4.8 Activities

**What it is**
- Activity timeline and activity completion/status updates.

**APIs (must keep)**
- `GET /api/activities`
- `GET /api/activities/opportunity/{opp_id}`
- `PATCH /api/activities/{activity_id}/complete`
- `PATCH /api/activities/{activity_id}/status`
- `GET /api/v2/activities/` (timeline)
- `GET /api/v2/activities/{activity_id}`

**Data**
- Activities in serving zone: `data_lake_serving` with `entity_type = activity` (if used).
- Read model: `activity_view`.

**Acceptance criteria**
- Activity timeline respects access matrix and date filters.
- Completing an activity updates the record consistently and is reflected after refresh.

---

### 4.9 Invoices / receivables

**What it is**
- Receivables list from Odoo.

**APIs (must keep)**
- `GET /api/receivables`

**Data**
- Invoices in serving zone: `data_lake_serving` with `entity_type = invoice`.

**Acceptance criteria**
- Receivables endpoint returns required financial fields (total, residual, status, due date).

---

### 4.10 Goals, teams, portfolios, initiatives

**What it is**
- Planning layer: teams, goals, portfolios, initiatives.

**APIs (must keep)**
- Goals under `/api/goals/*`
- Teams under `/api/teams/*`
- Portfolios under `/api/portfolios/*`
- Initiatives under `/api/initiatives/*`

**Acceptance criteria**
- CRUD operations work with role constraints.
- Team membership updates affect subordinate/team filters where applicable.

---

### 4.11 KPI platform and incentives

**What it is**
- KPI definitions and tracking.
- Commission templates and incentive calculations.

**APIs (must keep)**
- KPI endpoints under `/api/kpis*`
- Commission templates under `/api/commission-templates*`
- `POST /api/incentive-calculator`

**Acceptance criteria**
- KPI list and KPI calculations match baseline.
- Incentive calculator returns deterministic outputs given the same inputs.

---

### 4.12 MS365 personal (My Outlook)

**What it is**
- User-level connector for emails and calendar.

**APIs (must keep)**
- `GET /api/my/connection-status`
- `GET /api/my/emails`
- `POST /api/my/emails/sync`
- `GET /api/my/calendar`
- `POST /api/my/calendar/sync`

**Acceptance criteria**
- Connection status reflects whether tokens exist and are valid.
- Sync endpoints populate stored views of email/calendar.

---

### 4.13 Webhooks (Odoo)

**What it is**
- Odoo -> platform webhooks for change/deletion events.

**APIs (must keep)**
- `POST /api/webhooks/odoo`
- `GET /api/webhooks/status`

**Acceptance criteria**
- Webhook endpoint validates signature/secret if enabled.
- Deletion events mark serving and read models inactive quickly.

---

## 5) Data requirements

### 5.1 Canonical entity contract (v4 must define and enforce)

For each entity type below, define a canonical schema. The platform must guarantee:
- stable field names
- stable data types
- stable id strategy

**Minimum canonical entity list**
- User
- Department
- Team
- Account
- Contact
- Opportunity
- Activity
- Invoice
- Goal
- KPI
- Commission template

### 5.2 Identifier strategy

- **Odoo id**: integer id from Odoo model.
- **Platform id**: string uuid used internally.
- Serving zone records must include both:
  - `odoo_id` (source)
  - `serving_id` or `id` (platform)

**Uniqueness constraint**
- Unique index on `(entity_type, odoo_id)` in serving.

### 5.3 Data lake zone guarantees

**Raw zone**
- Stores unmodified source records with:
  - `entity_type`, `source`, `odoo_model`, `odoo_id`
  - `raw` payload
  - `fetched_at`, `sync_job_id`, `checksum`

**Canonical zone**
- Stores normalized entity shape and extracted relationships.

**Serving zone**
- Stores UI-friendly denormalized documents for fast reads.
- Has `is_active` soft delete flag.

### 5.4 Soft delete and deletion propagation

Default behavior:
- When a record is deleted in Odoo, the platform must mark the serving record as `is_active = false`.
- Default list endpoints exclude inactive records.

Deletion latency targets:
- Via polling: up to sync interval
- Via webhook: near real-time

### 5.5 Data quality and schema drift

The integration service must:
- detect schema drift (missing fields, type changes)
- log drift events with enough detail to fix mappings
- allow admins to re-map and re-sync

### 5.6 Audit logging requirements

Every sync job and webhook must store:
- `correlation_id`
- `triggered_by` (user id or system)
- `source` (odoo polling, webhook, admin trigger)
- start/end timestamps
- error stack (if any)

---

## 6) API requirements

### 6.1 Compatibility contract
The existing React frontend expects the same base path and paths:
- Base: `/api/*`

**v4 requirement:**
- The API gateway MUST expose the same route paths as v3.2.
- Response shapes must remain backward compatible.

### 6.2 Standard response conventions
- Errors are JSON with:
  - `detail` (human readable)
  - `code` (stable internal code)
  - `correlation_id` (if available)

### 6.3 Pagination
For list endpoints, standardize on:
- `limit`, `offset` or `cursor`
- `total` and `items` in response

### 6.4 Idempotency
For sync triggers and write endpoints, accept:
- `Idempotency-Key` header
- If repeated with same key, returns same job id/result.

---

## 7) Target architecture (microservices)

### 7.1 Service decomposition (recommended)

1) **api-gateway**
- Single external entrypoint.
- Routes `/api/*` paths to internal services.
- Performs auth verification (or delegates to identity service).

2) **identity-service**
- Auth, JWT, MS365 SSO, session.
- User records and approval status.

3) **admin-service**
- Roles/permissions/departments.
- Admin logs and error management.

4) **config-service**
- Pipeline stages, targets, navigation, widgets, bluesheet config.

5) **integrations-service**
- Odoo connector + mapping config + sync jobs.
- Webhook handling.
- Schema drift logs.

6) **datalake-service**
- Raw/canonical/serving zone query APIs.

7) **sales-service**
- Accounts/opportunities/activities/receivables.
- KPI + incentive calculator.
- Goals/teams/portfolios/initiatives (or split to planning-service).

8) **dashboard-service**
- CQRS read APIs: `/api/v2/dashboard/*` and `/api/v2/activities/*`.
- CQRS sync triggers.

9) **worker-service**
- Background scheduled sync and projection rebuilds.

### 7.2 Communication patterns
- Synchronous REST inside the cluster for simple lookups.
- Asynchronous messaging for ingestion and projection updates:
  - Events emitted by integrations-service when entities change.
  - dashboard-service and sales-service update read models.

### 7.3 Data ownership
To minimize migration risk, start with a shared Mongo cluster but enforce logical boundaries:
- Separate databases per service OR strict collection namespaces.
- Later: physically split databases if needed.

### 7.4 Observability
Each service must expose:
- `/health` and `/api/health`
- structured logs (json)
- metrics (request counts, latency, job outcomes)
- traces (correlation id across services)

---

## 8) Non-functional requirements

### 8.1 Performance
- Dashboard initial load p95 <= 250ms (excluding cold start).
- Opportunity list p95 <= 300ms.
- Admin mapping preview p95 <= 1s for typical sample size.

### 8.2 Reliability
- Background sync continues even if a single entity fails (partial failure handling).
- Retries with exponential backoff for transient Odoo errors.
- Dead-letter queue/log for permanently failing records.

### 8.3 Security
- JWT secrets and all connector secrets stored in environment/secrets manager.
- CORS restricted in production.
- Admin endpoints protected by RBAC.
- Webhook endpoints protected by shared secret/signature.

### 8.4 Compliance / audit
- Immutable audit logs for sync, admin changes, and access events.

---

## 9) Testing strategy

### 9.1 Unit tests
- Per-service unit tests for:
  - mappers
  - authorization checks
  - calculation logic

### 9.2 Integration tests
- Odoo connector tests with mocked Odoo responses.
- Mongo persistence tests.

### 9.3 Contract tests
- Snapshot tests for key API endpoints (golden JSON outputs) to guarantee backward compatibility.

### 9.4 E2E UI tests and screenshots
- Playwright/Cypress flows:
  - login
  - dashboard load
  - open opportunity panel
  - integrations hub mapping preview
- Screenshot capture as a regression baseline.

---

## 10) Rollout strategy

### 10.1 Strangler pattern
- Keep the existing frontend unchanged.
- Place an API gateway in front.
- Route endpoints to the monolith initially.
- Migrate endpoints one group at a time to microservices.

### 10.2 Feature flags
- Per-endpoint routing flags in gateway.
- Dual-read comparison mode (shadow traffic) for dashboards.

### 10.3 Rollback
- Gateway routing reverts to monolith instantly.
- Keep monolith data writing disabled only after full cutover is stable.

---

## 11) Risks and mitigations

- **Risk: Data shape mismatch** between old and new services.
  - Mitigation: contract tests + snapshot comparisons + staging UAT.
- **Risk: Identity mismatch breaks access control.**
  - Mitigation: single identity service and shared user id across projections.
- **Risk: Odoo rate limits/timeouts** during full sync.
  - Mitigation: incremental sync, batching, backoff, job queue.

---

## 12) Migration checklist (detailed)

This checklist is designed to migrate from v3.2 to v4.0 with minimal downtime and high confidence.

### Phase 0 - Baseline and freeze
- [ ] Tag and archive v3.2 as the baseline release.
- [ ] Export current environment variables and secrets (do not store secrets in git).
- [ ] Generate and store an endpoint contract snapshot (golden JSON) for:
  - [ ] `/api/auth/me`
  - [ ] `/api/v2/dashboard/`
  - [ ] `/api/opportunities`
  - [ ] `/api/accounts`
  - [ ] `/api/integrations/odoo/health`
  - [ ] `/api/data-lake/serving/opportunity`
- [ ] Identify and document current Mongo collections and indexes.
- [ ] Confirm Odoo models used and required fields per entity.

**Exit criteria**
- [ ] Baseline snapshots exist and can be replayed in CI.

---

### Phase 1 - Platform foundation (gateway, identity, shared libs)
- [ ] Create new git repo (v4.0) with:
  - [ ] `services/` directory per microservice
  - [ ] `gateway/` (nginx or a small FastAPI/Node gateway)
  - [ ] shared library: auth middleware, logging helpers, correlation ids
- [ ] Implement gateway routing that initially sends all `/api/*` to monolith.
- [ ] Implement identity-service:
  - [ ] JWT issuance/refresh
  - [ ] `/api/auth/me`
  - [ ] MS365 config + completion
- [ ] Add CI pipeline:
  - [ ] lint
  - [ ] unit tests
  - [ ] contract tests harness

**Exit criteria**
- [ ] Gateway can switch between monolith and identity-service for auth endpoints.

---

### Phase 2 - Integrations-service extraction (Odoo wrapper core)
- [ ] Consolidate to ONE Odoo connector strategy (choose XML-RPC or JSON-RPC, not both).
- [ ] Implement integrations-service endpoints:
  - [ ] `/api/integrations/odoo/configure`
  - [ ] `/api/integrations/odoo/test`
  - [ ] `/api/integrations/odoo/health`
  - [ ] `/api/integrations/odoo/fields/{model}`
- [ ] Implement mapping CRUD:
  - [ ] store mapping definitions
  - [ ] mapping preview
  - [ ] schema drift detection and logging
- [ ] Implement sync jobs:
  - [ ] job id + correlation id
  - [ ] write raw zone
  - [ ] write canonical zone
  - [ ] write serving zone
  - [ ] soft delete support
- [ ] Implement webhook ingestion:
  - [ ] deletion webhook marks records inactive

**Exit criteria**
- [ ] Running sync produces identical serving records as v3.2 for a representative dataset.

---

### Phase 3 - Datalake-service extraction
- [ ] Implement datalake-service:
  - [ ] `/api/data-lake/raw`
  - [ ] `/api/data-lake/canonical`
  - [ ] `/api/data-lake/serving`
  - [ ] `/api/data-lake/serving/{entity_type}`
- [ ] Add pagination and filters.
- [ ] Ensure admin-only access if required.

**Exit criteria**
- [ ] Data lake viewer UI works against datalake-service through gateway.

---

### Phase 4 - Dashboard-service extraction (CQRS read side)
- [ ] Define event types for entity upserts/deletes.
- [ ] Build projection rebuild logic:
  - [ ] `user_profiles`
  - [ ] `user_access_matrix`
  - [ ] `opportunity_view`
  - [ ] `dashboard_metrics`
  - [ ] `activity_view`
- [ ] Implement dashboard-service endpoints:
  - [ ] `/api/v2/dashboard/*`
  - [ ] `/api/v2/activities/*`
  - [ ] `/api/integrations/cqrs/sync/trigger`
- [ ] Run shadow traffic comparisons:
  - [ ] compare metrics totals and opportunity counts between monolith and dashboard-service.

**Exit criteria**
- [ ] Dashboard UI matches baseline snapshots for admin and non-admin test users.

---

### Phase 5 - Sales-service extraction (domain APIs)
- [ ] Implement read endpoints:
  - [ ] `/api/opportunities`
  - [ ] `/api/accounts`
  - [ ] `/api/activities`
  - [ ] `/api/receivables`
- [ ] Implement write endpoints (if required by parity):
  - [ ] stage update
  - [ ] activity status/complete
  - [ ] probability calculation
- [ ] Decide writeback policy:
  - [ ] Option A: write back to Odoo (true wrapper)
  - [ ] Option B: local overlays only
- [ ] Add contract tests for each endpoint.

**Exit criteria**
- [ ] Opportunities page and opportunity detail panel work end-to-end.

---

### Phase 6 - Admin-service and Config-service extraction
- [ ] Move admin endpoints to admin-service.
- [ ] Move config endpoints to config-service.
- [ ] Ensure RBAC enforcement is consistent.

**Exit criteria**
- [ ] Admin panel and configuration screens work with v4 services.

---

### Phase 7 - Cutover and decommission
- [ ] Switch gateway routing so all `/api/*` traffic goes to v4 services.
- [ ] Keep monolith running in parallel as a rollback target.
- [ ] Monitor:
  - [ ] error rates
  - [ ] latency
  - [ ] sync success
  - [ ] data drift
- [ ] After stability is confirmed, disable monolith writes and then decommission.

**Exit criteria**
- [ ] v4 is the only active API backend.
- [ ] Monolith is archived and not receiving production traffic.

---

## Appendix A - Endpoint inventory by module (v3.2)

This is the route inventory extracted from the v3.2 backend source.

### api/ai_mapping.py
- GET /canonical-schema/{entity_type}
- GET /canonical-schemas
- POST /suggest

### api/auth_ms365.py
- GET /callback
- GET /config
- GET /login
- POST /token/refresh
- POST /token/validate

### api/cqrs_sync_api.py
- GET /health
- GET /sync/{job_id}
- POST /rebuild-access-matrix
- POST /rebuild-opportunity-visibility
- POST /sync/trigger

### api/dashboard.py (legacy dashboard)
- GET /activity-feed
- GET /department-rollup
- GET /kpis
- GET /leaderboard
- GET /my-accounts
- GET /my-activities
- GET /my-opportunities
- GET /overview
- GET /pipeline
- GET /stats
- GET /team-rollup
- POST /refresh

### api/data_lake.py (legacy data lake)
- GET /audit-trail
- GET /entities/{entity_type}
- GET /entities/{entity_type}/{entity_id}
- GET /health
- GET /stats
- POST /integrity-check/{entity_type}

### api/salesforce.py
- GET /config
- GET /field-mappings/{entity_type}
- GET /objects
- POST /config
- POST /sync
- POST /test-connection

### api/sync.py
- GET /history
- GET /jobs
- GET /jobs/{job_id}
- GET /schedules
- GET /status
- POST /jobs/{job_id}/cancel
- POST /replay/{batch_id}
- POST /schedules
- POST /trigger

### api/v2_activities.py
- GET /
- GET /dashboard-summary
- GET /{activity_id}

### api/v2_dashboard.py
- GET /
- GET /opportunities
- GET /users/hierarchy
- GET /users/profile

### odoo_routes.py (legacy overlap)
- GET /config
- GET /data-lake-stats
- GET /fields/{model}
- GET /mappings
- GET /mappings/{mapping_id}
- GET /preview/{mapping_id}
- GET /sync-logs
- POST /sync-all
- POST /sync-users
- POST /sync/{mapping_id}
- POST /test-connection
- POST /webhook/incoming
- PUT /config/connection
- PUT /mappings/{mapping_id}
- PUT /mappings/{mapping_id}/fields
- PUT /mappings/{mapping_id}/toggle

### routes/auth.py
- GET /me
- GET /microsoft/config
- GET /users
- POST /login
- POST /microsoft/complete
- POST /refresh
- POST /register
- POST /relink-odoo

### routes/admin.py
- GET /users
- GET /users/{user_id}
- POST /users
- PUT /users/{user_id}
- DELETE /users/{user_id}
- POST /users/{user_id}/approve
- POST /users/{user_id}/reject
- POST /users/{user_id}/relink
- PATCH /users/{user_id}/assign-role
- POST /users/bulk-assign-role
- POST /users/bulk-assign-department
- POST /users/cleanup-inconsistent
- GET /roles
- GET /roles/{role_id}
- POST /roles
- PUT /roles/{role_id}
- DELETE /roles/{role_id}
- GET /permissions
- GET /permissions/{module}
- POST /permissions
- DELETE /permissions/{perm_id}
- GET /departments
- POST /departments
- PUT /departments/{dept_id}
- GET /sync/config
- POST /sync/config
- POST /sync/trigger
- POST /sync-odoo-users
- POST /sync-odoo-departments
- POST /sync-azure-users
- GET /llm/config
- POST /llm/config
- POST /llm/test
- GET /webhooks/status

### routes/admin_logs.py
- GET /sessions
- GET /session/{session_id}
- GET /errors
- POST /errors/{error_id}/resolve
- GET /api-calls
- GET /stats

### routes/config.py
- GET /widgets
- GET /navigation-items
- GET /user/navigation
- GET /user/dashboard
- PUT /user/dashboard
- DELETE /user/dashboard
- GET /roles
- GET /roles/{role_id}
- POST /roles
- PUT /roles/{role_id}
- DELETE /roles/{role_id}
- GET /pipeline-stages
- POST /pipeline-stages
- PUT /pipeline-stages/{stage_id}
- GET /service-lines
- POST /service-lines
- PUT /service-lines/{line_id}
- GET /bluesheet-weights
- PUT /bluesheet-weights
- GET /targets
- POST /targets
- PUT /targets/{target_id}
- DELETE /targets/{target_id}
- GET /role-targets
- POST /role-targets
- PUT /role-targets/{target_id}
- DELETE /role-targets/{target_id}
- GET /user-targets/{user_id}
- GET /target-progress-report

### routes/integrations.py
- GET /
- GET /{integration_type}
- POST /sync/{integration_type}
- GET /sync/status
- GET /sync/logs
- GET /sync/{job_id}
- POST /user-sync/refresh
- POST /ms365/configure
- POST /ms365/test
- GET /departments
- GET /mappings/{integration_type}/{entity_type}
- POST /mappings/{integration_type}
- POST /mappings/{integration_type}/auto-map
- GET /odoo/health
- POST /odoo/test
- POST /odoo/configure
- GET /odoo/fields/{model}
- GET /odoo/schema-drift
- GET /odoo/preview/{mapping_id}
- PUT /odoo/mappings/{mapping_id}/fields
- POST /odoo/sync/{mapping_id}
- POST /odoo/sync-all
- POST /odoo/sync-users
- POST /odoo/sync-departments
- GET /odoo/sync-logs
- GET /odoo/data-lake-stats
- GET /background-sync/status
- GET /background-sync/health
- POST /background-sync/start
- POST /background-sync/stop
- POST /background-sync/trigger

### routes/data_lake.py
- GET /health
- GET /raw
- GET /canonical
- GET /serving
- GET /serving/{entity_type}

### routes/sales.py
- GET /dashboard/real
- GET /dashboard/stats
- GET /accounts
- GET /accounts/real
- POST /accounts
- GET /accounts/{account_id}/360
- GET /opportunities
- GET /opportunities/real
- GET /opportunities/kanban
- POST /opportunities
- GET /opportunities/{opp_id}
- PUT /opportunities/{opp_id}
- PATCH /opportunities/{opp_id}/stage
- POST /opportunities/{opp_id}/calculate-probability
- GET /opportunities/{opp_id}/messages
- GET /activities
- POST /activities
- GET /activities/opportunity/{opp_id}
- PATCH /activities/{activity_id}/complete
- PATCH /activities/{activity_id}/status
- GET /activities/stats
- GET /receivables
- GET /kpis
- POST /kpis
- PUT /kpis/{kpi_id}
- DELETE /kpis/{kpi_id}
- GET /commission-templates
- POST /commission-templates
- POST /users/{user_id}/commission-template
- POST /incentive-calculator
- GET /config/llm
- PUT /config/llm
- GET /sync-status
- GET /search
- GET /stage-transitions
- GET /sales-metrics/{user_id}

### routes/goals.py
- GET /{goal_id}
- PUT /{goal_id}
- DELETE /{goal_id}
- PATCH /{goal_id}/progress
- POST /assign-to-team
- GET /team/subordinates
- GET /summary/stats

### routes/teams.py
- GET /my-teams
- GET /{team_id}
- PUT /{team_id}
- POST /{team_id}/members
- DELETE /{team_id}/members/{user_id}

### routes/portfolios.py
- GET /{portfolio_id}/dashboard

### routes/initiatives.py
- GET /{initiative_id}/progress
- PATCH /{initiative_id}/status

### routes/personal.py
- GET /connection-status
- GET /emails
- POST /emails/sync
- GET /calendar
- POST /calendar/sync

### routes/webhooks.py
- GET /status
- POST /odoo

---

## Appendix B - Mongo collections referenced (v3.2)

This is a best-effort list of collections referenced in code (not necessarily all populated in every environment):
- users
- roles
- permissions
- departments
- teams, team_members
- goals
- initiatives
- portfolios
- kpis
- commission_templates
- incentives
- targets, role_targets, target_overrides
- integrations
- field_mappings
- sync_jobs, sync_logs, odoo_sync_logs, cqrs_sync_jobs
- webhook_events
- schema_drift_log
- data_lake_serving
- odoo_raw_data
- opportunity_view
- dashboard_metrics
- user_profiles
- user_access_matrix
- activity_view
- api_call_logs
- system_errors
- audit_log

---

## Appendix C - Environment variables (baseline v3.2)

Minimum env vars used by the baseline system:
- `MONGO_URL`
- `DB_NAME`
- `REDIS_URL`
- `JWT_SECRET`
- `JWT_ALGORITHM`
- `JWT_EXPIRATION_HOURS`
- `CORS_ORIGINS`
- `EMERGENT_LLM_KEY` (optional)
- `OPENAI_API_KEY` (optional)
- `AI_MODEL`
- `ODOO_URL`, `ODOO_DATABASE`, `ODOO_USERNAME`, `ODOO_API_KEY`
- `MS365_CLIENT_ID`, `MS365_CLIENT_SECRET`, `MS365_TENANT_ID`, `MS365_REDIRECT_URI`

