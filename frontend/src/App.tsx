import { useState, useEffect } from 'react';
import { FileText, AlertCircle, RefreshCw } from 'lucide-react';
import FileUpload from './components/FileUpload';
import ConversionProgress from './components/ConversionProgress';
import MarkdownViewer from './components/MarkdownViewer';
import ApiService from './services/api';
import { ConversionResponse, ConversionStatus, ConversionProgress as ProgressType, UploadProgress } from './types/api';

function App() {
  const [currentJob, setCurrentJob] = useState<ConversionResponse | null>(null);
  const [progress, setProgress] = useState<ProgressType | null>(null);
  const [uploadProgress, setUploadProgress] = useState<UploadProgress | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isUploading, setIsUploading] = useState(false);

  // Poll for progress updates
  useEffect(() => {
    if (!currentJob || currentJob.status === ConversionStatus.COMPLETED || currentJob.status === ConversionStatus.FAILED) {
      return;
    }

    const pollInterval = setInterval(async () => {
      try {
        const [jobStatus, jobProgress] = await Promise.all([
          ApiService.getConversionStatus(currentJob.job_id),
          ApiService.getConversionProgress(currentJob.job_id)
        ]);
        
        setCurrentJob(jobStatus);
        setProgress(jobProgress);

        if (jobStatus.status === ConversionStatus.COMPLETED || jobStatus.status === ConversionStatus.FAILED) {
          clearInterval(pollInterval);
        }
      } catch (err) {
        console.error('Failed to poll job status:', err);
        setError('Failed to get conversion status');
        clearInterval(pollInterval);
      }
    }, 2000);

    return () => clearInterval(pollInterval);
  }, [currentJob]);

  const handleFileSelect = async (file: File) => {
    setError(null);
    setIsUploading(true);
    setUploadProgress(null);
    setCurrentJob(null);
    setProgress(null);

    try {
      const response = await ApiService.uploadAndConvert(file, (progress) => {
        setUploadProgress(progress);
      });

      setCurrentJob(response);
      setUploadProgress(null);
      
      // Start polling for progress
      const initialProgress: ProgressType = {
        job_id: response.job_id,
        status: response.status,
        progress_percentage: 0,
        current_step: 'Queued for processing'
      };
      setProgress(initialProgress);

    } catch (err: any) {
      console.error('Upload failed:', err);
      setError(err.response?.data?.detail || 'Failed to upload file');
    } finally {
      setIsUploading(false);
    }
  };

  const handleReset = () => {
    setCurrentJob(null);
    setProgress(null);
    setError(null);
    setUploadProgress(null);
    setIsUploading(false);
  };

  const showResults = currentJob?.status === ConversionStatus.COMPLETED && currentJob.markdown_content;

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-4xl mx-auto py-8 px-4">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center mb-4">
            <FileText className="h-12 w-12 text-primary-600 mr-3" />
            <h1 className="text-3xl font-bold text-gray-900">PDF to Markdown Converter</h1>
          </div>
          <p className="text-lg text-gray-600">
            Convert your PDF documents to Markdown format using AI-powered marker technology
          </p>
        </div>

        {/* Main Content */}
        <div className="space-y-6">
          {/* File Upload */}
          {!currentJob && (
            <FileUpload
              onFileSelect={handleFileSelect}
              isUploading={isUploading}
              error={error ?? undefined}
            />
          )}

          {/* Upload Progress */}
          {uploadProgress && (
            <div className="card">
              <div className="flex items-center space-x-3">
                <RefreshCw className="h-5 w-5 text-blue-500 animate-spin" />
                <div className="flex-1">
                  <div className="flex items-center justify-between text-sm text-gray-600 mb-1">
                    <span>Uploading file...</span>
                    <span>{uploadProgress.percentage}%</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div
                      className="h-2 bg-blue-500 rounded-full transition-all duration-300"
                      style={{ width: `${uploadProgress.percentage}%` }}
                    />
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Conversion Progress */}
          {progress && currentJob && (
            <ConversionProgress
              progress={progress}
              filename={currentJob.filename}
              processingTime={currentJob.processing_time}
            />
          )}

          {/* Error Display */}
          {currentJob?.status === ConversionStatus.FAILED && (
            <div className="card border-red-200 bg-red-50">
              <div className="flex items-start space-x-3">
                <AlertCircle className="h-6 w-6 text-red-500 flex-shrink-0 mt-0.5" />
                <div>
                  <h3 className="text-lg font-medium text-red-800 mb-1">Conversion Failed</h3>
                  <p className="text-red-700">{currentJob.error_message}</p>
                </div>
              </div>
            </div>
          )}

          {/* Results */}
          {showResults && (
            <MarkdownViewer
              content={currentJob.markdown_content!}
              filename={currentJob.filename}
            />
          )}

          {/* Reset Button */}
          {currentJob && (
            <div className="text-center">
              <button
                onClick={handleReset}
                className="btn-secondary"
              >
                Convert Another File
              </button>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="mt-12 text-center text-sm text-gray-500">
          <p>Powered by marker-pdf • Built with React and FastAPI</p>
        </div>
      </div>
    </div>
  );
}

export default App; 