# Deployment

## Local Docker Deployment

1. Copy `.env.example` to `.env`.
2. Replace placeholder database passwords and `JWT_SECRET`.
3. Run:

```bash
docker compose up -d --build
```

4. Confirm services:

```bash
docker compose ps
curl http://localhost:8093/actuator/health
```

## Volumes

The Compose stack defines:

- `mysql_data` for MySQL persistence
- `uploads` for uploaded media persistence

Back up both volumes before upgrades.

## Production Notes

- Use strong database credentials and a strong JWT secret.
- Restrict `CORS_ALLOWED_ORIGINS` to approved frontend origins.
- Put the frontend and backend behind HTTPS in production.
- Review upload size limits and storage backup policy before enabling public uploads.
