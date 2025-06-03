import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import ConversionProgress from '../ConversionProgress'
import { ConversionStatus } from '../../types/api'

describe('ConversionProgress', () => {
  const mockProgress = {
    job_id: 'test-job-123',
    status: ConversionStatus.PROCESSING,
    progress_percentage: 50,
    current_step: 'Converting PDF to Markdown',
    estimated_time_remaining: 30
  }

  const defaultProps = {
    progress: mockProgress,
    filename: 'test-document.pdf'
  }

  it('renders basic progress information', () => {
    render(<ConversionProgress {...defaultProps} />)
    
    expect(screen.getByText('test-document.pdf')).toBeInTheDocument()
    expect(screen.getByText('Converting PDF to Markdown')).toBeInTheDocument()
    expect(screen.getByText('50%')).toBeInTheDocument()
    expect(screen.getByText('Job ID: test-job-123')).toBeInTheDocument()
  })

  it('displays processing status correctly', () => {
    render(<ConversionProgress {...defaultProps} />)
    
    expect(screen.getByText('Processing')).toBeInTheDocument()
    expect(screen.getByText('Processing')).toHaveClass('text-blue-700')
  })

  it('displays completed status correctly', () => {
    const completedProgress = {
      ...mockProgress,
      status: ConversionStatus.COMPLETED,
      progress_percentage: 100,
      current_step: 'Conversion completed'
    }

    render(
      <ConversionProgress 
        progress={completedProgress} 
        filename="test-document.pdf" 
      />
    )
    
    // Use more specific selector for the status badge
    const statusBadge = screen.getByText('Completed').closest('span')
    expect(statusBadge).toHaveClass('text-green-700')
    expect(screen.getByText('100%')).toBeInTheDocument()
  })

  it('displays failed status correctly', () => {
    const failedProgress = {
      ...mockProgress,
      status: ConversionStatus.FAILED,
      progress_percentage: 0,
      current_step: 'Conversion failed'
    }

    render(
      <ConversionProgress 
        progress={failedProgress} 
        filename="test-document.pdf" 
      />
    )
    
    // Use more specific selector for the status badge
    const statusBadge = screen.getByText('Failed').closest('span')
    expect(statusBadge).toHaveClass('text-red-700')
  })

  it('displays pending status correctly', () => {
    const pendingProgress = {
      ...mockProgress,
      status: ConversionStatus.PENDING,
      progress_percentage: 0,
      current_step: 'Queued for processing'
    }

    render(
      <ConversionProgress 
        progress={pendingProgress} 
        filename="test-document.pdf" 
      />
    )
    
    expect(screen.getByText('Pending')).toBeInTheDocument()
    expect(screen.getByText('Pending')).toHaveClass('text-gray-700')
  })

  it('shows processing time when provided', () => {
    render(
      <ConversionProgress 
        {...defaultProps} 
        processingTime={2.45} 
      />
    )
    
    expect(screen.getByText('Processing time: 2.45s')).toBeInTheDocument()
  })

  it('shows estimated time remaining when provided', () => {
    render(<ConversionProgress {...defaultProps} />)
    
    expect(screen.getByText('ETA: 30s')).toBeInTheDocument()
  })

  it('does not show processing time when not provided', () => {
    render(<ConversionProgress {...defaultProps} />)
    
    expect(screen.queryByText(/Processing time:/)).not.toBeInTheDocument()
  })

  it('does not show ETA when not provided', () => {
    const progressWithoutETA = {
      ...mockProgress,
      estimated_time_remaining: undefined
    }

    render(
      <ConversionProgress 
        progress={progressWithoutETA} 
        filename="test-document.pdf" 
      />
    )
    
    expect(screen.queryByText(/ETA:/)).not.toBeInTheDocument()
  })

  it('renders progress bar with correct width', () => {
    render(<ConversionProgress {...defaultProps} />)
    
    // Find the progress bar by its style attribute
    const progressBar = document.querySelector('[style*="width: 50%"]')
    expect(progressBar).toBeInTheDocument()
    expect(progressBar).toHaveStyle({ width: '50%' })
  })

  it('applies correct progress bar color for different statuses', () => {
    const { rerender } = render(<ConversionProgress {...defaultProps} />)
    
    // Processing - blue
    let progressBar = document.querySelector('[style*="width: 50%"]')
    expect(progressBar).toHaveClass('bg-blue-500')

    // Completed - green
    const completedProgress = {
      ...mockProgress,
      status: ConversionStatus.COMPLETED
    }
    rerender(
      <ConversionProgress 
        progress={completedProgress} 
        filename="test-document.pdf" 
      />
    )
    progressBar = document.querySelector('[style*="width: 50%"]')
    expect(progressBar).toHaveClass('bg-green-500')

    // Failed - red
    const failedProgress = {
      ...mockProgress,
      status: ConversionStatus.FAILED
    }
    rerender(
      <ConversionProgress 
        progress={failedProgress} 
        filename="test-document.pdf" 
      />
    )
    progressBar = document.querySelector('[style*="width: 50%"]')
    expect(progressBar).toHaveClass('bg-red-500')
  })

  it('truncates long filenames', () => {
    const longFilename = 'this-is-a-very-long-filename-that-should-be-truncated-in-the-ui.pdf'
    
    render(
      <ConversionProgress 
        {...defaultProps} 
        filename={longFilename} 
      />
    )
    
    const filenameElement = screen.getByText(longFilename)
    expect(filenameElement).toHaveClass('truncate')
  })

  it('capitalizes status text correctly', () => {
    render(<ConversionProgress {...defaultProps} />)
    
    // Status should be capitalized (processing -> Processing)
    expect(screen.getByText('Processing')).toBeInTheDocument()
    expect(screen.queryByText('processing')).not.toBeInTheDocument()
  })
}) 