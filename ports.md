# Ports (when `./up` / `make up` is running)

| Service | URL / address | What it is |
|---|---|---|
| **Frontend** (React + Vite) | **http://localhost:5173** | 👉 **Start here: the interactive git tutorial** (the story) |
| **Demo app** | http://localhost:5173/app | The small task list Ada and Linus build (also shown inside the tutorial's *Demo app* tab) |
| **Backend** (Go) | http://localhost:8080 | The REST API (Linus's part). Try http://localhost:8080/tasks and http://localhost:8080/health |
| **Postgres** | `localhost:5432` | The database. user `tasks` · password `tasks` · db `tasks` |
| **Adminer** | http://localhost:8081 | A web page for **looking inside the database** (see tables and rows, run SQL) — handy to watch tasks appear when you click "Add" |

## What is Adminer, exactly?
Adminer is a tiny database viewer that runs in your browser. It is **not** part of the app and not related to git; we include it so you can *see* the data the backend stores.
Log in with: **System** `PostgreSQL` · **Server** `postgres` · **Username** `tasks` · **Password** `tasks` · **Database** `tasks`.
(Server is `postgres`, not `localhost`, because Adminer runs inside Docker's network.)

## Commands (no `docker` typing needed)
| Do this | Type |
|---|---|
| Build + start everything, wait until healthy | `./up`  (or `make up`) |
| Stop (keeps your data) | `./down`  (or `make down`) |
| Stop and delete data, containers, images | `./clean`  (or `make clean`) |

Port already in use? Stop whatever uses it (or edit the left number in `docker-compose.yml`, e.g. `"5174:5173"`).
