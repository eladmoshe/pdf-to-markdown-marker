#!/bin/bash

# PDF to Markdown Converter - Development Startup Script
# This script starts both backend and frontend services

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

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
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
    print_error "Expected to find 'backend' and 'frontend' directories"
    exit 1
fi

print_status "Starting PDF to Markdown Converter Development Environment"
echo "=================================================="

# Check backend dependencies
print_status "Checking backend setup..."
if [ ! -d "backend/venv" ]; then
    print_error "Backend virtual environment not found at backend/venv"
    print_error "Please run: cd backend && python -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

if [ ! -f "backend/venv/bin/activate" ]; then
    print_error "Backend virtual environment activation script not found"
    exit 1
fi

# Check frontend dependencies
print_status "Checking frontend setup..."
if [ ! -d "frontend/node_modules" ]; then
    print_error "Frontend dependencies not installed"
    print_error "Please run: cd frontend && npm install"
    exit 1
fi

# Create logs directory if it doesn't exist
mkdir -p logs

print_status "Starting backend server..."
# Start backend in background
cd backend
source venv/bin/activate
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload --log-level info > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
cd ..

# Wait a moment for backend to start
sleep 2

# Check if backend started successfully
if ! kill -0 $BACKEND_PID 2>/dev/null; then
    print_error "Backend failed to start. Check logs/backend.log for details"
    exit 1
fi

print_success "Backend started (PID: $BACKEND_PID)"

print_status "Starting frontend server..."
# Start frontend in background
cd frontend
npm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..

# Wait a moment for frontend to start
sleep 3

# Check if frontend started successfully
if ! kill -0 $FRONTEND_PID 2>/dev/null; then
    print_error "Frontend failed to start. Check logs/frontend.log for details"
    cleanup
    exit 1
fi

print_success "Frontend started (PID: $FRONTEND_PID)"

echo "=================================================="
print_success "Development environment is ready!"
echo ""
print_status "Services:"
echo "  🚀 Frontend: http://127.0.0.1:3000"
echo "  🔧 Backend:  http://127.0.0.1:8000"
echo "  📚 API Docs: http://127.0.0.1:8000/docs"
echo "  ❤️  Health:  http://127.0.0.1:8000/health"
echo ""
print_status "Logs:"
echo "  📝 Backend:  logs/backend.log"
echo "  📝 Frontend: logs/frontend.log"
echo ""
print_status "Commands:"
echo "  📊 View backend logs:  tail -f logs/backend.log"
echo "  📊 View frontend logs: tail -f logs/frontend.log"
echo "  🛑 Stop services:      Ctrl+C"
echo ""

# Wait for backend to be ready
print_status "Waiting for backend to be ready..."
for i in {1..30}; do
    if curl --noproxy '*' -sf --max-time 2 http://127.0.0.1:8000/health > /dev/null 2>&1; then
        print_success "Backend is ready!"
        break
    fi
    if [ $i -eq 30 ]; then
        print_warning "Backend health check timeout, but continuing..."
        break
    fi
    sleep 1
done

print_success "All services are running!"
print_status "Press Ctrl+C to stop all services"

# Keep script running and show live logs
echo ""
print_status "Live logs (Ctrl+C to stop):"
echo "=================================================="

# Show combined logs
tail -f logs/backend.log logs/frontend.log &
TAIL_PID=$!

# Wait for user to stop
wait $TAIL_PID
