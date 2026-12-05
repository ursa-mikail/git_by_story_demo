package main

import (
	"database/sql"
	"encoding/json"
	"net/http"
	"strconv"
	"strings"
)

type Task struct {
	ID    int    `json:"id"`
	Title string `json:"title"`
	Done  bool   `json:"done"`
}

func listOrCreate(db *sql.DB) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		switch r.Method {
		case http.MethodGet:
			rows, err := db.Query("SELECT id, title, done FROM tasks ORDER BY id")
			if err != nil {
				http.Error(w, err.Error(), 500)
				return
			}
			defer rows.Close()
			tasks := []Task{}
			for rows.Next() {
				var t Task
				rows.Scan(&t.ID, &t.Title, &t.Done)
				tasks = append(tasks, t)
			}
			json.NewEncoder(w).Encode(tasks)
		case http.MethodPost:
			var t Task
			json.NewDecoder(r.Body).Decode(&t)
			db.QueryRow("INSERT INTO tasks(title) VALUES($1) RETURNING id", t.Title).Scan(&t.ID)
			w.WriteHeader(http.StatusCreated)
			json.NewEncoder(w).Encode(t)
		default:
			http.Error(w, "method not allowed", 405)
		}
	}
}

func toggleOrDelete(db *sql.DB) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		id, err := strconv.Atoi(strings.TrimPrefix(r.URL.Path, "/tasks/"))
		if err != nil {
			http.Error(w, "bad id", 400)
			return
		}
		switch r.Method {
		case http.MethodPatch:
			db.Exec("UPDATE tasks SET done = NOT done WHERE id = $1", id)
			w.WriteHeader(http.StatusNoContent)
		case http.MethodDelete:
			_, err := db.Exec("DELETE FROM tasks WHERE id = $1", id)
			if err != nil {
				http.Error(w, err.Error(), 500)
				return
			}
			w.WriteHeader(http.StatusNoContent)
		default:
			http.Error(w, "method not allowed", 405)
		}
	}
}
