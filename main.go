package main

import (
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"sync"
	"time"
)

// LogEntry defines the structure for microservice log ingestion
type LogEntry struct {
	ID        int       `json:"id"`
	Service   string    `json:"service"`
	Level     string    `json:"level"` // INFO, WARN, ERROR
	Message   string    `json:"message"`
	Timestamp time.Time `json:"timestamp"`
}

// ServiceStatus tracks health pulse of monitored microservices
type ServiceStatus struct {
	ServiceName string    `json:"service_name"`
	Status      string    `json:"status"` // UP / DOWN
	LastChecked time.Time `json:"last_checked"`
}

// LogStore manages thread-safe in-memory state
type LogStore struct {
	mu       sync.RWMutex
	logs     []LogEntry
	statuses map[string]ServiceStatus
	nextID   int
}

// Global thread-safe memory store
var store = LogStore{
	logs:     make([]LogEntry, 0),
	statuses: make(map[string]ServiceStatus),
	nextID:   1,
}

func main() {
	// Goroutine 1: Background worker running asynchronously for pulse checks
	go backgroundHealthChecker()

	// REST API Routes
	http.HandleFunc("/api/logs", handleLogs)
	http.HandleFunc("/api/health", handleHealth)
	http.HandleFunc("/api/stats", handleStats)

	fmt.Println("==================================================================")
	fmt.Println("🚀 GoPulse Engine Running on http://localhost:8080")
	fmt.Println("Endpoints:")
	fmt.Println("  POST/GET  /api/logs   -> Ingest & View Service Telemetry Logs")
	fmt.Println("  GET       /api/health -> Microservice Health Pulse Statuses")
	fmt.Println("  GET       /api/stats  -> Real-Time Concurrency & Error Metrics")
	fmt.Println("==================================================================")

	if err := http.ListenAndServe(":8080", nil); err != nil {
		log.Fatalf("Server failed to start: %v", err)
	}
}

// Concurrency-safe POST / GET handler for logs
func handleLogs(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Content-Type", "application/json")

	switch r.Method {
	case http.MethodPost:
		var entry LogEntry
		if err := json.NewDecoder(r.Body).Decode(&entry); err != nil {
			http.Error(w, `{"error":"Invalid JSON payload"}`, http.StatusBadRequest)
			return
		}

		// Mutex Write Lock: Ensures atomic ID allocation and append operation
		store.mu.Lock()
		entry.ID = store.nextID
		entry.Timestamp = time.Now()
		store.nextID++
		store.logs = append(store.logs, entry)
		store.mu.Unlock()

		w.WriteHeader(http.StatusCreated)
		json.NewEncoder(w).Encode(map[string]interface{}{
			"status":  "SUCCESS",
			"message": "Log ingested successfully",
			"log":     entry,
		})

	case http.MethodGet:
		// Mutex Read Lock: Concurrent reads allowed without blocking each other
		store.mu.RLock()
		defer store.mu.RUnlock()
		json.NewEncoder(w).Encode(store.logs)

	default:
		http.Error(w, `{"error":"Method not allowed"}`, http.StatusMethodNotAllowed)
	}
}

// GET handler for microservice health statuses
func handleHealth(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		http.Error(w, `{"error":"Method not allowed"}`, http.StatusMethodNotAllowed)
		return
	}

	w.Header().Set("Content-Type", "application/json")
	store.mu.RLock()
	defer store.mu.RUnlock()
	json.NewEncoder(w).Encode(store.statuses)
}

// GET handler for system health metrics and error ratios
func handleStats(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		http.Error(w, `{"error":"Method not allowed"}`, http.StatusMethodNotAllowed)
		return
	}

	w.Header().Set("Content-Type", "application/json")
	store.mu.RLock()
	defer store.mu.RUnlock()

	errorCount := 0
	warnCount := 0
	infoCount := 0

	for _, l := range store.logs {
		switch l.Level {
		case "ERROR":
			errorCount++
		case "WARN":
			warnCount++
		case "INFO":
			infoCount++
		}
	}

	json.NewEncoder(w).Encode(map[string]interface{}{
		"total_logs_ingested": len(store.logs),
		"error_count":         errorCount,
		"warning_count":       warnCount,
		"info_count":          infoCount,
		"services_monitored":  len(store.statuses),
		"engine_status":       "OPTIMAL",
		"concurrency_model":   "Go Goroutines + sync.RWMutex",
	})
}

// Goroutine worker running concurrently in background
func backgroundHealthChecker() {
	services := []string{"auth-service", "payment-gateway", "order-processor", "notification-service"}
	for {
		for _, srv := range services {
			time.Sleep(3 * time.Second)
			store.mu.Lock()
			store.statuses[srv] = ServiceStatus{
				ServiceName: srv,
				Status:      "UP",
				LastChecked: time.Now(),
			}
			store.mu.Unlock()
		}
	}
}