<p align="center">
  <img src="logo.png" alt="Tandem AI Logo" width="200px">
</p>

<h1 align="center">Tandem AI</h1>

<p align="center">
  An AI projects and services freelancing platform.
</p>

---

## Run with Docker / Podman

Every command below works with either engine: swap `podman` for `docker` as you like.

**1. Get the images**

Download the tars for your machine from [Releases](https://github.com/TandemAI-hq/tandem-ai/releases) and load them:

| File | What it is |
|---|---|
| `tandem-ai-images-amd64.tar` | backend (SQLite) + web, for Intel/AMD machines |
| `tandem-ai-images-arm64.tar` | the same, for ARM machines (Apple Silicon and others) |
| `tandem-ai-backend-mssql-amd64.tar` | SQL Server backend; load it on top of the amd64 tar |

```bash
podman load -i tandem-ai-images-amd64.tar
```

<details>
<summary>Or build them yourself</summary>

<br>

From a Bash shell (Git Bash or WSL on Windows):

```bash
scripts/build-images.sh
```

The script picks `podman` when it is installed, otherwise `docker`. Set `CONTAINER_ENGINE=docker` to force one.

</details>

**2. Start it**

- SQLite image

  ```bash
  podman compose up -d
  ```

- SQL Server image (amd64 only)

  ```bash
  podman compose -f compose.yml -f compose.mssql.yml up -d
  ```

**3. Open** <http://localhost:8080>

> [!NOTE]
> The SQLite image rebuilds its database from the seed data on every start. The SQL Server variant creates and seeds its own database, so there is nothing to set up by hand.

---

## Run manually

You need two tools:

- [Bun](https://bun.sh) for the frontend
- [uv](https://docs.astral.sh/uv/getting-started/installation/) for the backend

Start the backend first (pick one database), then the frontend, each in its own terminal.

### Backend with SQLite

```bash
cd backend
uv sync
uv run litestar --app app.main:app run --reload
```

To go back to the sample data at any time: `uv run python -m app.db --reset`

### Backend with SQL Server

**1. Create the database (SSMS)**

- Connect to `localhost\SQLEXPRESS` and create an empty database named `dbo`:

  ```sql
  CREATE DATABASE dbo;
  GO
  USE dbo;
  ```

- With that database selected, run the scripts in [`database/mssql/`](database/mssql) in number order (select all with <kbd>Ctrl</kbd> + <kbd>A</kbd>, then Execute):

  `01_schema.sql` → `02_functions.sql` → `03_triggers.sql` → `04_views.sql` → `05_procedures.sql` → `06_seed.sql`

**2. Start the backend (PowerShell)**

```powershell
cd backend
uv sync --extra mssql
$env:DB_ENGINE = "mssql"
$env:MSSQL_CONNECTION_STRING = "DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost\SQLEXPRESS;DATABASE=dbo;Trusted_Connection=yes;TrustServerCertificate=yes;"
uv run litestar --app app.main:app run --reload
```

This needs the [ODBC Driver 18 for SQL Server](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server).

### Frontend

```bash
cd frontend
bun install
bun run dev
```

**Open** <http://localhost:5173>. The dev server forwards `/api` to the backend on port 8000.

---

## Develop

| | Command | Where |
|---|---|---|
| Type-check the frontend | `bun run check` | `frontend/` |
| Build the frontend | `bun run build` | `frontend/` |
| Test the backend | `uv run pytest` | `backend/` |

Backend settings are environment variables, listed in [`backend/.env.example`](backend/.env.example). AI features stay hidden until `ANTHROPIC_API_KEY` is set.

---

<p align="center">© 2026 Tandem AI.</p>
