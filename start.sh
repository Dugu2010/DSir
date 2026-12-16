#!/bin/bash

# DSIR Prototype Start Script
# Frontend works standalone. Backend needs PostgreSQL (Docker).

set -e

echo "=== Starting DSIR Prototype ==="

# 1. Start frontend (works without any external deps)
echo "Starting frontend (Next.js)..."
cd /home/amd/dsir/frontend

export NEXT_TURBOPACK_DISABLE=1
export NODE_OPTIONS="--no-warnings"

rm -rf .next
npm run dev &
FRONTEND_PID=$!
echo "Frontend PID: $FRONTEND_PID"

# 2. Try backend (requires PostgreSQL)
echo "Starting backend (FastAPI)..."
cd /home/amd/dsir/backend

# Check if PostgreSQL is accessible
if nc -z localhost 5432 2>/dev/null; then
    export DATABASE_URL="postgresql://dsir:dsir@localhost:5432/dsir"
    export REDIS_URL="redis://localhost:6379/0"
    export ENVIRONMENT="development"
    export SECRET_KEY="dev-secret-key"
    
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
    BACKEND_PID=$!
    echo "Backend PID: $BACKEND_PID"
else
    echo "PostgreSQL not found on port 5432 - backend skipped"
    echo "  To run backend: docker-compose up -d postgres redis"
    BACKEND_PID=""
fi

echo ""
echo "=== Services ==="
if [ -n "$BACKEND_PID" ]; then
    echo "Backend:  http://localhost:8000 (PID: $BACKEND_PID)"
else
    echo "Backend:  NOT RUNNING (needs PostgreSQL)"
fi
echo "Frontend: http://localhost:3000 (PID: $FRONTEND_PID)"
echo ""
echo "To stop frontend: kill $FRONTEND_PID"
[ -n "$BACKEND_PID" ] && echo "To stop backend:  kill $BACKEND_PID"
echo "Or press Ctrl+C"

trap "kill $FRONTEND_PID $BACKEND_PID 2>/dev/null; echo 'Stopped.'" EXIT
wait