package main

import (
	"database/sql"
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"os"
	"strconv"
	"strings"
	"time"

	_ "modernc.org/sqlite"
)

type LogEntry struct {
	ID        int64     `json:"id"`
	Service   string    `json:"service"`
	Level     string    `json:"level"`
	Message   string    `json:"message"`
	Timestamp time.Time `json:"timestamp"`
}

type ServiceStatus struct {
	ServiceName string    `json:"service_name"`
	Status      string    `json:"status"`
	LastChecked time.Time `json:"last_checked"`
}

type App struct {
	db         *sql.DB
	apiKey     string
	services   map[string]string
	httpClient *http.Client
}

func main() {
	db, err := openDatabase(envOrDefault("GOPULSE_DB_PATH", "gopulse.db"))
	if err != nil {
		log.Fatalf("open database: %v", err)
	}
	defer db.Close()

	app := &App{
		db:         db,
		apiKey:     envOrDefault("GOPULSE_API_KEY", "gopulse-demo-key"),
		services:   loadHealthServices(),
		httpClient: &http.Client{Timeout: 2 * time.Second},
	}

	mux := http.NewServeMux()
	mux.HandleFunc("/", app.dashboard)
	mux.HandleFunc("/api/logs", app.handleLogs)
	mux.HandleFunc("/api/health", app.handleHealth)
	mux.HandleFunc("/api/stats", app.handleStats)

	port := envOrDefault("GOPULSE_PORT", "8080")
	go app.backgroundHealthChecker(envDuration("GOPULSE_HEALTH_INTERVAL", 5*time.Second))

	fmt.Printf("GoPulse engine running on http://localhost:%s\n", port)
	log.Fatal((&http.Server{
		Addr:              ":" + port,
		Handler:           mux,
		ReadHeaderTimeout: 5 * time.Second,
	}).ListenAndServe())
}

func openDatabase(path string) (*sql.DB, error) {
	db, err := sql.Open("sqlite", path)
	if err != nil {
		return nil, err
	}
	db.SetMaxOpenConns(1)

	schema := `
	CREATE TABLE IF NOT EXISTS logs (
		id INTEGER PRIMARY KEY AUTOINCREMENT,
		service TEXT NOT NULL,
		level TEXT NOT NULL,
		message TEXT NOT NULL,
		timestamp TEXT NOT NULL
	);
	CREATE TABLE IF NOT EXISTS service_status (
		service_name TEXT PRIMARY KEY,
		status TEXT NOT NULL,
		last_checked TEXT NOT NULL
	);`
	if _, err := db.Exec(schema); err != nil {
		db.Close()
		return nil, err
	}
	return db, nil
}

func envOrDefault(name, fallback string) string {
	if value := strings.TrimSpace(os.Getenv(name)); value != "" {
		return value
	}
	return fallback
}

func envDuration(name string, fallback time.Duration) time.Duration {
	value := strings.TrimSpace(os.Getenv(name))
	if value == "" {
		return fallback
	}
	seconds, err := strconv.Atoi(value)
	if err != nil || seconds < 1 {
		return fallback
	}
	return time.Duration(seconds) * time.Second
}

func loadHealthServices() map[string]string {
	services := map[string]string{
		"auth-service":         "http://127.0.0.1:8081/health",
		"payment-gateway":      "http://127.0.0.1:8082/health",
		"order-processor":      "http://127.0.0.1:8083/health",
		"notification-service": "http://127.0.0.1:8084/health",
	}
	if configured := strings.TrimSpace(os.Getenv("GOPULSE_HEALTH_SERVICES")); configured != "" {
		services = make(map[string]string)
		for _, item := range strings.Split(configured, ",") {
			parts := strings.SplitN(item, "=", 2)
			if len(parts) == 2 && strings.TrimSpace(parts[0]) != "" && strings.TrimSpace(parts[1]) != "" {
				services[strings.TrimSpace(parts[0])] = strings.TrimSpace(parts[1])
			}
		}
	}
	return services
}

func writeJSON(w http.ResponseWriter, status int, value any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(value)
}

func writeError(w http.ResponseWriter, status int, message string) {
	writeJSON(w, status, map[string]string{"error": message})
}
