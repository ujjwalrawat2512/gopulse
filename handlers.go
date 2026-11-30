package main

import (
	"encoding/json"
	"net/http"
	"strings"
	"time"
)

func (app *App) handleLogs(w http.ResponseWriter, r *http.Request) {
	switch r.Method {
	case http.MethodPost:
		if !app.authorized(r) {
			writeError(w, http.StatusUnauthorized, "A valid API key is required")
			return
		}
		var entry LogEntry
		decoder := json.NewDecoder(r.Body)
		decoder.DisallowUnknownFields()
		if err := decoder.Decode(&entry); err != nil {
			writeError(w, http.StatusBadRequest, "Invalid JSON payload")
			return
		}
		entry.Service = strings.TrimSpace(entry.Service)
		entry.Level = strings.ToUpper(strings.TrimSpace(entry.Level))
		entry.Message = strings.TrimSpace(entry.Message)
		if entry.Service == "" || entry.Message == "" {
			writeError(w, http.StatusBadRequest, "service and message are required")
			return
		}
		if entry.Level != "INFO" && entry.Level != "WARN" && entry.Level != "ERROR" {
			writeError(w, http.StatusBadRequest, "level must be INFO, WARN, or ERROR")
			return
		}
		entry.Timestamp = time.Now().UTC()
		result, err := app.db.Exec(
			`INSERT INTO logs(service, level, message, timestamp) VALUES (?, ?, ?, ?)`,
			entry.Service, entry.Level, entry.Message, entry.Timestamp.Format(time.RFC3339Nano),
		)
		if err != nil {
			writeError(w, http.StatusInternalServerError, "Could not persist log")
			return
		}
		entry.ID, _ = result.LastInsertId()
		writeJSON(w, http.StatusCreated, map[string]any{
			"status": "SUCCESS", "message": "Log ingested successfully", "log": entry,
		})
	case http.MethodGet:
		rows, err := app.db.Query(`SELECT id, service, level, message, timestamp FROM logs ORDER BY id DESC LIMIT 500`)
		if err != nil {
			writeError(w, http.StatusInternalServerError, "Could not retrieve logs")
			return
		}
		defer rows.Close()
		logs := make([]LogEntry, 0)
		for rows.Next() {
			var entry LogEntry
			var timestamp string
			if err := rows.Scan(&entry.ID, &entry.Service, &entry.Level, &entry.Message, &timestamp); err != nil {
				writeError(w, http.StatusInternalServerError, "Could not read logs")
				return
			}
			entry.Timestamp, _ = time.Parse(time.RFC3339Nano, timestamp)
			logs = append(logs, entry)
		}
		writeJSON(w, http.StatusOK, logs)
	default:
		writeError(w, http.StatusMethodNotAllowed, "Method not allowed")
	}
}

func (app *App) handleHealth(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		writeError(w, http.StatusMethodNotAllowed, "Method not allowed")
		return
	}
	rows, err := app.db.Query(`SELECT service_name, status, last_checked FROM service_status ORDER BY service_name`)
	if err != nil {
		writeError(w, http.StatusInternalServerError, "Could not retrieve health statuses")
		return
	}
	defer rows.Close()
	statuses := make(map[string]ServiceStatus)
	for rows.Next() {
		var status ServiceStatus
		var timestamp string
		if err := rows.Scan(&status.ServiceName, &status.Status, &timestamp); err != nil {
			writeError(w, http.StatusInternalServerError, "Could not read health statuses")
			return
		}
		status.LastChecked, _ = time.Parse(time.RFC3339Nano, timestamp)
		statuses[status.ServiceName] = status
	}
	writeJSON(w, http.StatusOK, statuses)
}

func (app *App) handleStats(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		writeError(w, http.StatusMethodNotAllowed, "Method not allowed")
		return
	}
	var total, errors, warnings, infos, monitored, down int
	if err := app.db.QueryRow(`SELECT COUNT(*) FROM logs`).Scan(&total); err != nil {
		writeError(w, http.StatusInternalServerError, "Could not calculate statistics")
		return
	}
	_ = app.db.QueryRow(`SELECT COUNT(*) FROM logs WHERE level = 'ERROR'`).Scan(&errors)
	_ = app.db.QueryRow(`SELECT COUNT(*) FROM logs WHERE level = 'WARN'`).Scan(&warnings)
	_ = app.db.QueryRow(`SELECT COUNT(*) FROM logs WHERE level = 'INFO'`).Scan(&infos)
	_ = app.db.QueryRow(`SELECT COUNT(*) FROM service_status`).Scan(&monitored)
	_ = app.db.QueryRow(`SELECT COUNT(*) FROM service_status WHERE status = 'DOWN'`).Scan(&down)
	engineStatus := "OPTIMAL"
	if down > 0 {
		engineStatus = "DEGRADED"
	}
	writeJSON(w, http.StatusOK, map[string]any{
		"total_logs_ingested": total, "error_count": errors,
		"warning_count": warnings, "info_count": infos,
		"services_monitored": monitored, "engine_status": engineStatus,
		"concurrency_model": "Go Goroutines + SQLite", "storage": "SQLite",
	})
}

func (app *App) authorized(r *http.Request) bool {
	key := r.Header.Get("X-API-Key")
	if key == "" {
		key = strings.TrimPrefix(r.Header.Get("Authorization"), "Bearer ")
	}
	return key != "" && key == app.apiKey
}
