#!/usr/bin/env bash
#   Use this script to test if a given TCP host/port are available
#   Source: https://github.com/vishnubob/wait-for-it

set -e

HOST="$1"
PORT="$2"
shift 2

TIMEOUT=15

while ! nc -z "$HOST" "$PORT"; do
  echo "Waiting for $HOST:$PORT..."
  sleep 1
  TIMEOUT=$((TIMEOUT-1))
  if [ $TIMEOUT -le 0 ]; then
    echo "Timeout waiting for $HOST:$PORT" >&2
    exit 1
  fi
done

echo "$HOST:$PORT is available, starting application."

exec "$@"
