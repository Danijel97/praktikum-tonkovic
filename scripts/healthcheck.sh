#!/usr/bin/env bash

cd "$(dirname "$0")/.." || exit 1

failed=0

if curl -fsS --max-time 10 http://localhost:8000/health > /dev/null; then
    echo "api OK"
else
    echo "api FAIL"
    failed=1
fi

if docker compose exec -T db sh -c \
    'pg_isready -h 127.0.0.1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' \
    > /dev/null 2>&1; then
    echo "db OK"
else
    echo "db FAIL"
    failed=1
fi

if docker compose exec -T cache redis-cli ping 2>/dev/null | grep -qx "PONG"; then
    echo "cache OK"
else
    echo "cache FAIL"
    failed=1
fi

exit "$failed"
