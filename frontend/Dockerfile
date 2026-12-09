# Web image: the static front end behind nginx, which also proxies /api to
# the backend. 

ARG BUN_VERSION=1.4.5

FROM --platform=$BUILDPLATFORM oven/bun:${BUN_VERSION}-alpine AS build
WORKDIR /src
COPY frontend/package.json frontend/bun.lock frontend/.npmrc ./
RUN bun install --frozen-lockfile
COPY frontend/ ./

RUN bun --bun run build

FROM nginx:alpine-slim
# Drop the stock "Welcome to nginx!" page: the build has no index.html to
# replace it, so it would otherwise be served at "/".
RUN rm -rf /usr/share/nginx/html/*
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /src/build /usr/share/nginx/html
EXPOSE 80
