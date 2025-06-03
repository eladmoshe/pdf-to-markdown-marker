# PDF to Markdown Converter - Fresh Start with Marker

## Quick Start

### 🚀 One-Command Startup

**For Development (with hot reload):**
```bash
./start-dev.sh
```

**For Production:**
```bash
./start-prod.sh
```

**To Stop All Services:**
```bash
./stop-services.sh
```

### What These Scripts Do

- **`start-dev.sh`**: Starts both backend and frontend in development mode with hot reload, health checks, and live log streaming
- **`start-prod.sh`**: Builds and starts both services in production mode with optimized settings
- **`stop-services.sh`**: Cleanly stops all running services

### Services & URLs

Once started, you can access:
- 🚀 **Frontend**: http://localhost:3000
- 🔧 **Backend API**: http://localhost:8000
- 📚 **API Documentation**: http://localhost:8000/docs
- ❤️ **Health Check**: http://localhost:8000/health

### Logs

All logs are saved to the `logs/` directory:
- `logs/backend.log` - Backend development logs
- `logs/frontend.log` - Frontend development logs
- `logs/backend-prod.log` - Backend production logs
- `logs/frontend-prod.log` - Frontend production logs

View live logs: `tail -f logs/backend.log logs/frontend.log`

### Prerequisites

Before running the scripts, ensure you have:

1. **Backend Setup**:
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Frontend Setup**:
   ```bash
   cd frontend
   npm install
   ```

## Project Overview

This document contains all specifications, testing requirements, and assets needed to build a modern PDF to Markdown converter using Marker as the core conversion engine. This is a complete rebuild based on lessons learned from the previous implementation.

## Executive Summary

### What We're Building
A web application that converts PDF documents to clean, well-formatted Markdown using Marker's ML-powered document understanding capabilities.

### Why Marker?
- **Purpose-Built**: Specifically designed for PDF to Markdown conversion
- **ML-Powered**: Uses neural networks for superior document understanding
- **Production Ready**: Handles complex layouts, tables, and formatting
- **Active Development**: Well-maintained with regular improvements

### Key Requirements
- **Frontend**: React + TypeScript with modern UI
- **Backend**: FastAPI with Marker integration
- **Deployment**: Docker with Colima (organizational requirement)
- **Testing**: Comprehensive test suite with quality metrics

## Architecture Overview

### System Components
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend │    │  FastAPI Backend │    │  Marker Engine  │
│                 │    │                 │    │                 │
│ • File Upload   │◄──►│ • API Endpoints │◄──►│ • PDF Processing│
│ • Progress UI   │    │ • Progress Track│    │ • ML Models     │
│ • Markdown View │    │ • Error Handling│    │ • Layout Detect │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Technology Stack
- **Frontend**: React 18, TypeScript, Tailwind CSS, Lucide Icons
- **Backend**: FastAPI, Python 3.11+, Marker-PDF, Pydantic
- **Infrastructure**: Docker, Colima, Redis (caching), Persistent volumes
- **Testing**: Jest (frontend), pytest (backend), integration tests

## Functional Requirements

### Core Features
1. **PDF Upload & Validation**
   - Drag-and-drop file upload
   - File type and size validation (max 50MB)
   - Progress tracking during upload

2. **PDF to Markdown Conversion**
   - High-quality conversion using Marker
   - Support for complex layouts and tables
   - Mathematical formula extraction (LaTeX)
   - Image handling and OCR capabilities

3. **Real-time Progress Tracking**
   - Server-sent events for live updates
   - Detailed progress stages with percentages
   - Error reporting and recovery

4. **Markdown Preview & Export**
   - Live preview with GitHub Flavored Markdown
   - Syntax highlighting for code blocks
   - Download as .md file
   - Copy to clipboard functionality

5. **Quality Assurance**
   - Conversion accuracy metrics
   - Error detection and reporting
   - Fallback strategies for edge cases

### Advanced Features
1. **Batch Processing**
   - Multiple file upload support
   - Queue management for large files
   - Parallel processing capabilities

2. **Caching System**
   - Redis-based result caching
   - Cache by file hash to avoid reprocessing
   - Configurable cache expiration

3. **API Features**
   - RESTful API with OpenAPI documentation
   - Async processing with status endpoints
   - Webhook support for completion notifications

## Technical Specifications

### Backend API Endpoints

#### Core Conversion
```
POST /api/convert
- Upload PDF and start conversion
- Returns: task_id for tracking

GET /api/convert/progress/{task_id}
- Get conversion progress
- Returns: progress percentage and status

GET /api/convert/result/{task_id}
- Get conversion result
- Returns: markdown content and metadata

POST /api/convert/batch
- Upload multiple PDFs
- Returns: batch_id for tracking
```

#### System Management
```
GET /api/health
- Basic health check
- Returns: service status

GET /api/health/detailed
- Comprehensive system status
- Returns: model status, cache info, metrics

GET /api/models/status
- Marker model loading status
- Returns: model availability and versions
```

### Data Models

#### Conversion Request
```python
class ConversionRequest(BaseModel):
    file: UploadFile
    options: ConversionOptions = ConversionOptions()
    callback_url: Optional[str] = None

class ConversionOptions(BaseModel):
    extract_images: bool = True
    extract_tables: bool = True
    extract_formulas: bool = True
    max_pages: Optional[int] = None
    quality_level: Literal["fast", "balanced", "high"] = "balanced"
```

#### Conversion Result
```python
class ConversionResult(BaseModel):
    task_id: str
    status: ConversionStatus
    markdown: Optional[str] = None
    metadata: ConversionMetadata
    error: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

class ConversionMetadata(BaseModel):
    filename: str
    file_size: int
    pages: int
    processing_time: float
    quality_score: Optional[float] = None
    images_extracted: int = 0
    tables_extracted: int = 0
    formulas_extracted: int = 0
```

### Frontend Components

#### Core Components
```typescript
// Main application container
<App />
  ├── <Header />
  ├── <FileUpload />
  ├── <ConversionProgress />
  ├── <MarkdownPreview />
  └── <Footer />

// Specialized components
<FileDropzone />        // Drag-and-drop upload
<ProgressTracker />     // Real-time progress display
<MarkdownViewer />      // Rendered markdown preview
<ErrorBoundary />       // Error handling
<LoadingSpinner />      // Loading states
```

#### State Management
```typescript
interface AppState {
  currentFile: File | null;
  conversionStatus: ConversionStatus;
  progress: number;
  result: ConversionResult | null;
  error: string | null;
  isLoading: boolean;
}

enum ConversionStatus {
  IDLE = 'idle',
  UPLOADING = 'uploading',
  PROCESSING = 'processing',
  COMPLETED = 'completed',
  FAILED = 'failed'
}
```

## Quality Requirements

### Performance Targets
- **Conversion Speed**: < 30 seconds for typical documents (< 20 pages)
- **Accuracy**: > 95% text extraction accuracy
- **Uptime**: 99.9% service availability
- **Response Time**: < 2 seconds for API responses

### Quality Metrics
- **Text Accuracy**: Levenshtein distance comparison
- **Structure Preservation**: Heading hierarchy validation
- **Table Accuracy**: Cell content and structure validation
- **Formula Accuracy**: LaTeX syntax validation

### Error Handling
- **Graceful Degradation**: Fallback to basic text extraction
- **User Feedback**: Clear error messages and recovery suggestions
- **Logging**: Comprehensive error tracking and monitoring
- **Retry Logic**: Automatic retry for transient failures

## Testing Strategy

### Test Categories

#### Unit Tests
```python
# Backend unit tests
tests/unit/
├── test_marker_service.py      # Core conversion logic
├── test_file_validator.py      # File validation
├── test_progress_tracker.py    # Progress tracking
├── test_cache_service.py       # Caching functionality
└── test_error_handler.py       # Error handling

# Frontend unit tests
frontend/src/tests/
├── components/
│   ├── FileUpload.test.tsx
│   ├── ProgressTracker.test.tsx
│   └── MarkdownViewer.test.tsx
└── services/
    ├── api.test.ts
    └── utils.test.ts
```

#### Integration Tests
```python
tests/integration/
├── test_conversion_pipeline.py    # End-to-end conversion
├── test_api_endpoints.py          # API functionality
├── test_progress_tracking.py      # Real-time updates
├── test_batch_processing.py       # Multiple file handling
└── test_error_scenarios.py        # Error conditions
```

#### Performance Tests
```python
tests/performance/
├── test_conversion_speed.py       # Speed benchmarks
├── test_memory_usage.py           # Resource consumption
├── test_concurrent_users.py       # Load testing
└── test_large_files.py            # Large document handling
```

### Test Data Requirements

#### PDF Test Files
- **Basic Documents**: Simple text with headings
- **Complex Layouts**: Multi-column, mixed content
- **Table-Heavy**: Various table formats and structures
- **Mathematical**: Documents with formulas and equations
- **Image-Rich**: Documents with embedded images
- **Large Files**: Documents > 100 pages
- **Edge Cases**: Corrupted, password-protected, scanned PDFs

#### Expected Outputs
- **Ground Truth Markdown**: Hand-verified correct outputs
- **Quality Metrics**: Accuracy scores for each test case
- **Performance Baselines**: Expected processing times

## Deployment Requirements

### Environment Configuration

#### Development Environment
```yaml
# docker-compose.dev.yml
services:
  backend:
    environment:
      - ENVIRONMENT=development
      - LOG_LEVEL=DEBUG
      - ENABLE_HOT_RELOAD=true
      - MARKER_DEVICE=cpu  # For development
    volumes:
      - ./backend:/app
      - marker_models:/app/.cache

  frontend:
    environment:
      - REACT_APP_ENV=development
      - REACT_APP_API_URL=http://localhost:8000
    volumes:
      - ./frontend:/app
      - /app/node_modules
```

#### Production Environment
```yaml
# docker-compose.prod.yml
services:
  backend:
    environment:
      - ENVIRONMENT=production
      - LOG_LEVEL=INFO
      - ENABLE_HOT_RELOAD=false
      - MARKER_DEVICE=auto  # Use GPU if available
      - MAX_CONCURRENT_CONVERSIONS=3
      - REDIS_URL=redis://redis:6379
    deploy:
      resources:
        limits:
          memory: 8G
          cpus: '4.0'

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
```

### Resource Requirements

#### Minimum System Requirements
- **CPU**: 4 cores
- **RAM**: 8GB
- **Storage**: 20GB (including model cache)
- **Network**: Stable internet for model downloads

#### Recommended System Requirements
- **CPU**: 8 cores
- **RAM**: 16GB
- **Storage**: 50GB SSD
- **GPU**: Optional, for faster processing

### Security Considerations

#### File Upload Security
- **File Type Validation**: Strict PDF-only uploads
- **Size Limits**: Maximum 50MB per file
- **Virus Scanning**: Integration with antivirus services
- **Temporary Storage**: Secure cleanup of uploaded files

#### API Security
- **Rate Limiting**: Prevent abuse and DoS attacks
- **Input Validation**: Comprehensive request validation
- **Error Sanitization**: No sensitive data in error messages
- **CORS Configuration**: Proper cross-origin settings

## Development Guidelines

### Code Quality Standards
- **Type Safety**: Full TypeScript coverage (frontend), Python type hints (backend)
- **Testing**: Minimum 80% code coverage
- **Documentation**: Comprehensive API documentation with OpenAPI
- **Linting**: ESLint (frontend), flake8 (backend)
- **Formatting**: Prettier (frontend), black (backend)

### Git Workflow
- **Branch Strategy**: Feature branches with PR reviews
- **Commit Messages**: Conventional commits format
- **CI/CD**: Automated testing and deployment
- **Code Reviews**: Required for all changes

### Monitoring and Observability
- **Logging**: Structured logging with correlation IDs
- **Metrics**: Prometheus-compatible metrics
- **Health Checks**: Comprehensive health endpoints
- **Error Tracking**: Integration with error monitoring services

## Migration Considerations

### Data Migration
- **No Data Migration Required**: Stateless conversion service
- **Configuration Migration**: Environment variable mapping
- **API Compatibility**: Maintain backward compatibility where possible

### Rollback Strategy
- **Feature Flags**: Gradual rollout capability
- **Blue-Green Deployment**: Zero-downtime deployments
- **Database Backups**: Regular backup procedures
- **Monitoring**: Real-time performance monitoring

## Success Criteria

### Technical Success Metrics
- **Conversion Accuracy**: > 95% compared to manual conversion
- **Performance**: < 30 seconds for typical documents
- **Reliability**: < 1% error rate
- **Scalability**: Handle 100+ concurrent users

### Business Success Metrics
- **User Satisfaction**: > 4.5/5 user rating
- **Adoption Rate**: 80% of users prefer new system
- **Support Tickets**: < 5% increase in support requests
- **Cost Efficiency**: 50% reduction in processing costs

## Next Steps

### Phase 1: Foundation (Week 1-2)
1. Set up development environment with Marker
2. Create basic API structure with FastAPI
3. Implement core conversion functionality
4. Set up testing framework

### Phase 2: Core Features (Week 3-4)
1. Build React frontend with file upload
2. Implement progress tracking
3. Add markdown preview functionality
4. Create comprehensive test suite

### Phase 3: Advanced Features (Week 5-6)
1. Add batch processing capabilities
2. Implement caching system
3. Add quality metrics and monitoring
4. Performance optimization

### Phase 4: Production Ready (Week 7-8)
1. Security hardening
2. Production deployment setup
3. Monitoring and alerting
4. Documentation and training

This specification provides a complete foundation for building a robust, production-ready PDF to Markdown converter using Marker as the core engine. 