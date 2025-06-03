import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import FileUpload from '../FileUpload'

// Mock react-dropzone
vi.mock('react-dropzone', () => ({
  useDropzone: vi.fn()
}))

const mockUseDropzone = vi.mocked(await import('react-dropzone')).useDropzone

describe('FileUpload', () => {
  const mockOnFileSelect = vi.fn()
  
  beforeEach(() => {
    vi.clearAllMocks()
    
    // Default mock implementation
    mockUseDropzone.mockReturnValue({
      getRootProps: () => ({
        'data-testid': 'dropzone'
      }),
      getInputProps: () => ({
        'data-testid': 'file-input'
      }),
      isDragActive: false,
      isDragReject: false
    })
  })

  it('renders default state correctly', () => {
    render(<FileUpload onFileSelect={mockOnFileSelect} />)
    
    expect(screen.getByText('Drop your PDF file here, or click to browse')).toBeInTheDocument()
    expect(screen.getByText('Maximum file size: 50MB')).toBeInTheDocument()
    expect(screen.getByTestId('dropzone')).toBeInTheDocument()
    expect(screen.getByTestId('file-input')).toBeInTheDocument()
  })

  it('shows uploading state when isUploading is true', () => {
    render(<FileUpload onFileSelect={mockOnFileSelect} isUploading={true} />)
    
    expect(screen.getByText('Uploading...')).toBeInTheDocument()
    expect(screen.queryByText('Drop your PDF file here, or click to browse')).not.toBeInTheDocument()
  })

  it('shows error state when error is provided', () => {
    const errorMessage = 'File upload failed'
    render(<FileUpload onFileSelect={mockOnFileSelect} error={errorMessage} />)
    
    expect(screen.getByText(errorMessage)).toBeInTheDocument()
  })

  it('shows drag active state', () => {
    mockUseDropzone.mockReturnValue({
      getRootProps: () => ({
        'data-testid': 'dropzone'
      }),
      getInputProps: () => ({
        'data-testid': 'file-input'
      }),
      isDragActive: true,
      isDragReject: false
    })

    render(<FileUpload onFileSelect={mockOnFileSelect} />)
    
    expect(screen.getByText('Drop your PDF file here')).toBeInTheDocument()
  })

  it('shows drag reject state', () => {
    mockUseDropzone.mockReturnValue({
      getRootProps: () => ({
        'data-testid': 'dropzone'
      }),
      getInputProps: () => ({
        'data-testid': 'file-input'
      }),
      isDragActive: false,
      isDragReject: true
    })

    render(<FileUpload onFileSelect={mockOnFileSelect} />)
    
    expect(screen.getByText('Only PDF files are accepted')).toBeInTheDocument()
  })

  it('calls onFileSelect when file is dropped', () => {
    const mockFile = new File(['test'], 'test.pdf', { type: 'application/pdf' })
    let onDropCallback: (files: File[]) => void

    mockUseDropzone.mockImplementation((options) => {
      onDropCallback = options.onDrop!
      return {
        getRootProps: () => ({
          'data-testid': 'dropzone'
        }),
        getInputProps: () => ({
          'data-testid': 'file-input'
        }),
        isDragActive: false,
        isDragReject: false
      }
    })

    render(<FileUpload onFileSelect={mockOnFileSelect} />)
    
    // Simulate file drop
    onDropCallback!([mockFile])
    
    expect(mockOnFileSelect).toHaveBeenCalledWith(mockFile)
  })

  it('does not call onFileSelect when no files are dropped', () => {
    let onDropCallback: (files: File[]) => void

    mockUseDropzone.mockImplementation((options) => {
      onDropCallback = options.onDrop!
      return {
        getRootProps: () => ({
          'data-testid': 'dropzone'
        }),
        getInputProps: () => ({
          'data-testid': 'file-input'
        }),
        isDragActive: false,
        isDragReject: false
      }
    })

    render(<FileUpload onFileSelect={mockOnFileSelect} />)
    
    // Simulate empty file drop
    onDropCallback!([])
    
    expect(mockOnFileSelect).not.toHaveBeenCalled()
  })

  it('configures dropzone with correct options', () => {
    render(<FileUpload onFileSelect={mockOnFileSelect} />)
    
    expect(mockUseDropzone).toHaveBeenCalledWith({
      onDrop: expect.any(Function),
      accept: {
        'application/pdf': ['.pdf']
      },
      maxFiles: 1,
      maxSize: 50 * 1024 * 1024,
      disabled: undefined
    })
  })

  it('disables dropzone when uploading', () => {
    render(<FileUpload onFileSelect={mockOnFileSelect} isUploading={true} />)
    
    expect(mockUseDropzone).toHaveBeenCalledWith({
      onDrop: expect.any(Function),
      accept: {
        'application/pdf': ['.pdf']
      },
      maxFiles: 1,
      maxSize: 50 * 1024 * 1024,
      disabled: true
    })
  })

  it('applies correct CSS classes for different states', () => {
    const { rerender } = render(<FileUpload onFileSelect={mockOnFileSelect} />)
    
    let dropzone = screen.getByTestId('dropzone')
    expect(dropzone).toHaveClass('border-gray-300', 'bg-gray-50')

    // Test uploading state
    rerender(<FileUpload onFileSelect={mockOnFileSelect} isUploading={true} />)
    dropzone = screen.getByTestId('dropzone')
    expect(dropzone).toHaveClass('border-gray-200', 'bg-gray-100', 'cursor-not-allowed')

    // Test error state
    rerender(<FileUpload onFileSelect={mockOnFileSelect} error="Test error" />)
    dropzone = screen.getByTestId('dropzone')
    expect(dropzone).toHaveClass('border-red-300', 'bg-red-50')
  })
}) 