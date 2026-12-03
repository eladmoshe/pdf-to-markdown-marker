#!/bin/bash

# PDF to Markdown Converter - Local production build preview

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to cleanup background processes on exit
cleanup() {
    print_status "Shutting down services..."
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
        print_status "Backend stopped"
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
        print_status "Frontend stopped"
    fi
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Check if we're in the right directory
if [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    print_error "This script must be run from the project root directory"
    exit 1
fi

print_status "Starting PDF to Markdown Converter Production Environment"
echo "=================================================="

# Create logs directory if it doesn't exist
mkdir -p logs

print_status "Building frontend for production..."
cd frontend
npm run build
cd ..

print_status "Starting backend server..."
# Start backend in production mode
cd backend
source venv/bin/activate
uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 4 > ../logs/backend-prod.log 2>&1 &
BACKEND_PID=$!
cd ..

print_success "Backend started in production mode (PID: $BACKEND_PID)"

print_status "Starting frontend server..."
# Preview the built frontend with the same API proxy as development.
cd frontend
npm run preview -- --host 127.0.0.1 --port 3000 --strictPort > ../logs/frontend-prod.log 2>&1 &
FRONTEND_PID=$!
cd ..

print_success "Frontend started in production mode (PID: $FRONTEND_PID)"

echo "=================================================="
print_success "Production environment is ready!"
echo ""
print_status "Services:"
echo "  🚀 Frontend: http://127.0.0.1:3000"
echo "  🔧 Backend:  http://127.0.0.1:8000"
echo "  📚 API Docs: http://127.0.0.1:8000/docs"
echo ""
print_status "Logs:"
echo "  📝 Backend:  logs/backend-prod.log"
echo "  📝 Frontend: logs/frontend-prod.log"
echo ""

print_status "Press Ctrl+C to stop all services"

# Wait for user to stop
wait $BACKEND_PID $FRONTEND_PID
