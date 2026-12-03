# PDF to Markdown Converter

A modern web application that converts PDF files to Markdown format using the powerful marker-pdf library with AI-powered layout detection and OCR capabilities.

## 🎉 Current Status: Phase 2 Complete!

**✅ Fully Working Application with Comprehensive Testing**

- **Backend**: 30/30 tests passing (100% success rate)
- **Frontend**: 23/23 tests passing (100% success rate)
- **Core Features**: All implemented and tested
- **Ready for**: Phase 3 (Performance & Reliability)

## Features

### ✅ Implemented (Phase 1 & 2)
- **PDF Upload**: Drag-and-drop interface with file validation
- **Real-time Conversion**: Progress tracking with Server-Sent Events
- **Markdown Preview**: Live preview with syntax highlighting
- **Download & Copy**: Export converted markdown or copy to clipboard
- **Error Handling**: Comprehensive error states and user feedback
- **Responsive Design**: Works on desktop and mobile devices
- **Comprehensive Testing**: Unit, integration, and component tests

### 🚧 Coming Next (Phase 3)
- Redis caching for improved performance
- Batch file processing
- Rate limiting and security enhancements
- Performance optimizations

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **marker-pdf** - AI-powered PDF to Markdown conversion
- **Pydantic** - Data validation and settings management
- **pytest** - Testing framework with 30 comprehensive tests

### Frontend
- **React 18** - Modern React with hooks
- **TypeScript** - Type-safe JavaScript
- **Tailwind CSS** - Utility-first CSS framework
- **Vite** - Fast build tool and dev server
- **Vitest** - Fast unit testing with 23 component tests

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- npm or yarn

### Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd pdf-to-markdown-converter
   ```

2. **Start development servers**
   ```bash
   ./start-dev.sh
   ```

3. **Access the application**
   - Frontend: http://127.0.0.1:3000
   - Backend API: http://127.0.0.1:8000
   - API Documentation: http://127.0.0.1:8000/docs

Both `start-dev.sh` and `start-prod.sh` serve the app only to this computer. Use
`start-prod.sh` to preview the production frontend build locally. It runs one
backend worker so uploads and status checks share the same in-memory job store.
For remote access, keep direct service listeners private and serve users through
a TLS reverse proxy.

With the app dependencies and `lsof` installed, run
`python3 tests/check_local_launchers.py` on a development machine with ports
3000 and 8000 free. The test checks the bind addresses and API proxy without
uploading a PDF. Pass `start-dev.sh` or `start-prod.sh` to check one launcher.

### Testing

**Backend Tests (30 tests)**
```bash
cd backend
source venv/bin/activate
python -m pytest tests/ -v
```

**Frontend Tests (23 tests)**
```bash
cd frontend
npm test -- --run
```

## API Endpoints

### Core Conversion API
- `POST /api/convert` - Upload and convert PDF
- `GET /api/convert/{job_id}` - Get conversion result
- `GET /api/convert/{job_id}/progress` - Get conversion progress
- `DELETE /api/convert/{job_id}` - Delete conversion job

### Utility Endpoints
- `GET /health` - Health check
- `GET /api/jobs` - List all conversion jobs

## Project Structure

```
pdf-to-markdown-converter/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/routes/     # API route handlers
│   │   ├── models/         # Pydantic models
│   │   ├── services/       # Business logic
│   │   └── config/         # Configuration
│   └── tests/              # Backend tests (30 tests)
│       ├── unit/           # Unit tests
│       └── integration/    # Integration tests
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── services/       # API services
│   │   └── types/          # TypeScript types
│   └── src/components/__tests__/  # Component tests (23 tests)
└── docs/                   # Documentation
```

## Development Workflow

This project follows an AI-assisted development approach:

1. **Phase 1**: Foundation (MVP) ✅ **Complete**
2. **Phase 2**: User Experience ✅ **Complete**
3. **Phase 3**: Performance & Reliability 🚧 **Next**
4. **Phase 4**: Production Deployment 📋 **Planned**

## Testing Strategy

### Backend Testing (30 tests)
- **Unit Tests**: PDF converter service with comprehensive mocking
- **Integration Tests**: All API endpoints with real HTTP requests
- **Error Handling**: Validation and conversion error scenarios
- **End-to-End**: Complete conversion workflow testing

### Frontend Testing (23 tests)
- **Component Tests**: FileUpload and ConversionProgress components
- **User Interactions**: Drag-and-drop, button clicks, form submissions
- **API Integration**: Mocked API responses and error states
- **Accessibility**: Basic accessibility testing

## Contributing

1. Follow the existing code style and patterns
2. Write tests for new functionality
3. Update documentation as needed
4. Use conventional commit messages

## License

MIT License - see LICENSE file for details

---

**Built with ❤️ using AI-assisted development**
