# Technical Requirements - PDF to Markdown Converter with Marker

## System Architecture

### High-Level Architecture
```
┌─────────────────────────────────────────────────────────────────┐
│                        Load Balancer                           │
└─────────────────────┬───────────────────────────────────────────┘
                      │
┌─────────────────────┴───────────────────────────────────────────┐
│                    Frontend (React)                            │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐│
│  │ File Upload │ │ Progress UI │ │ Markdown    │ │ Error       ││
│  │ Component   │ │ Component   │ │ Viewer      │ │ Handling    ││
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘│
└─────────────────────┬───────────────────────────────────────────┘
                      │ HTTP/WebSocket
┌─────────────────────┴───────────────────────────────────────────┐
│                   Backend (FastAPI)                            │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐│
│  │ API Gateway │ │ Task Queue  │ │ Progress    │ │ File        ││
│  │             │ │ Manager     │ │ Tracker     │ │ Manager     ││
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘│
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐│
│  │ Marker      │ │ Cache       │ │ Quality     │ │ Error       ││
│  │ Service     │ │ Service     │ │ Metrics     │ │ Handler     ││
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘│
└─────────────────────┬───────────────────────────────────────────┘
                      │
┌─────────────────────┴───────────────────────────────────────────┐
│                  Marker Engine                                 │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐│
│  │ Layout      │ │ Text        │ │ Table       │ │ Formula     ││
│  │ Detection   │ │ Extraction  │ │ Recognition │ │ Extraction  ││
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘│
└─────────────────────────────────────────────────────────────────┘
```

### Technology Stack

#### Frontend Stack
- **Framework**: React 18.2.0
- **Language**: TypeScript 4.9.5+
- **Styling**: Tailwind CSS 3.4.17
- **Icons**: Lucide React 0.294.0
- **Markdown Rendering**: react-markdown 10.1.0 with remark-gfm
- **File Upload**: react-dropzone 14.2.3
- **HTTP Client**: Axios 1.6.2
- **Build Tool**: Create React App 5.0.1

#### Backend Stack
- **Framework**: FastAPI 0.115.12
- **Language**: Python 3.11+
- **PDF Processing**: marker-pdf 1.7.3
- **Data Validation**: Pydantic 2.11.5
- **Async Runtime**: uvicorn 0.34.2 with uvloop
- **File Handling**: python-multipart 0.0.20
- **Environment**: python-dotenv 1.1.0

#### Infrastructure Stack
- **Containerization**: Docker with Colima
- **Orchestration**: Docker Compose
- **Caching**: Redis 7-alpine
- **Model Storage**: Persistent Docker volumes
- **Monitoring**: Health check endpoints
- **Logging**: Structured logging with correlation IDs

## Detailed Technical Specifications

### Backend API Specification

#### Core Endpoints

##### Conversion Endpoints
```python
# POST /api/convert
@app.post("/api/convert")
async def convert_pdf(
    file: UploadFile = File(...),
    options: ConversionOptions = Depends(),
    task_id: Optional[str] = None
) -> ConversionResponse:
    """
    Upload and convert PDF to Markdown
    
    Parameters:
    - file: PDF file (max 50MB)
    - options: Conversion configuration
    - task_id: Optional custom task ID
    
    Returns:
    - task_id: Unique identifier for tracking
    - status: Initial conversion status
    - estimated_time: Estimated completion time
    """

# GET /api/convert/progress/{task_id}
@app.get("/api/convert/progress/{task_id}")
async def get_conversion_progress(task_id: str) -> ProgressResponse:
    """
    Get real-time conversion progress
    
    Returns:
    - progress: Percentage complete (0-100)
    - stage: Current processing stage
    - message: Human-readable status message
    - estimated_remaining: Time remaining estimate
    """

# GET /api/convert/result/{task_id}
@app.get("/api/convert/result/{task_id}")
async def get_conversion_result(task_id: str) -> ConversionResult:
    """
    Retrieve conversion result
    
    Returns:
    - markdown: Converted markdown content
    - metadata: Processing metadata
    - quality_score: Conversion quality metrics
    - processing_time: Total processing duration
    """

# DELETE /api/convert/{task_id}
@app.delete("/api/convert/{task_id}")
async def cancel_conversion(task_id: str) -> CancellationResponse:
    """Cancel ongoing conversion"""
```

##### Batch Processing Endpoints
```python
# POST /api/convert/batch
@app.post("/api/convert/batch")
async def convert_batch(
    files: List[UploadFile] = File(...),
    options: BatchConversionOptions = Depends()
) -> BatchConversionResponse:
    """
    Convert multiple PDFs in batch
    
    Parameters:
    - files: List of PDF files
    - options: Batch processing configuration
    
    Returns:
    - batch_id: Unique batch identifier
    - task_ids: Individual task identifiers
    - estimated_total_time: Total processing estimate
    """

# GET /api/convert/batch/{batch_id}
@app.get("/api/convert/batch/{batch_id}")
async def get_batch_progress(batch_id: str) -> BatchProgressResponse:
    """Get batch conversion progress"""
```

##### System Management Endpoints
```python
# GET /api/health
@app.get("/api/health")
async def health_check() -> HealthResponse:
    """Basic health check"""

# GET /api/health/detailed
@app.get("/api/health/detailed")
async def detailed_health() -> DetailedHealthResponse:
    """Comprehensive system status"""

# GET /api/models/status
@app.get("/api/models/status")
async def model_status() -> ModelStatusResponse:
    """Marker model loading status"""

# POST /api/models/reload
@app.post("/api/models/reload")
async def reload_models() -> ModelReloadResponse:
    """Force reload of Marker models"""
```

#### Data Models

##### Request Models
```python
from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import datetime

class ConversionOptions(BaseModel):
    """Configuration options for PDF conversion"""
    extract_images: bool = Field(True, description="Extract and describe images")
    extract_tables: bool = Field(True, description="Extract tables as markdown")
    extract_formulas: bool = Field(True, description="Extract mathematical formulas")
    max_pages: Optional[int] = Field(None, ge=1, le=1000, description="Maximum pages to process")
    quality_level: Literal["fast", "balanced", "high"] = Field("balanced", description="Processing quality level")
    output_format: Literal["markdown", "html"] = Field("markdown", description="Output format")
    include_metadata: bool = Field(True, description="Include document metadata")
    preserve_formatting: bool = Field(True, description="Preserve text formatting")

class BatchConversionOptions(ConversionOptions):
    """Options for batch conversion"""
    max_concurrent: int = Field(3, ge=1, le=10, description="Maximum concurrent conversions")
    priority: Literal["fifo", "size", "complexity"] = Field("fifo", description="Processing priority")
    callback_url: Optional[str] = Field(None, description="Webhook URL for completion notification")
```

##### Response Models
```python
class ConversionResponse(BaseModel):
    """Response for conversion initiation"""
    task_id: str
    status: ConversionStatus
    estimated_time: Optional[int] = None  # seconds
    file_info: FileInfo

class ProgressResponse(BaseModel):
    """Real-time progress information"""
    task_id: str
    progress: int = Field(ge=0, le=100)  # percentage
    stage: ProcessingStage
    message: str
    estimated_remaining: Optional[int] = None  # seconds
    current_page: Optional[int] = None
    total_pages: Optional[int] = None

class ConversionResult(BaseModel):
    """Final conversion result"""
    task_id: str
    status: ConversionStatus
    markdown: Optional[str] = None
    metadata: ConversionMetadata
    quality_metrics: QualityMetrics
    error: Optional[ErrorInfo] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

class ConversionMetadata(BaseModel):
    """Metadata about the conversion process"""
    filename: str
    file_size: int
    pages: int
    processing_time: float
    marker_version: str
    model_versions: Dict[str, str]
    images_extracted: int = 0
    tables_extracted: int = 0
    formulas_extracted: int = 0
    warnings: List[str] = []

class QualityMetrics(BaseModel):
    """Quality assessment metrics"""
    overall_score: float = Field(ge=0, le=1)
    text_extraction_score: float = Field(ge=0, le=1)
    structure_preservation_score: float = Field(ge=0, le=1)
    table_accuracy_score: Optional[float] = Field(None, ge=0, le=1)
    formula_accuracy_score: Optional[float] = Field(None, ge=0, le=1)
    confidence_level: Literal["low", "medium", "high"]
```

##### Enumeration Types
```python
from enum import Enum

class ConversionStatus(str, Enum):
    PENDING = "pending"
    UPLOADING = "uploading"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ProcessingStage(str, Enum):
    UPLOAD = "upload"
    VALIDATION = "validation"
    QUEUE = "queue"
    LAYOUT_DETECTION = "layout_detection"
    TEXT_EXTRACTION = "text_extraction"
    TABLE_PROCESSING = "table_processing"
    FORMULA_EXTRACTION = "formula_extraction"
    IMAGE_PROCESSING = "image_processing"
    MARKDOWN_GENERATION = "markdown_generation"
    QUALITY_ASSESSMENT = "quality_assessment"
    FINALIZATION = "finalization"

class ErrorType(str, Enum):
    VALIDATION_ERROR = "validation_error"
    PROCESSING_ERROR = "processing_error"
    TIMEOUT_ERROR = "timeout_error"
    RESOURCE_ERROR = "resource_error"
    SYSTEM_ERROR = "system_error"
```

### Frontend Technical Specifications

#### Component Architecture
```typescript
// Core application structure
interface AppState {
  currentFile: File | null;
  conversionStatus: ConversionStatus;
  progress: ProgressData;
  result: ConversionResult | null;
  error: ErrorState | null;
  isLoading: boolean;
  history: ConversionHistory[];
}

// Main components
const App: React.FC = () => {
  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <main className="container mx-auto px-4 py-8">
        <FileUploadSection />
        <ConversionProgressSection />
        <ResultsSection />
      </main>
      <Footer />
    </div>
  );
};

// File upload component
interface FileUploadProps {
  onFileSelect: (file: File) => void;
  onConversionStart: (options: ConversionOptions) => void;
  isLoading: boolean;
  maxFileSize: number;
}

const FileUpload: React.FC<FileUploadProps> = ({
  onFileSelect,
  onConversionStart,
  isLoading,
  maxFileSize
}) => {
  // Implementation with react-dropzone
};

// Progress tracking component
interface ProgressTrackerProps {
  taskId: string;
  onProgressUpdate: (progress: ProgressData) => void;
  onCompletion: (result: ConversionResult) => void;
  onError: (error: ErrorState) => void;
}

const ProgressTracker: React.FC<ProgressTrackerProps> = ({
  taskId,
  onProgressUpdate,
  onCompletion,
  onError
}) => {
  // Server-sent events implementation
  useEffect(() => {
    const eventSource = new EventSource(`/api/convert/progress/${taskId}/stream`);
    // Handle progress updates
  }, [taskId]);
};
```

#### State Management
```typescript
// Context for global state
interface AppContextType {
  state: AppState;
  dispatch: React.Dispatch<AppAction>;
  api: ApiService;
}

// Actions for state updates
type AppAction =
  | { type: 'SET_FILE'; payload: File }
  | { type: 'SET_STATUS'; payload: ConversionStatus }
  | { type: 'UPDATE_PROGRESS'; payload: ProgressData }
  | { type: 'SET_RESULT'; payload: ConversionResult }
  | { type: 'SET_ERROR'; payload: ErrorState }
  | { type: 'CLEAR_STATE' };

// Reducer for state management
const appReducer = (state: AppState, action: AppAction): AppState => {
  switch (action.type) {
    case 'SET_FILE':
      return { ...state, currentFile: action.payload, error: null };
    case 'SET_STATUS':
      return { ...state, conversionStatus: action.payload };
    // ... other cases
    default:
      return state;
  }
};
```

#### API Service Layer
```typescript
class ApiService {
  private baseURL: string;
  private timeout: number;

  constructor(baseURL: string, timeout: number = 30000) {
    this.baseURL = baseURL;
    this.timeout = timeout;
  }

  async uploadAndConvert(
    file: File,
    options: ConversionOptions
  ): Promise<ConversionResponse> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('options', JSON.stringify(options));

    const response = await fetch(`${this.baseURL}/api/convert`, {
      method: 'POST',
      body: formData,
      signal: AbortSignal.timeout(this.timeout)
    });

    if (!response.ok) {
      throw new ApiError(response.status, await response.text());
    }

    return response.json();
  }

  async getProgress(taskId: string): Promise<ProgressResponse> {
    const response = await fetch(`${this.baseURL}/api/convert/progress/${taskId}`);
    
    if (!response.ok) {
      throw new ApiError(response.status, await response.text());
    }

    return response.json();
  }

  async getResult(taskId: string): Promise<ConversionResult> {
    const response = await fetch(`${this.baseURL}/api/convert/result/${taskId}`);
    
    if (!response.ok) {
      throw new ApiError(response.status, await response.text());
    }

    return response.json();
  }

  // Server-sent events for real-time updates
  createProgressStream(taskId: string): EventSource {
    return new EventSource(`${this.baseURL}/api/convert/progress/${taskId}/stream`);
  }
}
```

### Infrastructure Requirements

#### Docker Configuration

##### Development Environment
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
      - ENVIRONMENT=development
      - LOG_LEVEL=DEBUG
      - ENABLE_HOT_RELOAD=true
      - MARKER_DEVICE=cpu
      - REDIS_URL=redis://redis:6379
      - HF_HOME=/app/.cache/huggingface
      - TRANSFORMERS_CACHE=/app/.cache/transformers
    volumes:
      - ./backend:/app
      - marker_models:/app/.cache
      - ./logs:/app/logs
    depends_on:
      - redis
    command: ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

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

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    command: ["redis-server", "--appendonly", "yes"]

volumes:
  marker_models:
  redis_data:
```

##### Production Environment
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
    environment:
      - ENVIRONMENT=production
      - LOG_LEVEL=INFO
      - MARKER_DEVICE=auto
      - MAX_CONCURRENT_CONVERSIONS=3
      - REDIS_URL=redis://redis:6379
      - MARKER_TIMEOUT=600
      - MAX_FILE_SIZE=52428800  # 50MB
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
    depends_on:
      - redis
    restart: unless-stopped

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.prod
    ports:
      - "127.0.0.1:3000:3000"
    environment:
      - REACT_APP_API_URL=http://localhost:8000
      - REACT_APP_ENV=production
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

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - frontend
      - backend
    restart: unless-stopped

volumes:
  marker_models:
  redis_data:
```

#### Resource Requirements

##### Minimum System Requirements
- **CPU**: 4 cores (x86_64)
- **RAM**: 8GB
- **Storage**: 20GB available space
- **Network**: Stable internet connection for model downloads
- **OS**: Linux, macOS, or Windows with WSL2

##### Recommended System Requirements
- **CPU**: 8 cores (x86_64) with AVX2 support
- **RAM**: 16GB
- **Storage**: 50GB SSD
- **GPU**: Optional NVIDIA GPU with 8GB+ VRAM for faster processing
- **Network**: High-speed internet for initial model downloads

##### Model Storage Requirements
- **Text Detection Model**: ~500MB
- **Layout Recognition Model**: ~1.2GB
- **Table Recognition Model**: ~800MB
- **OCR Models**: ~2GB
- **Total Cache Size**: ~5GB

### Performance Requirements

#### Response Time Targets
- **File Upload**: < 5 seconds for 50MB files
- **Conversion Initiation**: < 2 seconds
- **Progress Updates**: < 500ms latency
- **Small Documents** (< 10 pages): < 30 seconds
- **Medium Documents** (10-50 pages): < 2 minutes
- **Large Documents** (50+ pages): < 5 minutes

#### Throughput Targets
- **Concurrent Users**: 100+ simultaneous users
- **Conversion Queue**: 1000+ queued conversions
- **Daily Volume**: 10,000+ document conversions
- **Peak Load**: 50 conversions per minute

#### Quality Targets
- **Text Extraction Accuracy**: > 95%
- **Table Recognition Accuracy**: > 90%
- **Structure Preservation**: > 95%
- **Formula Recognition**: > 85%
- **Overall Quality Score**: > 90%

### Security Requirements

#### File Upload Security
- **File Type Validation**: Strict PDF MIME type checking
- **File Size Limits**: Maximum 50MB per file
- **Virus Scanning**: Integration with ClamAV or similar
- **Content Validation**: PDF structure validation
- **Temporary Storage**: Secure cleanup after processing

#### API Security
- **Rate Limiting**: 100 requests per minute per IP
- **Input Validation**: Comprehensive request validation
- **Error Handling**: No sensitive information in error responses
- **CORS Configuration**: Restricted cross-origin access
- **Authentication**: Optional API key authentication

#### Data Protection
- **Encryption in Transit**: HTTPS/TLS 1.3
- **Encryption at Rest**: Encrypted storage volumes
- **Data Retention**: Automatic cleanup after 24 hours
- **Privacy**: No persistent storage of user documents
- **Audit Logging**: Comprehensive access logging

This technical specification provides the complete foundation for implementing a robust, scalable PDF to Markdown converter using Marker as the core engine. 