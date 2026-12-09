# Tandem AI: run from the release images

This folder holds everything needed to run Tandem AI from the image tars on
the same release page. No source checkout is needed.

    compose.yml            SQLite setup
    compose.mssql.yml      SQL Server overlay (used together with compose.yml)
    database/mssql/        SQL scripts the SQL Server setup runs on first start

Every command works with either engine: swap `podman` for `docker` as you like.
Run them from inside this folder.

## SQLite

1. Download ONE tar for your machine:
   - `tandem-ai-images-amd64.tar` for Intel/AMD
   - `tandem-ai-images-arm64.tar` for ARM (Apple Silicon and others)

2. Load it and start:

       podman load -i tandem-ai-images-amd64.tar
       podman compose up -d

3. Open http://localhost:8080

## SQL Server (amd64 only)

1. Download BOTH tars. The SQL Server tar holds only the backend; the web
   front end comes from the other one.
   - `tandem-ai-images-amd64.tar`
   - `tandem-ai-backend-mssql-amd64.tar`

2. Load both and start:

       podman load -i tandem-ai-images-amd64.tar
       podman load -i tandem-ai-backend-mssql-amd64.tar
       podman compose -f compose.yml -f compose.mssql.yml up -d

   The first start downloads SQL Server itself from Microsoft's registry, so
   it needs an internet connection and takes a few minutes. The database is
   then created and filled from `database/mssql/` automatically.

3. Open http://localhost:8080

## Stop

    podman compose down

For the SQL Server setup, pass the same two `-f` options:

    podman compose -f compose.yml -f compose.mssql.yml down
