# GoPulse

GoPulse is a Go application for collecting microservice logs, checking HTTP
service availability, storing monitoring data in SQLite, and displaying a
live dashboard.

## Features

- Authenticated log ingestion and JSON validation
- Persistent log and service-health records in SQLite
- Periodic HTTP health probes
- REST endpoints for logs, health status, and statistics
- Browser dashboard with live refresh
- Dockerfile for local container builds

Health checks measure HTTP reachability and response status; they are not deep
application or dependency diagnostics.

## Run locally

```powershell
Set-Location .\code
go run .
```

Open <http://localhost:8080>.

## Test

```powershell
Set-Location .\code
go test ./...
```

## Docker

Run these commands from `code\`:

```powershell
docker build -t gopulse .
docker run --rm -p 8080:8080 -v gopulse-data:/data `
  -e GOPULSE_API_KEY=replace-with-your-key gopulse
```

See [code/README.md](code/README.md) for API routes and configuration.

## Deliverables

- [Capstone presentation](presentation/GoPulse_Capstone_Presentation.pptx)
- [Final report](report/GoPulse_Capstone_Final_Report.pdf)
- [Application source and setup](code/)
