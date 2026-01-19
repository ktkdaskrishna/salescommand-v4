# Deployment guide (production)

This repo supports **single-origin** deployment:
- the **gateway** container serves the React SPA
- the gateway proxies all backend requests under `/api/*`

This is the simplest way to run the app in production with the fewest CORS problems.

---

## 1) Environment variables

### Required
Set these in your production environment (Docker, Kubernetes, etc.):

- `APP_ENV=production`
- `JWT_SECRET=<strong-random>`
- `CORS_ORIGINS=https://your-domain.com`
- `MONGO_URL=<mongodb-uri>`
- `DB_NAME=salesintel`

### Recommended
- `REDIS_URL=<redis-uri>` (for background jobs)
- `UVICORN_WORKERS=2` (increase based on CPU)
- `LOG_LEVEL=info`
- `SYNC_INTERVAL_MINUTES=5`

### Secrets management
Do not commit `.env`.
Use one of:
- Docker secrets
- Kubernetes Secrets
- a managed secret store (AWS Secrets Manager, Azure Key Vault, GCP Secret Manager)

---

## 2) Docker Compose (single host)

On the server:

```bash
# copy your prod env values
cp .env.example .env

# edit .env and set APP_ENV=production and strong JWT_SECRET

# start
docker compose up -d --build

# check
docker compose ps
```

App:
- `http://<server>:8000/` (or behind TLS at your domain)

---

## 3) TLS / Ingress

This repo intentionally keeps TLS **outside** the gateway container.
Recommended patterns:
- Cloud load balancer terminates TLS and forwards to gateway (HTTP)
- Kubernetes ingress terminates TLS and forwards to gateway service
- A dedicated edge proxy (Traefik / Caddy / Nginx) terminates TLS

---

## 4) Scaling

### Stateless services
All FastAPI services are stateless and can be horizontally scaled.
In Kubernetes, scale Deployments for:
- `sales`
- `dashboard`
- `integrations`

### Worker
Run exactly **one** `worker` instance per environment (it schedules background sync).

### MongoDB
Use a managed Mongo cluster in production.
Make sure backups and monitoring are enabled.

---

## 5) Observability (recommended add-ons)

- Centralized logs: Loki, ELK
- Metrics: Prometheus + Grafana
- Tracing: OpenTelemetry + Tempo/Jaeger
- Error reporting: Sentry

---

## 6) Rollout strategy

A safe approach:
1) Deploy v4 in parallel
2) Point a test environment UI at it
3) Run parity checks (key endpoints + workflows)
4) Cutover DNS/ingress to the new gateway
5) Keep the old stack available for rollback until stable
