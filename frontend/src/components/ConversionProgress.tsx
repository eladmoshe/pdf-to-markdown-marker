import React from 'react';
import { CheckCircle, XCircle, Loader2, Clock } from 'lucide-react';
import { ConversionStatus, ConversionProgress as ProgressType } from '../types/api';
import { clsx } from 'clsx';

interface ConversionProgressProps {
  progress: ProgressType;
  filename: string;
  processingTime?: number;
}

const ConversionProgress: React.FC<ConversionProgressProps> = ({ 
  progress, 
  filename, 
  processingTime 
}) => {
  const getStatusIcon = () => {
    switch (progress.status) {
      case ConversionStatus.COMPLETED:
        return <CheckCircle className="h-6 w-6 text-green-500" />;
      case ConversionStatus.FAILED:
        return <XCircle className="h-6 w-6 text-red-500" />;
      case ConversionStatus.PROCESSING:
        return <Loader2 className="h-6 w-6 text-blue-500 animate-spin" />;
      default:
        return <Clock className="h-6 w-6 text-gray-400" />;
    }
  };

  const getStatusColor = () => {
    switch (progress.status) {
      case ConversionStatus.COMPLETED:
        return 'text-green-700';
      case ConversionStatus.FAILED:
        return 'text-red-700';
      case ConversionStatus.PROCESSING:
        return 'text-blue-700';
      default:
        return 'text-gray-700';
    }
  };

  const getProgressBarColor = () => {
    switch (progress.status) {
      case ConversionStatus.COMPLETED:
        return 'bg-green-500';
      case ConversionStatus.FAILED:
        return 'bg-red-500';
      case ConversionStatus.PROCESSING:
        return 'bg-blue-500';
      default:
        return 'bg-gray-400';
    }
  };

  return (
    <div className="card">
      <div className="flex items-start space-x-4">
        <div className="flex-shrink-0">
          {getStatusIcon()}
        </div>
        
        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-lg font-medium text-gray-900 truncate">
              {filename}
            </h3>
            <span className={clsx('text-sm font-medium', getStatusColor())}>
              {progress.status.charAt(0).toUpperCase() + progress.status.slice(1)}
            </span>
          </div>
          
          <div className="mb-3">
            <div className="flex items-center justify-between text-sm text-gray-600 mb-1">
              <span>{progress.current_step}</span>
              <span>{progress.progress_percentage}%</span>
            </div>
            
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className={clsx(
                  'h-2 rounded-full transition-all duration-300',
                  getProgressBarColor()
                )}
                style={{ width: `${progress.progress_percentage}%` }}
              />
            </div>
          </div>
          
          <div className="flex items-center justify-between text-sm text-gray-500">
            <span>Job ID: {progress.job_id}</span>
            {processingTime && (
              <span>Processing time: {processingTime.toFixed(2)}s</span>
            )}
            {progress.estimated_time_remaining && (
              <span>ETA: {progress.estimated_time_remaining}s</span>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ConversionProgress; 