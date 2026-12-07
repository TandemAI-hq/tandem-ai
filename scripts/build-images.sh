#!/usr/bin/env bash
# Build the Tandem AI images and save them as tar files in deploy/.
#
#   scripts/build-images.sh
#
# Output (load with "podman load -i <file>" or "docker load -i <file>"):
#   deploy/tandem-ai-images-amd64.tar         backend + web, for compose.yml
#   deploy/tandem-ai-images-arm64.tar         the same, for arm64 machines
#   deploy/tandem-ai-backend-mssql-amd64.tar  backend for compose.mssql.yml
#
# Settings (environment variables):
#   CONTAINER_ENGINE  podman or docker    (default: podman if installed)
#   ARCHES            architectures       (default: "amd64 arm64")
#   MSSQL             0 skips the SQL Server backend, which is amd64 only
#   VERSION           image tag           (default: 1.0)
#   OUT_DIR           where the tars go   (default: deploy)
#
# Building for the other architecture needs QEMU emulation in the engine.
set -euo pipefail
cd "$(dirname "$0")/.."

ENGINE="${CONTAINER_ENGINE:-$(command -v podman >/dev/null 2>&1 && echo podman || echo docker)}"
ARCHES="${ARCHES:-amd64 arm64}"
MSSQL="${MSSQL:-1}"
VERSION="${VERSION:-1.0}"
OUT_DIR="${OUT_DIR:-deploy}"

BACKEND="localhost/tandem-ai-backend:${VERSION}"
WEB="localhost/tandem-ai-web:${VERSION}"

case "$(uname -m)" in
  x86_64 | amd64) NATIVE=amd64 ;;
  aarch64 | arm64) NATIVE=arm64 ;;
  *) NATIVE="" ;;
esac

# Every architecture is built under the same tag, one after the other. Put
# this machine's own architecture last so its images are the ones left in
# the local store, ready for "compose up".
ordered=""
for arch in $ARCHES; do
  [ "$arch" = "$NATIVE" ] || ordered="$ordered $arch"
done
case " $ARCHES " in *" $NATIVE "*) ordered="$ordered $NATIVE" ;; esac

save() { # save <tar> <image>...
  local tar="$1"
  shift
  rm -f "$tar"
  if [ "$ENGINE" = podman ]; then
    "$ENGINE" save --multi-image-archive -o "$tar" "$@"
  else
    "$ENGINE" save -o "$tar" "$@"
  fi
  echo "Saved $tar"
}

mkdir -p "$OUT_DIR"

# The SQL Server backend first, so the plain images are built last.
case " $ARCHES " in
  *" amd64 "*)
    if [ "$MSSQL" != 0 ]; then
      echo "==> backend (mssql), linux/amd64"
      "$ENGINE" build --platform linux/amd64 -f backend/Dockerfile --target mssql -t "${BACKEND}-mssql" .
      save "$OUT_DIR/tandem-ai-backend-mssql-amd64.tar" "${BACKEND}-mssql"
    fi
    ;;
esac

for arch in $ordered; do
  echo "==> backend + web, linux/$arch"
  "$ENGINE" build --platform "linux/$arch" -f backend/Dockerfile -t "$BACKEND" .
  "$ENGINE" build --platform "linux/$arch" -f frontend/Dockerfile -t "$WEB" .
  save "$OUT_DIR/tandem-ai-images-$arch.tar" "$BACKEND" "$WEB"
done

ls -lh "$OUT_DIR"/*.tar
