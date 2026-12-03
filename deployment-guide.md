# Deployment Guide - PDF to Markdown Converter with Marker

## Overview

This guide provides comprehensive instructions for deploying the Marker-based PDF to Markdown converter in various environments, from development to production.

## Prerequisites

### System Requirements

#### Minimum Requirements
- **CPU**: 4 cores (x86_64)
- **RAM**: 8GB
- **Storage**: 20GB available space
- **OS**: Linux, macOS, or Windows with WSL2
- **Network**: Stable internet connection for model downloads

#### Recommended Requirements
- **CPU**: 8 cores (x86_64) with AVX2 support
- **RAM**: 16GB
- **Storage**: 50GB SSD
- **GPU**: Optional NVIDIA GPU with 8GB+ VRAM
- **Network**: High-speed internet for initial model downloads

#### Software Dependencies
- **Docker**: Latest version
- **Colima**: For macOS (organizational requirement)
- **Docker Compose**: v2.0+
- **Git**: For source code management

### Colima Setup (macOS)

```bash
# Install Colima
brew install colima

# Start Colima with recommended settings
colima start --cpu 4 --memory 8 --disk 50

# Verify installation
docker --version
docker compose --version
```

## Environment Configurations

### Development Environment

#### Environment Variables
```bash
# .env.development
ENVIRONMENT=development
LOG_LEVEL=DEBUG

# Feature flags
ENABLE_MARKER=true
ENABLE_PYPDF=false
ENABLE_FALLBACK=true
ENABLE_CACHING=true
DEFAULT_CONVERTER=marker

# Performance settings
MAX_CONCURRENT_CONVERSIONS=1
MAX_FILE_SIZE=52428800  # 50MB
MAX_PAGES=1000
MARKER_TIMEOUT=300      # 5 minutes

# Marker configuration
MARKER_DEVICE=cpu
MARKER_BATCH_SIZE=1
MARKER_MEMORY_LIMIT=4096

# Cache settings
REDIS_URL=redis://redis:6379
CACHE_TTL=3600

# Model cache
HF_HOME=/app/.cache/huggingface
TRANSFORMERS_CACHE=/app/.cache/transformers

# Development features
ENABLE_HOT_RELOAD=true
ENABLE_DEBUG_ENDPOINTS=true
WATCHFILES_IGNORE_PATHS=/tmp
```

#### Docker Compose Configuration
```yaml
# docker-compose.dev.yml
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile.dev
    ports:
      - "127.0.0.1:8000:8000"
    environment:
      - PYTHONPATH=/app
    env_file:
      - .env.development
    volumes:
      - ./backend:/app
      - marker_models:/app/.cache
      - ./logs:/app/logs
    depends_on:
      - redis
    command: ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 60s

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.dev
    ports:
      - "127.0.0.1:3000:3000"
    environment:
      - REACT_APP_API_URL=http://localhost:8000
      - REACT_APP_ENV=development
      - CHOKIDAR_USEPOLLING=true
    volumes:
      - ./frontend:/app
      - /app/node_modules
    command: ["npm", "start"]
    depends_on:
      backend:
        condition: service_healthy

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    command: ["redis-server", "--appendonly", "yes"]

volumes:
  marker_models:
    driver: local
  redis_data:
    driver: local

networks:
  default:
    name: pdf-converter-dev
```

### Staging Environment

#### Environment Variables
```bash
# .env.staging
ENVIRONMENT=staging
LOG_LEVEL=INFO

# Feature flags
ENABLE_MARKER=true
ENABLE_PYPDF=true
ENABLE_FALLBACK=true
ENABLE_CACHING=true
DEFAULT_CONVERTER=marker

# Performance settings
MAX_CONCURRENT_CONVERSIONS=2
MAX_FILE_SIZE=52428800
MAX_PAGES=1000
MARKER_TIMEOUT=600      # 10 minutes

# Marker configuration
MARKER_DEVICE=auto
MARKER_BATCH_SIZE=1
MARKER_MEMORY_LIMIT=6144

# Cache settings
REDIS_URL=redis://redis:6379
CACHE_TTL=7200

# Security
API_RATE_LIMIT=100
CORS_ORIGINS=https://staging.pdfconverter.com

# Monitoring
ENABLE_METRICS=true
METRICS_PORT=9090
```

#### Docker Compose Configuration
```yaml
# docker-compose.staging.yml
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile.prod
    ports:
      - "127.0.0.1:8000:8000"
    env_file:
      - .env.staging
    volumes:
      - marker_models:/app/.cache
      - ./logs:/app/logs
    deploy:
      resources:
        limits:
          memory: 6G
          cpus: '3.0'
        reservations:
          memory: 3G
          cpus: '1.5'
    depends_on:
      - redis
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 120s

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.prod
    ports:
      - "127.0.0.1:3000:3000"
    environment:
      - REACT_APP_API_URL=https://api-staging.pdfconverter.com
      - REACT_APP_ENV=staging
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    deploy:
      resources:
        limits:
          memory: 1G
          cpus: '0.5'
    restart: unless-stopped
    command: ["redis-server", "--appendonly", "yes", "--maxmemory", "512mb", "--maxmemory-policy", "allkeys-lru"]

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/staging.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - frontend
      - backend
    restart: unless-stopped

volumes:
  marker_models:
    driver: local
  redis_data:
    driver: local
```

### Production Environment

#### Environment Variables
```bash
# .env.production
ENVIRONMENT=production
LOG_LEVEL=INFO

# Feature flags
ENABLE_MARKER=true
ENABLE_PYPDF=false
ENABLE_FALLBACK=true
ENABLE_CACHING=true
DEFAULT_CONVERTER=marker

# Performance settings
MAX_CONCURRENT_CONVERSIONS=5
MAX_FILE_SIZE=52428800
MAX_PAGES=1000
MARKER_TIMEOUT=900      # 15 minutes

# Marker configuration
MARKER_DEVICE=auto
MARKER_BATCH_SIZE=2
MARKER_MEMORY_LIMIT=8192

# Cache settings
REDIS_URL=redis://redis:6379
CACHE_TTL=14400         # 4 hours

# Security
API_RATE_LIMIT=200
CORS_ORIGINS=https://pdfconverter.com
ENABLE_API_KEYS=true
JWT_SECRET_KEY=${JWT_SECRET_KEY}

# Monitoring
ENABLE_METRICS=true
METRICS_PORT=9090
SENTRY_DSN=${SENTRY_DSN}

# Database (if needed for user management)
DATABASE_URL=${DATABASE_URL}
```

#### Docker Compose Configuration
```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile.prod
    ports:
      - "127.0.0.1:8000:8000"
    env_file:
      - .env.production
    volumes:
      - marker_models:/app/.cache
      - ./logs:/app/logs
    deploy:
      resources:
        limits:
          memory: 8G
          cpus: '4.0'
        reservations:
          memory: 4G
          cpus: '2.0'
      replicas: 2
    depends_on:
      - redis
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 180s

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.prod
    environment:
      - REACT_APP_API_URL=https://api.pdfconverter.com
      - REACT_APP_ENV=production
    deploy:
      replicas: 2
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    deploy:
      resources:
        limits:
          memory: 2G
          cpus: '1.0'
    restart: unless-stopped
    command: ["redis-server", "--appendonly", "yes", "--maxmemory", "1536mb", "--maxmemory-policy", "allkeys-lru"]

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/production.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
      - ./static:/var/www/static
    depends_on:
      - frontend
      - backend
    restart: unless-stopped
    deploy:
      resources:
        limits:
          memory: 512M
          cpus: '0.5'

  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/etc/prometheus/console_libraries'
      - '--web.console.templates=/etc/prometheus/consoles'
    restart: unless-stopped

  grafana:
    image: grafana/grafana:latest
    ports:
      - "3001:3000"
    volumes:
      - grafana_data:/var/lib/grafana
      - ./monitoring/grafana/dashboards:/etc/grafana/provisioning/dashboards
      - ./monitoring/grafana/datasources:/etc/grafana/provisioning/datasources
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=${GRAFANA_PASSWORD}
    restart: unless-stopped

volumes:
  marker_models:
    driver: local
  redis_data:
    driver: local
  prometheus_data:
    driver: local
  grafana_data:
    driver: local

networks:
  default:
    name: pdf-converter-prod
```

## Deployment Procedures

### Initial Deployment

#### 1. Environment Setup
```bash
# Clone repository
git clone <repository-url>
cd pdf-to-markdown-converter

# Create environment file
cp .env.example .env.production
# Edit .env.production with production values

# Create necessary directories
mkdir -p logs ssl monitoring/grafana/{dashboards,datasources}
```

#### 2. SSL Certificate Setup
```bash
# Generate SSL certificates (Let's Encrypt example)
certbot certonly --standalone -d api.pdfconverter.com -d pdfconverter.com

# Copy certificates
cp /etc/letsencrypt/live/pdfconverter.com/fullchain.pem ssl/
cp /etc/letsencrypt/live/pdfconverter.com/privkey.pem ssl/
```

#### 3. Initial Deployment
```bash
# Start Colima (macOS)
colima start --cpu 8 --memory 16 --disk 100

# Build and start services
docker compose -f docker-compose.prod.yml up --build -d

# Monitor startup
docker compose -f docker-compose.prod.yml logs -f backend

# Wait for model downloads (first time only)
# This can take 10-30 minutes depending on internet speed

# Verify deployment
curl https://api.pdfconverter.com/health
curl https://pdfconverter.com
```

### Rolling Updates

#### Zero-Downtime Deployment
```bash
#!/bin/bash
# deploy.sh - Zero-downtime deployment script

set -e

echo "Starting deployment..."

# Pull latest changes
git pull origin main

# Build new images
docker compose -f docker-compose.prod.yml build

# Update backend services one by one
echo "Updating backend services..."
for i in $(seq 1 2); do
    echo "Updating backend replica $i..."
    docker compose -f docker-compose.prod.yml up -d --no-deps --scale backend=1 backend
    sleep 30
    
    # Health check
    if ! curl -f http://localhost:8000/health; then
        echo "Health check failed for backend replica $i"
        exit 1
    fi
done

# Update frontend services
echo "Updating frontend services..."
docker compose -f docker-compose.prod.yml up -d --no-deps frontend

# Verify deployment
echo "Verifying deployment..."
sleep 10
if curl -f https://api.pdfconverter.com/health && curl -f https://pdfconverter.com; then
    echo "Deployment successful!"
else
    echo "Deployment verification failed!"
    exit 1
fi

echo "Deployment completed successfully!"
```

### Rollback Procedures

#### Quick Rollback
```bash
#!/bin/bash
# rollback.sh - Quick rollback script

set -e

PREVIOUS_TAG=${1:-"previous"}

echo "Rolling back to tag: $PREVIOUS_TAG"

# Checkout previous version
git checkout $PREVIOUS_TAG

# Rebuild and deploy
docker compose -f docker-compose.prod.yml build
docker compose -f docker-compose.prod.yml up -d

# Verify rollback
sleep 30
if curl -f https://api.pdfconverter.com/health; then
    echo "Rollback successful!"
else
    echo "Rollback failed!"
    exit 1
fi
```

## Monitoring and Observability

### Health Checks

#### Application Health Endpoints
```python
# Health check endpoints
GET /health                        # Basic health check
GET /api/health/detailed           # Comprehensive status
GET /api/models/status             # Model loading status
GET /api/metrics                   # Prometheus metrics
```

#### Monitoring Configuration
```yaml
# monitoring/prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'pdf-converter-backend'
    static_configs:
      - targets: ['backend:8000']
    metrics_path: '/api/metrics'
    scrape_interval: 30s

  - job_name: 'redis'
    static_configs:
      - targets: ['redis:6379']

  - job_name: 'nginx'
    static_configs:
      - targets: ['nginx:80']
```

### Logging Configuration

#### Structured Logging
```python
# backend/src/config/logging.py
import logging
import json
from datetime import datetime

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }
        
        if hasattr(record, 'correlation_id'):
            log_entry['correlation_id'] = record.correlation_id
        
        if hasattr(record, 'user_id'):
            log_entry['user_id'] = record.user_id
        
        if record.exc_info:
            log_entry['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_entry)

# Logging configuration
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'json': {
            '()': JSONFormatter,
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'json',
            'level': 'INFO',
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': '/app/logs/application.log',
            'maxBytes': 10485760,  # 10MB
            'backupCount': 5,
            'formatter': 'json',
            'level': 'INFO',
        },
    },
    'loggers': {
        'src': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}
```

### Alerting Rules

#### Prometheus Alerting Rules
```yaml
# monitoring/alert-rules.yml
groups:
  - name: pdf-converter-alerts
    rules:
      - alert: HighErrorRate
        expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.1
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "High error rate detected"
          description: "Error rate is {{ $value }} errors per second"

      - alert: HighMemoryUsage
        expr: container_memory_usage_bytes / container_spec_memory_limit_bytes > 0.9
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High memory usage"
          description: "Memory usage is {{ $value | humanizePercentage }}"

      - alert: ModelLoadingFailed
        expr: marker_models_loaded == 0
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "Marker models not loaded"
          description: "Marker models are not loaded, conversions will fail"

      - alert: ConversionQueueBacklog
        expr: conversion_queue_size > 100
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "Large conversion queue"
          description: "Conversion queue has {{ $value }} pending items"
```

## Security Configuration

### SSL/TLS Configuration

#### Nginx SSL Configuration
```nginx
# nginx/production.conf
events {
    worker_connections 1024;
}

http {
    upstream backend {
        server backend:8000;
    }
    
    upstream frontend {
        server frontend:3000;
    }
    
    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=upload:10m rate=2r/s;
    
    # SSL configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;
    
    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    
    # API server
    server {
        listen 443 ssl http2;
        server_name api.pdfconverter.com;
        
        ssl_certificate /etc/nginx/ssl/fullchain.pem;
        ssl_certificate_key /etc/nginx/ssl/privkey.pem;
        
        location = /health {
            proxy_pass http://backend;
        }

        # API rate limiting
        location /api/convert {
            limit_req zone=upload burst=5 nodelay;
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # Upload size limit
            client_max_body_size 50M;
            proxy_read_timeout 900s;
            proxy_send_timeout 900s;
        }
        
        location /api/ {
            limit_req zone=api burst=20 nodelay;
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
    
    # Frontend server
    server {
        listen 443 ssl http2;
        server_name pdfconverter.com;
        
        ssl_certificate /etc/nginx/ssl/fullchain.pem;
        ssl_certificate_key /etc/nginx/ssl/privkey.pem;
        
        location / {
            proxy_pass http://frontend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
    
    # HTTP to HTTPS redirect
    server {
        listen 80;
        server_name api.pdfconverter.com pdfconverter.com;
        return 301 https://$server_name$request_uri;
    }
}
```

### API Security

#### Rate Limiting Configuration
```python
# backend/src/middleware/rate_limiting.py
from fastapi import Request, HTTPException
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)

# Rate limiting decorators
@limiter.limit("100/minute")
async def general_rate_limit(request: Request):
    pass

@limiter.limit("10/minute")
async def upload_rate_limit(request: Request):
    pass

@limiter.limit("200/hour")
async def daily_rate_limit(request: Request):
    pass
```

## Backup and Recovery

### Data Backup Strategy

#### Model Cache Backup
```bash
#!/bin/bash
# backup-models.sh - Backup Marker models

BACKUP_DIR="/backups/marker-models"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Backup model cache
docker run --rm \
  -v marker_models:/source \
  -v "$BACKUP_DIR":/backup \
  alpine tar czf "/backup/marker-models-$TIMESTAMP.tar.gz" -C /source .

# Keep only last 7 backups
find "$BACKUP_DIR" -name "marker-models-*.tar.gz" -mtime +7 -delete

echo "Model backup completed: marker-models-$TIMESTAMP.tar.gz"
```

#### Configuration Backup
```bash
#!/bin/bash
# backup-config.sh - Backup configuration files

BACKUP_DIR="/backups/config"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

mkdir -p "$BACKUP_DIR"

# Backup configuration files
tar czf "$BACKUP_DIR/config-$TIMESTAMP.tar.gz" \
  .env.production \
  docker-compose.prod.yml \
  nginx/ \
  monitoring/ \
  ssl/

echo "Configuration backup completed: config-$TIMESTAMP.tar.gz"
```

### Disaster Recovery

#### Recovery Procedures
```bash
#!/bin/bash
# disaster-recovery.sh - Disaster recovery script

set -e

BACKUP_DIR="/backups"
MODEL_BACKUP="$1"
CONFIG_BACKUP="$2"

if [ -z "$MODEL_BACKUP" ] || [ -z "$CONFIG_BACKUP" ]; then
    echo "Usage: $0 <model-backup> <config-backup>"
    exit 1
fi

echo "Starting disaster recovery..."

# Stop services
docker compose -f docker-compose.prod.yml down

# Restore configuration
echo "Restoring configuration..."
tar xzf "$BACKUP_DIR/config/$CONFIG_BACKUP"

# Restore model cache
echo "Restoring model cache..."
docker volume create marker_models
docker run --rm \
  -v marker_models:/target \
  -v "$BACKUP_DIR/marker-models":/backup \
  alpine tar xzf "/backup/$MODEL_BACKUP" -C /target

# Start services
echo "Starting services..."
docker compose -f docker-compose.prod.yml up -d

# Wait for services to be ready
echo "Waiting for services to be ready..."
sleep 60

# Verify recovery
if curl -f https://api.pdfconverter.com/health; then
    echo "Disaster recovery completed successfully!"
else
    echo "Disaster recovery failed - services not responding"
    exit 1
fi
```

## Maintenance Procedures

### Regular Maintenance Tasks

#### Weekly Maintenance
```bash
#!/bin/bash
# weekly-maintenance.sh

echo "Starting weekly maintenance..."

# Clean up old logs
find /app/logs -name "*.log" -mtime +30 -delete

# Clean up temporary files
docker exec $(docker ps -q -f name=backend) find /tmp -name "*.pdf" -mtime +1 -delete

# Update Docker images
docker compose -f docker-compose.prod.yml pull

# Restart services if updates available
if docker compose -f docker-compose.prod.yml up -d --quiet-pull; then
    echo "Services updated and restarted"
fi

# Backup models and configuration
./backup-models.sh
./backup-config.sh

echo "Weekly maintenance completed"
```

#### Model Updates
```bash
#!/bin/bash
# update-models.sh - Update Marker models

echo "Updating Marker models..."

# Force model reload
curl -X POST https://api.pdfconverter.com/api/models/reload

# Monitor model loading
while true; do
    STATUS=$(curl -s https://api.pdfconverter.com/api/models/status | jq -r '.models_ready')
    if [ "$STATUS" = "true" ]; then
        echo "Models updated successfully"
        break
    fi
    echo "Waiting for models to load..."
    sleep 30
done
```

This comprehensive deployment guide provides all the necessary information and scripts for successfully deploying and maintaining the Marker-based PDF to Markdown converter in any environment.
