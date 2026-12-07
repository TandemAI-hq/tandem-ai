# Backend image.

ARG PYTHON_VERSION=3.15
ARG UV_VERSION=0.13.13
ARG MSODBCSQL_VERSION=18.7.2.1-1
ARG MSODBCSQL_URL=https://download.microsoft.com/download/5b705670-6f53-4df8-a084-d6c6098d95d7

FROM ghcr.io/astral-sh/uv:${UV_VERSION} AS uv

# dependencies - one virtualenv per variant, built with uv
FROM python:${PYTHON_VERSION}-alpine AS deps
COPY --from=uv /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_NO_CACHE=1
WORKDIR /app/backend
COPY backend/pyproject.toml backend/uv.lock ./

FROM deps AS deps-sqlite
RUN uv sync --frozen --no-dev --no-install-project

FROM deps AS deps-mssql
RUN uv sync --frozen --no-dev --no-install-project --extra mssql

# Microsoft ODBC driver package, signature-checked
FROM alpine:3 AS odbc
ARG TARGETARCH
ARG MSODBCSQL_VERSION
ARG MSODBCSQL_URL
RUN apk add --no-cache curl gnupg \
 && curl -fsSL -o /msodbcsql18.apk "${MSODBCSQL_URL}/msodbcsql18_${MSODBCSQL_VERSION}_${TARGETARCH}.apk" \
 && curl -fsSL -o /msodbcsql18.sig "${MSODBCSQL_URL}/msodbcsql18_${MSODBCSQL_VERSION}_${TARGETARCH}.sig" \
 && curl -fsSL https://packages.microsoft.com/keys/microsoft.asc | gpg --import - \
 && gpg --verify /msodbcsql18.sig /msodbcsql18.apk

# shared runtime
FROM python:${PYTHON_VERSION}-alpine AS runtime
ENV PATH=/app/backend/.venv/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DB_PATH=/data/platform.db
RUN adduser -D -H -u 10001 app \
 && mkdir /data \
 && chown app:app /data
WORKDIR /app/backend
COPY database/sqlite /app/database/sqlite
COPY backend/app ./app
EXPOSE 8000

# SQL Server variant
FROM runtime AS mssql
RUN --mount=type=bind,from=odbc,source=/msodbcsql18.apk,target=/tmp/msodbcsql18.apk \
    apk add --no-cache --allow-untrusted /tmp/msodbcsql18.apk
COPY --from=deps-mssql /app/backend/.venv ./.venv
# Fail the build if pyodbc cannot see the driver.
RUN python -c "import pyodbc, sys; d = pyodbc.drivers(); print(d); sys.exit('ODBC Driver 18 for SQL Server' not in d)"
ENV DB_ENGINE=mssql
USER app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

# SQLite variant (default)
FROM runtime AS sqlite
COPY --from=deps-sqlite /app/backend/.venv ./.venv
ENV DB_ENGINE=sqlite
USER app
# Always start from the seed data: rebuild the database, then serve.
CMD ["sh", "-c", "python -m app.db --reset && exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
