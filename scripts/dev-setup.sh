#!/bin/bash
# Development setup script for DSir

set -e

echo "🚀 Setting up DSir development environment..."

# Check for required tools
check_command() {
    if ! command -v $1 &> /dev/null; then
        echo "❌ $1 is not installed. Please install it first."
        exit 1
    fi
    echo "✓ $1 found"
}

echo "Checking prerequisites..."
check_command docker
check_command docker-compose

# Create environment files if they don't exist
if [ ! -f backend/.env ]; then
    echo "Creating backend/.env from example..."
    cp backend/.env.example backend/.env
    echo "⚠️  Please edit backend/.env with your configuration"
fi

if [ ! -f frontend/.env.local ]; then
    echo "Creating frontend/.env.local from example..."
    cp frontend/.env.example frontend/.env.local
fi

# Start database services
echo "Starting PostgreSQL and Redis..."
docker-compose up -d postgres redis

# Wait for databases to be ready
echo "Waiting for databases to be ready..."
sleep 5

# Run database migrations
echo "Running database migrations..."
docker-compose run --rm backend alembic upgrade head

# Seed database
echo "Seeding database with initial data..."
docker-compose run --rm backend python -m prisma.seed

echo ""
echo "✅ Development environment ready!"
echo ""
echo "To start the development servers:"
echo "  docker-compose up -d"
echo ""
echo "Or run locally:"
echo "  Backend:  cd backend && source venv/bin/activate && uvicorn app.main:app --reload"
echo "  Frontend: cd frontend && npm run dev"
echo ""
echo "Access points:"
echo "  Frontend: http://localhost:3000"
echo "  Backend API: http://localhost:8000"
echo "  API Docs: http://localhost:8000/api/v1/docs"
echo "  Demo login: demo@dsir.app / demo123"