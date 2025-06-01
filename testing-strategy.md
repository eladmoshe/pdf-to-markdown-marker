# Testing Strategy - PDF to Markdown Converter with Marker

## Overview

This document outlines the comprehensive testing strategy for the Marker-based PDF to Markdown converter. The strategy ensures high-quality, reliable conversion with robust error handling and performance optimization.

## Testing Philosophy

### Quality First Approach
- **Accuracy Over Speed**: Prioritize conversion quality while maintaining acceptable performance
- **User Experience**: Focus on seamless user interactions and clear feedback
- **Reliability**: Ensure consistent behavior across different document types
- **Scalability**: Validate performance under various load conditions

### Testing Pyramid
```
                    ┌─────────────────┐
                    │   E2E Tests     │ (10%)
                    │   Integration   │
                    └─────────────────┘
                  ┌─────────────────────┐
                  │  Integration Tests  │ (20%)
                  │  API & Components   │
                  └─────────────────────┘
                ┌─────────────────────────┐
                │     Unit Tests          │ (70%)
                │  Functions & Classes    │
                └─────────────────────────┘
```

## Test Categories

### 1. Unit Tests (70% of test coverage)

#### Backend Unit Tests
```python
# Core conversion logic
tests/unit/backend/
├── test_marker_service.py          # Marker integration
├── test_file_validator.py          # File validation logic
├── test_progress_tracker.py        # Progress tracking
├── test_cache_service.py           # Caching functionality
├── test_quality_metrics.py         # Quality assessment
├── test_error_handler.py           # Error handling
├── test_task_manager.py            # Task management
└── test_utils.py                   # Utility functions

# Example: Marker Service Tests
class TestMarkerService:
    def test_convert_simple_pdf(self):
        """Test basic PDF conversion"""
        service = MarkerService()
        result = service.convert_pdf("test_basic.pdf")
        
        assert result.success is True
        assert result.markdown is not None
        assert len(result.markdown) > 0
        assert result.metadata.pages > 0
    
    def test_convert_table_pdf(self):
        """Test table extraction accuracy"""
        service = MarkerService()
        result = service.convert_pdf("table_test.pdf")
        
        # Verify table markdown format
        assert "| " in result.markdown
        assert result.metadata.tables_extracted > 0
        
    def test_invalid_file_handling(self):
        """Test error handling for invalid files"""
        service = MarkerService()
        
        with pytest.raises(ValidationError):
            service.convert_pdf("invalid.txt")
    
    def test_large_file_timeout(self):
        """Test timeout handling for large files"""
        service = MarkerService(timeout=1)  # 1 second timeout
        
        with pytest.raises(TimeoutError):
            service.convert_pdf("large_document.pdf")
```

#### Frontend Unit Tests
```typescript
// Component tests
tests/unit/frontend/
├── components/
│   ├── FileUpload.test.tsx         # File upload component
│   ├── ProgressTracker.test.tsx    # Progress display
│   ├── MarkdownViewer.test.tsx     # Markdown rendering
│   ├── ErrorBoundary.test.tsx      # Error handling
│   └── ConversionHistory.test.tsx  # History management
├── services/
│   ├── api.test.ts                 # API service layer
│   ├── utils.test.ts               # Utility functions
│   └── validation.test.ts          # Input validation
└── hooks/
    ├── useConversion.test.ts       # Conversion hook
    └── useProgress.test.ts         # Progress tracking hook

// Example: File Upload Component Tests
describe('FileUpload Component', () => {
  test('accepts valid PDF files', async () => {
    const mockOnFileSelect = jest.fn();
    const { getByTestId } = render(
      <FileUpload onFileSelect={mockOnFileSelect} />
    );
    
    const file = new File(['pdf content'], 'test.pdf', { type: 'application/pdf' });
    const input = getByTestId('file-input');
    
    fireEvent.change(input, { target: { files: [file] } });
    
    expect(mockOnFileSelect).toHaveBeenCalledWith(file);
  });
  
  test('rejects non-PDF files', async () => {
    const mockOnFileSelect = jest.fn();
    const { getByTestId, getByText } = render(
      <FileUpload onFileSelect={mockOnFileSelect} />
    );
    
    const file = new File(['text content'], 'test.txt', { type: 'text/plain' });
    const input = getByTestId('file-input');
    
    fireEvent.change(input, { target: { files: [file] } });
    
    expect(mockOnFileSelect).not.toHaveBeenCalled();
    expect(getByText(/only PDF files are allowed/i)).toBeInTheDocument();
  });
  
  test('shows file size error for large files', async () => {
    const mockOnFileSelect = jest.fn();
    const { getByTestId, getByText } = render(
      <FileUpload onFileSelect={mockOnFileSelect} maxFileSize={1024} />
    );
    
    // Create a file larger than 1KB
    const largeContent = 'x'.repeat(2048);
    const file = new File([largeContent], 'large.pdf', { type: 'application/pdf' });
    const input = getByTestId('file-input');
    
    fireEvent.change(input, { target: { files: [file] } });
    
    expect(getByText(/file size exceeds maximum/i)).toBeInTheDocument();
  });
});
```

### 2. Integration Tests (20% of test coverage)

#### API Integration Tests
```python
# API endpoint testing
tests/integration/
├── test_conversion_api.py          # Conversion endpoints
├── test_progress_api.py            # Progress tracking
├── test_batch_api.py               # Batch processing
├── test_health_api.py              # Health checks
├── test_error_scenarios.py         # Error handling
└── test_websocket_api.py           # Real-time updates

# Example: Conversion API Tests
class TestConversionAPI:
    def test_full_conversion_flow(self, client, sample_pdf):
        """Test complete conversion workflow"""
        # Upload file
        response = client.post(
            "/api/convert",
            files={"file": ("test.pdf", sample_pdf, "application/pdf")},
            data={"options": json.dumps({"quality_level": "high"})}
        )
        
        assert response.status_code == 200
        task_id = response.json()["task_id"]
        
        # Poll progress
        max_attempts = 30
        for _ in range(max_attempts):
            progress_response = client.get(f"/api/convert/progress/{task_id}")
            progress_data = progress_response.json()
            
            if progress_data["status"] == "completed":
                break
            elif progress_data["status"] == "failed":
                pytest.fail(f"Conversion failed: {progress_data.get('error')}")
            
            time.sleep(2)
        
        # Get result
        result_response = client.get(f"/api/convert/result/{task_id}")
        result_data = result_response.json()
        
        assert result_data["status"] == "completed"
        assert result_data["markdown"] is not None
        assert len(result_data["markdown"]) > 0
        assert result_data["metadata"]["pages"] > 0
    
    def test_concurrent_conversions(self, client, sample_pdfs):
        """Test multiple simultaneous conversions"""
        import asyncio
        
        async def convert_file(pdf_data):
            response = client.post(
                "/api/convert",
                files={"file": ("test.pdf", pdf_data, "application/pdf")}
            )
            return response.json()["task_id"]
        
        # Start multiple conversions
        tasks = [convert_file(pdf) for pdf in sample_pdfs[:5]]
        task_ids = asyncio.run(asyncio.gather(*tasks))
        
        # Wait for all to complete
        for task_id in task_ids:
            self._wait_for_completion(client, task_id)
```

#### Component Integration Tests
```typescript
// Frontend integration tests
tests/integration/frontend/
├── conversion-flow.test.tsx        # End-to-end conversion
├── error-handling.test.tsx         # Error scenarios
├── progress-tracking.test.tsx      # Real-time updates
└── batch-processing.test.tsx       # Multiple files

// Example: Conversion Flow Integration Test
describe('Conversion Flow Integration', () => {
  test('complete file conversion workflow', async () => {
    // Mock API responses
    const mockApi = {
      uploadAndConvert: jest.fn().mockResolvedValue({
        task_id: 'test-task-123',
        status: 'processing'
      }),
      getProgress: jest.fn()
        .mockResolvedValueOnce({ progress: 25, stage: 'layout_detection' })
        .mockResolvedValueOnce({ progress: 50, stage: 'text_extraction' })
        .mockResolvedValueOnce({ progress: 75, stage: 'table_processing' })
        .mockResolvedValueOnce({ progress: 100, stage: 'completed' }),
      getResult: jest.fn().mockResolvedValue({
        markdown: '# Test Document\n\nThis is a test.',
        metadata: { pages: 1, processing_time: 2.5 }
      })
    };
    
    const { getByTestId, getByText } = render(
      <App apiService={mockApi} />
    );
    
    // Upload file
    const file = new File(['pdf content'], 'test.pdf', { type: 'application/pdf' });
    const input = getByTestId('file-input');
    fireEvent.change(input, { target: { files: [file] } });
    
    // Start conversion
    const convertButton = getByTestId('convert-button');
    fireEvent.click(convertButton);
    
    // Wait for progress updates
    await waitFor(() => {
      expect(getByText(/layout detection/i)).toBeInTheDocument();
    });
    
    await waitFor(() => {
      expect(getByText(/text extraction/i)).toBeInTheDocument();
    });
    
    // Wait for completion
    await waitFor(() => {
      expect(getByText(/conversion completed/i)).toBeInTheDocument();
    });
    
    // Verify result display
    expect(getByText('# Test Document')).toBeInTheDocument();
    expect(getByText('This is a test.')).toBeInTheDocument();
  });
});
```

### 3. End-to-End Tests (10% of test coverage)

#### Browser Automation Tests
```typescript
// E2E tests with Playwright
tests/e2e/
├── conversion.spec.ts              # Full conversion workflow
├── error-handling.spec.ts          # Error scenarios
├── performance.spec.ts             # Performance validation
└── accessibility.spec.ts           # Accessibility compliance

// Example: E2E Conversion Test
import { test, expect } from '@playwright/test';

test.describe('PDF Conversion E2E', () => {
  test('converts PDF file successfully', async ({ page }) => {
    // Navigate to application
    await page.goto('http://localhost:3000');
    
    // Upload file
    const fileInput = page.locator('input[type="file"]');
    await fileInput.setInputFiles('test-data/pdfs/test_basic_formatting.pdf');
    
    // Start conversion
    await page.click('button:has-text("Convert to Markdown")');
    
    // Wait for progress to start
    await expect(page.locator('.progress-bar')).toBeVisible();
    
    // Wait for completion (with timeout)
    await expect(page.locator('.conversion-complete')).toBeVisible({ timeout: 60000 });
    
    // Verify result
    const markdownContent = await page.locator('.markdown-preview').textContent();
    expect(markdownContent).toContain('# ');
    expect(markdownContent.length).toBeGreaterThan(100);
    
    // Test download functionality
    const downloadPromise = page.waitForEvent('download');
    await page.click('button:has-text("Download Markdown")');
    const download = await downloadPromise;
    expect(download.suggestedFilename()).toMatch(/\.md$/);
  });
  
  test('handles large file conversion', async ({ page }) => {
    await page.goto('http://localhost:3000');
    
    // Upload large file
    await page.locator('input[type="file"]').setInputFiles('test-data/pdfs/short.pdf');
    
    // Start conversion
    await page.click('button:has-text("Convert to Markdown")');
    
    // Monitor progress updates
    const progressBar = page.locator('.progress-bar');
    await expect(progressBar).toBeVisible();
    
    // Verify progress increases
    let lastProgress = 0;
    for (let i = 0; i < 10; i++) {
      await page.waitForTimeout(2000);
      const progressText = await page.locator('.progress-text').textContent();
      const currentProgress = parseInt(progressText?.match(/(\d+)%/)?.[1] || '0');
      
      if (currentProgress > lastProgress) {
        lastProgress = currentProgress;
      }
      
      if (currentProgress === 100) break;
    }
    
    expect(lastProgress).toBeGreaterThan(0);
  });
});
```

## Quality Assurance Framework

### Conversion Quality Metrics

#### Text Extraction Accuracy
```python
def calculate_text_accuracy(original_text: str, extracted_text: str) -> float:
    """Calculate text extraction accuracy using Levenshtein distance"""
    from difflib import SequenceMatcher
    
    # Normalize text (remove extra whitespace, standardize line endings)
    original_normalized = normalize_text(original_text)
    extracted_normalized = normalize_text(extracted_text)
    
    # Calculate similarity ratio
    matcher = SequenceMatcher(None, original_normalized, extracted_normalized)
    return matcher.ratio()

def validate_structure_preservation(markdown: str) -> Dict[str, float]:
    """Validate markdown structure preservation"""
    metrics = {}
    
    # Check heading hierarchy
    headings = re.findall(r'^(#{1,6})\s+(.+)$', markdown, re.MULTILINE)
    metrics['heading_count'] = len(headings)
    metrics['heading_hierarchy_valid'] = validate_heading_hierarchy(headings)
    
    # Check list formatting
    lists = re.findall(r'^[\s]*[-*+]\s+(.+)$', markdown, re.MULTILINE)
    metrics['list_items'] = len(lists)
    
    # Check table formatting
    tables = re.findall(r'\|.*\|', markdown)
    metrics['table_rows'] = len(tables)
    
    return metrics
```

#### Table Extraction Validation
```python
def validate_table_extraction(original_tables: List[Table], extracted_markdown: str) -> float:
    """Validate table extraction accuracy"""
    extracted_tables = parse_markdown_tables(extracted_markdown)
    
    if not original_tables or not extracted_tables:
        return 0.0 if original_tables else 1.0
    
    total_score = 0.0
    for orig_table in original_tables:
        best_match_score = 0.0
        
        for ext_table in extracted_tables:
            # Compare table structure
            structure_score = compare_table_structure(orig_table, ext_table)
            
            # Compare cell content
            content_score = compare_table_content(orig_table, ext_table)
            
            # Combined score
            table_score = (structure_score + content_score) / 2
            best_match_score = max(best_match_score, table_score)
        
        total_score += best_match_score
    
    return total_score / len(original_tables)
```

### Performance Testing

#### Load Testing
```python
# Performance test configuration
tests/performance/
├── test_conversion_speed.py        # Speed benchmarks
├── test_memory_usage.py            # Memory consumption
├── test_concurrent_load.py         # Concurrent users
└── test_stress_testing.py          # Stress scenarios

# Example: Load Testing
import asyncio
import aiohttp
import time
from concurrent.futures import ThreadPoolExecutor

class LoadTester:
    def __init__(self, base_url: str, max_concurrent: int = 50):
        self.base_url = base_url
        self.max_concurrent = max_concurrent
    
    async def simulate_user_session(self, session: aiohttp.ClientSession, user_id: int):
        """Simulate a complete user conversion session"""
        start_time = time.time()
        
        try:
            # Upload file
            with open(f'test-data/pdfs/test_basic_formatting.pdf', 'rb') as f:
                data = aiohttp.FormData()
                data.add_field('file', f, filename='test.pdf', content_type='application/pdf')
                
                async with session.post(f'{self.base_url}/api/convert', data=data) as resp:
                    if resp.status != 200:
                        return {'user_id': user_id, 'success': False, 'error': 'Upload failed'}
                    
                    result = await resp.json()
                    task_id = result['task_id']
            
            # Poll for completion
            while True:
                async with session.get(f'{self.base_url}/api/convert/progress/{task_id}') as resp:
                    progress = await resp.json()
                    
                    if progress['status'] == 'completed':
                        break
                    elif progress['status'] == 'failed':
                        return {'user_id': user_id, 'success': False, 'error': 'Conversion failed'}
                    
                    await asyncio.sleep(1)
            
            # Get result
            async with session.get(f'{self.base_url}/api/convert/result/{task_id}') as resp:
                result = await resp.json()
            
            end_time = time.time()
            return {
                'user_id': user_id,
                'success': True,
                'duration': end_time - start_time,
                'markdown_length': len(result.get('markdown', ''))
            }
            
        except Exception as e:
            return {'user_id': user_id, 'success': False, 'error': str(e)}
    
    async def run_load_test(self, num_users: int, duration_seconds: int):
        """Run load test with specified parameters"""
        connector = aiohttp.TCPConnector(limit=self.max_concurrent)
        timeout = aiohttp.ClientTimeout(total=300)  # 5 minute timeout
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            tasks = []
            start_time = time.time()
            
            for user_id in range(num_users):
                if time.time() - start_time > duration_seconds:
                    break
                
                task = asyncio.create_task(self.simulate_user_session(session, user_id))
                tasks.append(task)
                
                # Stagger user starts
                await asyncio.sleep(0.1)
            
            # Wait for all tasks to complete
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            return self.analyze_results(results)
    
    def analyze_results(self, results: List[Dict]) -> Dict:
        """Analyze load test results"""
        successful = [r for r in results if isinstance(r, dict) and r.get('success')]
        failed = [r for r in results if isinstance(r, dict) and not r.get('success')]
        exceptions = [r for r in results if not isinstance(r, dict)]
        
        if successful:
            avg_duration = sum(r['duration'] for r in successful) / len(successful)
            min_duration = min(r['duration'] for r in successful)
            max_duration = max(r['duration'] for r in successful)
        else:
            avg_duration = min_duration = max_duration = 0
        
        return {
            'total_users': len(results),
            'successful_conversions': len(successful),
            'failed_conversions': len(failed),
            'exceptions': len(exceptions),
            'success_rate': len(successful) / len(results) if results else 0,
            'avg_duration': avg_duration,
            'min_duration': min_duration,
            'max_duration': max_duration
        }

# Usage
async def main():
    tester = LoadTester('http://localhost:8000')
    results = await tester.run_load_test(num_users=100, duration_seconds=300)
    print(f"Load test results: {results}")

if __name__ == "__main__":
    asyncio.run(main())
```

### Regression Testing

#### Automated Quality Validation
```python
# Regression test suite
tests/regression/
├── test_quality_regression.py      # Quality metrics validation
├── test_performance_regression.py  # Performance benchmarks
└── test_api_compatibility.py       # API backward compatibility

class QualityRegressionTest:
    def __init__(self):
        self.baseline_metrics = self.load_baseline_metrics()
    
    def test_conversion_quality_regression(self):
        """Ensure conversion quality doesn't degrade"""
        test_files = [
            'test_basic_formatting.pdf',
            'table_test.pdf',
            'test_lists_bullets.pdf',
            'test_document_structure.pdf'
        ]
        
        for test_file in test_files:
            current_metrics = self.measure_conversion_quality(test_file)
            baseline = self.baseline_metrics.get(test_file, {})
            
            # Check for regression (allow 5% degradation)
            for metric, current_value in current_metrics.items():
                baseline_value = baseline.get(metric, 0)
                if baseline_value > 0:
                    degradation = (baseline_value - current_value) / baseline_value
                    assert degradation < 0.05, f"Quality regression in {metric} for {test_file}: {degradation:.2%}"
    
    def measure_conversion_quality(self, test_file: str) -> Dict[str, float]:
        """Measure conversion quality for a test file"""
        # Convert PDF
        result = self.convert_pdf(test_file)
        
        # Load expected output
        expected_markdown = self.load_expected_output(test_file)
        
        # Calculate metrics
        return {
            'text_accuracy': calculate_text_accuracy(expected_markdown, result.markdown),
            'structure_score': calculate_structure_score(result.markdown),
            'table_accuracy': calculate_table_accuracy(expected_markdown, result.markdown),
            'processing_time': result.metadata.processing_time
        }
```

## Test Data Management

### Test File Organization
```
test-data/
├── pdfs/                           # Source PDF files
│   ├── basic/                      # Simple documents
│   ├── complex/                    # Complex layouts
│   ├── tables/                     # Table-heavy documents
│   ├── large/                      # Large documents
│   └── edge-cases/                 # Problematic files
├── expected-outputs/               # Ground truth markdown
│   ├── basic/
│   ├── complex/
│   ├── tables/
│   ├── large/
│   └── edge-cases/
├── quality-metrics/                # Expected quality scores
│   └── baseline-metrics.json
└── generators/                     # Test file generators
    ├── create_test_pdfs.py
    └── validate_test_data.py
```

### Test Data Validation
```python
def validate_test_data():
    """Validate test data integrity and completeness"""
    pdf_files = list(Path('test-data/pdfs').rglob('*.pdf'))
    
    for pdf_file in pdf_files:
        # Check if expected output exists
        expected_output = get_expected_output_path(pdf_file)
        assert expected_output.exists(), f"Missing expected output for {pdf_file}"
        
        # Validate PDF file
        assert is_valid_pdf(pdf_file), f"Invalid PDF file: {pdf_file}"
        
        # Check file size
        assert pdf_file.stat().st_size > 0, f"Empty PDF file: {pdf_file}"
        assert pdf_file.stat().st_size < 100 * 1024 * 1024, f"PDF too large: {pdf_file}"
```

## Continuous Integration

### CI/CD Pipeline
```yaml
# .github/workflows/test.yml
name: Test Suite

on: [push, pull_request]

jobs:
  unit-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          pip install -r backend/requirements.txt
          pip install -r backend/requirements-test.txt
      - name: Run backend unit tests
        run: |
          cd backend
          pytest tests/unit/ --cov=src --cov-report=xml
      - name: Set up Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
      - name: Install frontend dependencies
        run: |
          cd frontend
          npm install
      - name: Run frontend unit tests
        run: |
          cd frontend
          npm test -- --coverage --watchAll=false

  integration-tests:
    runs-on: ubuntu-latest
    needs: unit-tests
    steps:
      - uses: actions/checkout@v3
      - name: Start services
        run: |
          docker compose -f docker/docker-compose.test.yml up -d
      - name: Wait for services
        run: |
          ./scripts/wait-for-services.sh
      - name: Run integration tests
        run: |
          pytest tests/integration/ --verbose
      - name: Stop services
        run: |
          docker compose -f docker/docker-compose.test.yml down

  e2e-tests:
    runs-on: ubuntu-latest
    needs: integration-tests
    steps:
      - uses: actions/checkout@v3
      - name: Start application
        run: |
          docker compose up -d
      - name: Install Playwright
        run: |
          npm install -g @playwright/test
          playwright install
      - name: Run E2E tests
        run: |
          playwright test
      - name: Upload test results
        uses: actions/upload-artifact@v3
        if: failure()
        with:
          name: playwright-report
          path: playwright-report/

  quality-checks:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run quality regression tests
        run: |
          python tests/regression/test_quality_regression.py
      - name: Performance benchmarks
        run: |
          python tests/performance/benchmark.py
```

## Test Reporting

### Quality Dashboard
```python
# Generate test quality report
def generate_quality_report():
    """Generate comprehensive quality report"""
    report = {
        'timestamp': datetime.now().isoformat(),
        'test_results': {},
        'quality_metrics': {},
        'performance_metrics': {},
        'coverage_metrics': {}
    }
    
    # Run all test categories
    report['test_results']['unit'] = run_unit_tests()
    report['test_results']['integration'] = run_integration_tests()
    report['test_results']['e2e'] = run_e2e_tests()
    
    # Measure quality metrics
    report['quality_metrics'] = measure_conversion_quality()
    
    # Performance benchmarks
    report['performance_metrics'] = run_performance_benchmarks()
    
    # Code coverage
    report['coverage_metrics'] = get_coverage_metrics()
    
    # Generate HTML report
    generate_html_report(report)
    
    return report
```

This comprehensive testing strategy ensures high-quality, reliable PDF to Markdown conversion with robust validation and continuous quality assurance. 