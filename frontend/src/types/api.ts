export enum ConversionStatus {
  PENDING = "pending",
  PROCESSING = "processing",
  COMPLETED = "completed",
  FAILED = "failed"
}

export interface ConversionResponse {
  job_id: string;
  status: ConversionStatus;
  filename: string;
  created_at: string;
  completed_at?: string;
  markdown_content?: string;
  error_message?: string;
  processing_time?: number;
}

export interface ConversionProgress {
  job_id: string;
  status: ConversionStatus;
  progress_percentage: number;
  current_step: string;
  estimated_time_remaining?: number;
}

export interface ErrorResponse {
  error: string;
  message: string;
  details?: Record<string, any>;
}

export interface UploadProgress {
  loaded: number;
  total: number;
  percentage: number;
} 