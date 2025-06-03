import pytest
import tempfile
import os
from pathlib import Path
from fastapi.testclient import TestClient
from unittest.mock import Mock

from app.main import app
from app.config.logging_config import setup_logging


@pytest.fixture(scope="session")
def test_client():
    """Create a test client for the FastAPI app"""
    # Setup logging for tests
    setup_logging()
    
    with TestClient(app) as client:
        yield client


@pytest.fixture
def sample_pdf_file():
    """Create a sample PDF file for testing"""
    # Create a minimal PDF content (this is a very basic PDF structure)
    pdf_content = b"""%PDF-1.4
1 0 obj
<<
/Type /Catalog
/Pages 2 0 R
>>
endobj

2 0 obj
<<
/Type /Pages
/Kids [3 0 R]
/Count 1
>>
endobj

3 0 obj
<<
/Type /Page
/Parent 2 0 R
/MediaBox [0 0 612 792]
/Contents 4 0 R
>>
endobj

4 0 obj
<<
/Length 44
>>
stream
BT
/F1 12 Tf
72 720 Td
(Hello World) Tj
ET
endstream
endobj

xref
0 5
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000206 00000 n 
trailer
<<
/Size 5
/Root 1 0 R
>>
startxref
300
%%EOF"""
    
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as f:
        f.write(pdf_content)
        f.flush()
        yield f.name
    
    # Cleanup
    try:
        os.unlink(f.name)
    except FileNotFoundError:
        pass


@pytest.fixture
def sample_text_file():
    """Create a sample text file for testing invalid file types"""
    with tempfile.NamedTemporaryFile(suffix='.txt', delete=False, mode='w') as f:
        f.write("This is a text file, not a PDF")
        f.flush()
        yield f.name
    
    # Cleanup
    try:
        os.unlink(f.name)
    except FileNotFoundError:
        pass


@pytest.fixture
def mock_marker_service():
    """Mock the marker service for testing"""
    mock = Mock()
    mock.convert_pdf_to_markdown.return_value = {
        'markdown_content': '# Test Document\n\nThis is a test document.',
        'processing_time': 1.5,
        'page_count': 1,
        'word_count': 6
    }
    return mock


@pytest.fixture
def test_data_dir():
    """Get the test data directory path"""
    return Path(__file__).parent.parent.parent / "test-data"


@pytest.fixture
def real_test_pdf(test_data_dir):
    """Get a real test PDF file if available"""
    pdf_dir = test_data_dir / "pdfs"
    if pdf_dir.exists():
        pdf_files = list(pdf_dir.glob("*.pdf"))
        if pdf_files:
            return pdf_files[0]
    return None


@pytest.fixture(autouse=True)
def cleanup_logs():
    """Clean up log files after each test"""
    yield
    # Clean up any test log files
    log_dir = Path("logs")
    if log_dir.exists():
        for log_file in log_dir.glob("test_*.log"):
            try:
                log_file.unlink()
            except FileNotFoundError:
                pass 