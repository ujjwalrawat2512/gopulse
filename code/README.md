# GoPulse

GoPulse is a Go REST application for collecting microservice telemetry, performing background HTTP health checks, calculating log statistics, and showing a live dashboard.

## Run locally

```powershell
cd C:\Users\USER\gopulse\code
go run .
```

Open `http://localhost:8080`.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `GOPULSE_PORT` | `8080` | HTTP server port |
| `GOPULSE_DB_PATH` | `gopulse.db` | SQLite database file |
| `GOPULSE_API_KEY` | `gopulse-demo-key` | API key for log ingestion |
| `GOPULSE_HEALTH_INTERVAL` | `5` | Probe interval in seconds |
| `GOPULSE_HEALTH_SERVICES` | Four demo URLs | Comma-separated `name=url` pairs |

Example:

```powershell
$env:GOPULSE_API_KEY="class-viva-key"
$env:GOPULSE_HEALTH_SERVICES="auth=http://localhost:8081/health,payments=http://localhost:8082/health"
go run .
```

## API

### POST `/api/logs`

Requires `X-API-Key` or `Authorization: Bearer ...`.

```json
{
  "service": "payment-gateway",
  "level": "ERROR",
  "message": "Payment request failed"
}
```

Returns `201 Created`.

### GET `/api/logs`

Returns up to 500 most recent logs.

### GET `/api/health`

Returns persisted health status for each configured service.

### GET `/api/stats`

Returns log totals, level counts, monitored service count, and engine status.

## Docker

```powershell
docker build -t gopulse .
docker run --rm -p 8080:8080 -v gopulse-data:/data -e GOPULSE_API_KEY=class-viva-key gopulse
```

## Tests

```powershell
go test ./...
go test -race ./...
```

## Workspace layout

- `code\` contains the Go application, its dependencies, tests, and Docker setup.
- `presentation\` contains the capstone slide deck.
- `report\` contains the final report and its local generator script.
