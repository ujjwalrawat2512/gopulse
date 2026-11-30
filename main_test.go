package main

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
)

func testApp(t *testing.T) *App {
	t.Helper()
	db, err := openDatabase(t.TempDir() + "/test.db")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { db.Close() })
	return &App{db: db, apiKey: "test-key", services: map[string]string{}, httpClient: http.DefaultClient}
}

func TestPostLogRequiresAPIKey(t *testing.T) {
	app := testApp(t)
	body := bytes.NewBufferString(`{"service":"auth","level":"INFO","message":"login"}`)
	request := httptest.NewRequest(http.MethodPost, "/api/logs", body)
	response := httptest.NewRecorder()
	app.handleLogs(response, request)
	if response.Code != http.StatusUnauthorized {
		t.Fatalf("got status %d, want %d", response.Code, http.StatusUnauthorized)
	}
}

func TestPostAndListLog(t *testing.T) {
	app := testApp(t)
	body := bytes.NewBufferString(`{"service":"auth","level":"info","message":"login successful"}`)
	request := httptest.NewRequest(http.MethodPost, "/api/logs", body)
	request.Header.Set("X-API-Key", "test-key")
	response := httptest.NewRecorder()
	app.handleLogs(response, request)
	if response.Code != http.StatusCreated {
		t.Fatalf("got status %d, want %d: %s", response.Code, http.StatusCreated, response.Body.String())
	}

	request = httptest.NewRequest(http.MethodGet, "/api/logs", nil)
	response = httptest.NewRecorder()
	app.handleLogs(response, request)

	var logs []LogEntry
	if err := json.Unmarshal(response.Body.Bytes(), &logs); err != nil {
		t.Fatal(err)
	}
	if len(logs) != 1 || logs[0].Level != "INFO" || logs[0].Service != "auth" {
		t.Fatalf("unexpected logs: %+v", logs)
	}
}

func TestRejectsInvalidLog(t *testing.T) {
	app := testApp(t)
	for _, body := range []string{
		`{"service":"","level":"INFO","message":"missing service"}`,
		`{"service":"auth","level":"DEBUG","message":"invalid level"}`,
		`not-json`,
	} {
		request := httptest.NewRequest(http.MethodPost, "/api/logs", bytes.NewBufferString(body))
		request.Header.Set("X-API-Key", "test-key")
		response := httptest.NewRecorder()
		app.handleLogs(response, request)
		if response.Code != http.StatusBadRequest {
			t.Errorf("body %q got status %d, want %d", body, response.Code, http.StatusBadRequest)
		}
	}
}

func TestHealthCheckerMarksUpAndDown(t *testing.T) {
	app := testApp(t)
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(http.StatusNoContent)
	}))
	defer server.Close()

	app.services = map[string]string{"test-service": server.URL}
	app.checkAllServices()

	request := httptest.NewRequest(http.MethodGet, "/api/health", nil)
	response := httptest.NewRecorder()
	app.handleHealth(response, request)
	var statuses map[string]ServiceStatus
	if err := json.Unmarshal(response.Body.Bytes(), &statuses); err != nil {
		t.Fatal(err)
	}
	if statuses["test-service"].Status != "UP" {
		t.Fatalf("unexpected status: %+v", statuses["test-service"])
	}
}

func TestStatsCalculateLevels(t *testing.T) {
	app := testApp(t)
	entries := []string{
		`{"service":"a","level":"INFO","message":"ok"}`,
		`{"service":"b","level":"WARN","message":"slow"}`,
		`{"service":"c","level":"ERROR","message":"failed"}`,
	}
	for _, body := range entries {
		request := httptest.NewRequest(http.MethodPost, "/api/logs", bytes.NewBufferString(body))
		request.Header.Set("X-API-Key", "test-key")
		app.handleLogs(httptest.NewRecorder(), request)
	}

	request := httptest.NewRequest(http.MethodGet, "/api/stats", nil)
	response := httptest.NewRecorder()
	app.handleStats(response, request)

	var stats map[string]any
	if err := json.Unmarshal(response.Body.Bytes(), &stats); err != nil {
		t.Fatal(err)
	}
	if stats["total_logs_ingested"] != float64(3) ||
		stats["error_count"] != float64(1) ||
		stats["warning_count"] != float64(1) ||
		stats["info_count"] != float64(1) {
		t.Fatalf("unexpected stats: %+v", stats)
	}
}
