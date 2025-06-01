import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, AlertCircle } from 'lucide-react';
import { clsx } from 'clsx';

interface FileUploadProps {
  onFileSelect: (file: File) => void;
  isUploading?: boolean;
  error?: string;
}

const FileUpload: React.FC<FileUploadProps> = ({ onFileSelect, isUploading, error }) => {
  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      onFileSelect(acceptedFiles[0]);
    }
  }, [onFileSelect]);

  const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf']
    },
    maxFiles: 1,
    maxSize: 50 * 1024 * 1024, // 50MB
    disabled: isUploading
  });

  return (
    <div className="w-full">
      <div
        {...getRootProps()}
        className={clsx(
          'border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors duration-200',
          {
            'border-primary-300 bg-primary-50': isDragActive && !isDragReject,
            'border-red-300 bg-red-50': isDragReject || error,
            'border-gray-300 bg-gray-50 hover:border-primary-400 hover:bg-primary-50': 
              !isDragActive && !isDragReject && !error && !isUploading,
            'border-gray-200 bg-gray-100 cursor-not-allowed': isUploading,
          }
        )}
      >
        <input {...getInputProps()} />
        
        <div className="flex flex-col items-center space-y-4">
          {isUploading ? (
            <div className="animate-spin">
              <Upload className="h-12 w-12 text-gray-400" />
            </div>
          ) : error ? (
            <AlertCircle className="h-12 w-12 text-red-500" />
          ) : (
            <FileText className="h-12 w-12 text-gray-400" />
          )}
          
          <div className="space-y-2">
            {isUploading ? (
              <p className="text-lg font-medium text-gray-600">Uploading...</p>
            ) : isDragReject ? (
              <p className="text-lg font-medium text-red-600">
                Only PDF files are accepted
              </p>
            ) : isDragActive ? (
              <p className="text-lg font-medium text-primary-600">
                Drop your PDF file here
              </p>
            ) : (
              <>
                <p className="text-lg font-medium text-gray-700">
                  Drop your PDF file here, or click to browse
                </p>
                <p className="text-sm text-gray-500">
                  Maximum file size: 50MB
                </p>
              </>
            )}
          </div>
        </div>
      </div>
      
      {error && (
        <div className="mt-3 p-3 bg-red-50 border border-red-200 rounded-md">
          <p className="text-sm text-red-600">{error}</p>
        </div>
      )}
    </div>
  );
};

export default FileUpload; 