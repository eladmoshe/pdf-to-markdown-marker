#!/bin/bash

# PDF to Markdown Converter - Stop Services Script
# This script stops all running backend and frontend services

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_status "Stopping PDF to Markdown Converter services..."

# Stop backend processes (uvicorn)
BACKEND_PIDS=$(pgrep -f "uvicorn.*app.main:app" || true)
if [ ! -z "$BACKEND_PIDS" ]; then
    echo "$BACKEND_PIDS" | xargs kill -TERM 2>/dev/null || true
    sleep 2
    # Force kill if still running
    BACKEND_PIDS=$(pgrep -f "uvicorn.*app.main:app" || true)
    if [ ! -z "$BACKEND_PIDS" ]; then
        echo "$BACKEND_PIDS" | xargs kill -KILL 2>/dev/null || true
    fi
    print_success "Backend services stopped"
else
    print_status "No backend services found running"
fi

# Stop frontend processes (vite dev server)
FRONTEND_PIDS=$(pgrep -f "vite.*dev" || true)
if [ ! -z "$FRONTEND_PIDS" ]; then
    echo "$FRONTEND_PIDS" | xargs kill -TERM 2>/dev/null || true
    sleep 2
    # Force kill if still running
    FRONTEND_PIDS=$(pgrep -f "vite.*dev" || true)
    if [ ! -z "$FRONTEND_PIDS" ]; then
        echo "$FRONTEND_PIDS" | xargs kill -KILL 2>/dev/null || true
    fi
    print_success "Frontend development services stopped"
else
    print_status "No frontend development services found running"
fi

# Stop frontend production processes (serve)
SERVE_PIDS=$(pgrep -f "serve.*dist" || true)
if [ ! -z "$SERVE_PIDS" ]; then
    echo "$SERVE_PIDS" | xargs kill -TERM 2>/dev/null || true
    sleep 2
    # Force kill if still running
    SERVE_PIDS=$(pgrep -f "serve.*dist" || true)
    if [ ! -z "$SERVE_PIDS" ]; then
        echo "$SERVE_PIDS" | xargs kill -KILL 2>/dev/null || true
    fi
    print_success "Frontend production services stopped"
else
    print_status "No frontend production services found running"
fi

# Stop any remaining node processes related to the project
NODE_PIDS=$(pgrep -f "node.*pdf-to-markdown" || true)
if [ ! -z "$NODE_PIDS" ]; then
    echo "$NODE_PIDS" | xargs kill -TERM 2>/dev/null || true
    print_success "Additional Node.js processes stopped"
fi

print_success "All services have been stopped" 