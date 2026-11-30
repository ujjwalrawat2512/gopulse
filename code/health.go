package main

import "time"

func (app *App) backgroundHealthChecker(interval time.Duration) {
	app.checkAllServices()
	ticker := time.NewTicker(interval)
	defer ticker.Stop()
	for range ticker.C {
		app.checkAllServices()
	}
}

func (app *App) checkAllServices() {
	for name, url := range app.services {
		status := "DOWN"
		response, err := app.httpClient.Get(url)
		if err == nil {
			response.Body.Close()
			if response.StatusCode >= 200 && response.StatusCode < 400 {
				status = "UP"
			}
		}
		_, _ = app.db.Exec(
			`INSERT INTO service_status(service_name, status, last_checked)
			 VALUES (?, ?, ?)
			 ON CONFLICT(service_name) DO UPDATE SET status=excluded.status, last_checked=excluded.last_checked`,
			name, status, time.Now().UTC().Format(time.RFC3339Nano),
		)
	}
}
