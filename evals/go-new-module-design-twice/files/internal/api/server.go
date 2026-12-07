// Package api serves the public HTTP API.
package api

import (
	"encoding/json"
	"net/http"
)

// NewHandler returns the API's root handler. Every request must carry an
// X-API-Key header; requests without one get 401.
func NewHandler(reports ReportService) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /reports/{id}", func(w http.ResponseWriter, r *http.Request) {
		rep, ok := reports.Report(r.PathValue("id"))
		if !ok {
			http.NotFound(w, r)
			return
		}
		json.NewEncoder(w).Encode(rep)
	})
	return requireKey(mux)
}

// requireKey rejects requests that have no X-API-Key header.
func requireKey(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Header.Get("X-API-Key") == "" {
			http.Error(w, "missing API key", http.StatusUnauthorized)
			return
		}
		next.ServeHTTP(w, r)
	})
}

// ReportService looks up reports by id.
type ReportService interface {
	// Report returns the report with the given id; ok is false if none exists.
	Report(id string) (rep any, ok bool)
}
