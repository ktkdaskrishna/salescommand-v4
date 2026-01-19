# Endpoint Inventory (extracted from code)

> Note: Some routers are mounted with an additional prefix in `server.py` or in the microservice entrypoints (e.g. `/api/v2/dashboard`).

## routes/admin.py
- Router prefix in file: `/admin`

- `GET   ` `/admin/permissions`
- `POST  ` `/admin/permissions`
- `DELETE` `/admin/permissions/{perm_id}`
- `GET   ` `/admin/permissions/{module}`
- `GET   ` `/admin/roles`
- `GET   ` `/admin/roles/{role_id}`
- `POST  ` `/admin/roles`
- `PUT   ` `/admin/roles/{role_id}`
- `DELETE` `/admin/roles/{role_id}`
- `GET   ` `/admin/webhooks/status`
- `GET   ` `/admin/sync/config`
- `POST  ` `/admin/sync/config`
- `POST  ` `/admin/sync/trigger`
- `GET   ` `/admin/llm/config`
- `POST  ` `/admin/llm/config`
- `POST  ` `/admin/llm/test`
- `GET   ` `/admin/departments`
- `POST  ` `/admin/departments`
- `PUT   ` `/admin/departments/{dept_id}`
- `GET   ` `/admin/users`
- `GET   ` `/admin/users/{user_id}`
- `POST  ` `/admin/users`
- `PUT   ` `/admin/users/{user_id}`
- `POST  ` `/admin/users/{user_id}/approve`
- `POST  ` `/admin/users/{user_id}/reject`
- `PATCH ` `/admin/users/{user_id}/assign-role`
- `POST  ` `/admin/users/cleanup-inconsistent`
- `POST  ` `/admin/users/{user_id}/relink`
- `DELETE` `/admin/users/{user_id}`
- `POST  ` `/admin/users/bulk-assign-role`
- `POST  ` `/admin/users/bulk-assign-department`
- `GET   ` `/admin/me/permissions`
- `POST  ` `/admin/sync-odoo-departments`
- `POST  ` `/admin/sync-odoo-users`
- `POST  ` `/admin/sync-azure-users`

## routes/admin_logs.py
- Router prefix in file: `/admin/logs`

- `GET   ` `/admin/logs/errors`
- `GET   ` `/admin/logs/sessions`
- `GET   ` `/admin/logs/session/{session_id}`
- `POST  ` `/admin/logs/errors/{error_id}/resolve`
- `GET   ` `/admin/logs/api-calls`
- `GET   ` `/admin/logs/stats`

## routes/auth.py
- Router prefix in file: `/auth`

- `POST  ` `/auth/register`
- `POST  ` `/auth/login`
- `GET   ` `/auth/me`
- `POST  ` `/auth/refresh`
- `GET   ` `/auth/users`
- `GET   ` `/auth/microsoft/config`
- `POST  ` `/auth/microsoft/complete`
- `POST  ` `/auth/relink-odoo`

## routes/config.py
- Router prefix in file: `/config`

- `GET   ` `/config/widgets`
- `GET   ` `/config/navigation-items`
- `GET   ` `/config/roles`
- `GET   ` `/config/roles/{role_id}`
- `POST  ` `/config/roles`
- `PUT   ` `/config/roles/{role_id}`
- `DELETE` `/config/roles/{role_id}`
- `GET   ` `/config/user/dashboard`
- `PUT   ` `/config/user/dashboard`
- `DELETE` `/config/user/dashboard`
- `GET   ` `/config/user/navigation`
- `GET   ` `/config/service-lines`
- `POST  ` `/config/service-lines`
- `PUT   ` `/config/service-lines/{line_id}`
- `GET   ` `/config/pipeline-stages`
- `PUT   ` `/config/pipeline-stages/{stage_id}`
- `POST  ` `/config/pipeline-stages`
- `GET   ` `/config/bluesheet-weights`
- `PUT   ` `/config/bluesheet-weights`
- `GET   ` `/config/role-targets`
- `POST  ` `/config/role-targets`
- `PUT   ` `/config/role-targets/{target_id}`
- `DELETE` `/config/role-targets/{target_id}`
- `GET   ` `/config/user-targets/{user_id}`
- `GET   ` `/config/target-progress-report`
- `GET   ` `/config/targets`
- `POST  ` `/config/targets`
- `PUT   ` `/config/targets/{target_id}`
- `DELETE` `/config/targets/{target_id}`

## routes/data_lake.py
- Router prefix in file: `/data-lake`

- `GET   ` `/data-lake/health`
- `GET   ` `/data-lake/raw`
- `GET   ` `/data-lake/canonical`
- `GET   ` `/data-lake/serving`
- `GET   ` `/data-lake/serving/{entity_type}`

## routes/goals.py
- Router prefix in file: `/goals`

- `GET   ` `/goals/{goal_id}`
- `PUT   ` `/goals/{goal_id}`
- `DELETE` `/goals/{goal_id}`
- `PATCH ` `/goals/{goal_id}/progress`
- `GET   ` `/goals/team/subordinates`
- `POST  ` `/goals/assign-to-team`
- `GET   ` `/goals/summary/stats`

## routes/initiatives.py
- Router prefix in file: `/initiatives`

- `GET   ` `/initiatives/{initiative_id}/progress`
- `PATCH ` `/initiatives/{initiative_id}/status`

## routes/integrations.py
- Router prefix in file: `/integrations`

- `GET   ` `/integrations/`
- `GET   ` `/integrations/{integration_type}`
- `POST  ` `/integrations/odoo/configure`
- `POST  ` `/integrations/odoo/test`
- `GET   ` `/integrations/odoo/fields/{model}`
- `POST  ` `/integrations/ms365/configure`
- `POST  ` `/integrations/ms365/test`
- `POST  ` `/integrations/odoo/sync-departments`
- `POST  ` `/integrations/odoo/sync-users`
- `POST  ` `/integrations/odoo/sync-all`
- `POST  ` `/integrations/odoo/sync/{mapping_id}`
- `GET   ` `/integrations/odoo/sync-logs`
- `GET   ` `/integrations/odoo/preview/{mapping_id}`
- `GET   ` `/integrations/odoo/schema-drift`
- `GET   ` `/integrations/odoo/health`
- `PUT   ` `/integrations/odoo/mappings/{mapping_id}/fields`
- `GET   ` `/integrations/departments`
- `GET   ` `/integrations/mappings/{integration_type}/{entity_type}`
- `POST  ` `/integrations/mappings/{integration_type}`
- `POST  ` `/integrations/mappings/{integration_type}/auto-map`
- `GET   ` `/integrations/odoo/data-lake-stats`
- `POST  ` `/integrations/sync/{integration_type}`
- `GET   ` `/integrations/sync/status`
- `POST  ` `/integrations/user-sync/refresh`
- `GET   ` `/integrations/background-sync/status`
- `POST  ` `/integrations/background-sync/trigger`
- `POST  ` `/integrations/background-sync/start`
- `POST  ` `/integrations/background-sync/stop`
- `GET   ` `/integrations/background-sync/health`
- `GET   ` `/integrations/sync/logs`
- `GET   ` `/integrations/sync/{job_id}`

## routes/personal.py
- Router prefix in file: `/my`

- `GET   ` `/my/emails`
- `POST  ` `/my/emails/sync`
- `GET   ` `/my/calendar`
- `POST  ` `/my/calendar/sync`
- `GET   ` `/my/connection-status`

## routes/portfolios.py
- Router prefix in file: `/portfolios`

- `GET   ` `/portfolios/{portfolio_id}/dashboard`

## routes/sales.py
- Router prefix in file: *(none)*

- `POST  ` `/opportunities`
- `GET   ` `/opportunities`
- `GET   ` `/opportunities/kanban`
- `GET   ` `/opportunities/{opp_id}`
- `PUT   ` `/opportunities/{opp_id}`
- `PATCH ` `/opportunities/{opp_id}/stage`
- `GET   ` `/stage-transitions`
- `POST  ` `/opportunities/{opp_id}/calculate-probability`
- `GET   ` `/dashboard/stats`
- `GET   ` `/sales-metrics/{user_id}`
- `POST  ` `/incentive-calculator`
- `GET   ` `/commission-templates`
- `POST  ` `/users/{user_id}/commission-template`
- `POST  ` `/commission-templates`
- `GET   ` `/search`
- `GET   ` `/activities`
- `GET   ` `/activities/stats`
- `GET   ` `/activities/opportunity/{opp_id}`
- `POST  ` `/activities`
- `GET   ` `/opportunities/{opp_id}/messages`
- `PATCH ` `/activities/{activity_id}/complete`
- `PATCH ` `/activities/{activity_id}/status`
- `GET   ` `/accounts`
- `POST  ` `/accounts`
- `GET   ` `/config/llm`
- `PUT   ` `/config/llm`
- `GET   ` `/kpis`
- `POST  ` `/kpis`
- `PUT   ` `/kpis/{kpi_id}`
- `DELETE` `/kpis/{kpi_id}`
- `GET   ` `/dashboard/real`
- `GET   ` `/receivables`
- `GET   ` `/opportunities/real`
- `GET   ` `/accounts/real`
- `GET   ` `/accounts/{account_id}/360`
- `GET   ` `/sync-status`

## routes/teams.py
- Router prefix in file: `/teams`

- `GET   ` `/teams/{team_id}`
- `PUT   ` `/teams/{team_id}`
- `POST  ` `/teams/{team_id}/members`
- `DELETE` `/teams/{team_id}/members/{user_id}`
- `GET   ` `/teams/my-teams`

## routes/webhooks.py
- Router prefix in file: `/webhooks`

- `POST  ` `/webhooks/odoo`
- `GET   ` `/webhooks/status`

## api/ai_mapping.py
- Router prefix in file: `/ai-mapping`

- `POST  ` `/ai-mapping/suggest`
- `GET   ` `/ai-mapping/canonical-schema/{entity_type}`
- `GET   ` `/ai-mapping/canonical-schemas`

## api/auth_ms365.py
- Router prefix in file: `/auth/ms365`

- `GET   ` `/auth/ms365/config`
- `GET   ` `/auth/ms365/login`
- `GET   ` `/auth/ms365/callback`
- `POST  ` `/auth/ms365/token/refresh`
- `POST  ` `/auth/ms365/token/validate`

## api/cqrs_sync_api.py
- Router prefix in file: *(none)*

- `POST  ` `/sync/trigger`
- `GET   ` `/sync/{job_id}`
- `POST  ` `/rebuild-access-matrix`
- `POST  ` `/rebuild-opportunity-visibility`
- `GET   ` `/health`

## api/dashboard.py
- Router prefix in file: `/dashboard`

- `GET   ` `/dashboard/overview`
- `GET   ` `/dashboard/stats`
- `GET   ` `/dashboard/pipeline`
- `GET   ` `/dashboard/activity-feed`
- `GET   ` `/dashboard/kpis`
- `GET   ` `/dashboard/leaderboard`
- `GET   ` `/dashboard/my-accounts`
- `GET   ` `/dashboard/my-opportunities`
- `GET   ` `/dashboard/my-activities`
- `POST  ` `/dashboard/refresh`
- `GET   ` `/dashboard/team-rollup`
- `GET   ` `/dashboard/department-rollup`

## api/data_lake.py
- Router prefix in file: `/data-lake`

- `GET   ` `/data-lake/health`
- `GET   ` `/data-lake/stats`
- `GET   ` `/data-lake/entities/{entity_type}`
- `GET   ` `/data-lake/entities/{entity_type}/{entity_id}`
- `GET   ` `/data-lake/audit-trail`
- `POST  ` `/data-lake/integrity-check/{entity_type}`

## api/salesforce.py
- Router prefix in file: `/salesforce`

- `POST  ` `/salesforce/config`
- `GET   ` `/salesforce/config`
- `POST  ` `/salesforce/test-connection`
- `POST  ` `/salesforce/sync`
- `GET   ` `/salesforce/objects`
- `GET   ` `/salesforce/field-mappings/{entity_type}`

## api/sync.py
- Router prefix in file: `/sync`

- `GET   ` `/sync/status`
- `POST  ` `/sync/trigger`
- `GET   ` `/sync/jobs`
- `GET   ` `/sync/jobs/{job_id}`
- `POST  ` `/sync/jobs/{job_id}/cancel`
- `GET   ` `/sync/history`
- `POST  ` `/sync/replay/{batch_id}`
- `GET   ` `/sync/schedules`
- `POST  ` `/sync/schedules`

## api/v2_activities.py
- Router prefix in file: *(none)*

- `GET   ` `/`
- `GET   ` `/dashboard-summary`
- `GET   ` `/{activity_id}`

## api/v2_dashboard.py
- Router prefix in file: *(none)*

- `GET   ` `/`
- `GET   ` `/opportunities`
- `GET   ` `/users/profile`
- `GET   ` `/users/hierarchy`
