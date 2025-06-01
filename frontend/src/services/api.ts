import axios, { AxiosProgressEvent } from 'axios';
import { ConversionResponse, ConversionProgress, UploadProgress } from '../types/api';

const API_BASE_URL = '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 300000, // 5 minutes timeout for large files
});

export class ApiService {
  static async uploadAndConvert(
    file: File,
    onUploadProgress?: (progress: UploadProgress) => void
  ): Promise<ConversionResponse> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await api.post<ConversionResponse>('/convert', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent: AxiosProgressEvent) => {
        if (onUploadProgress && progressEvent.total) {
          const progress: UploadProgress = {
            loaded: progressEvent.loaded,
            total: progressEvent.total,
            percentage: Math.round((progressEvent.loaded * 100) / progressEvent.total),
          };
          onUploadProgress(progress);
        }
      },
    });

    return response.data;
  }

  static async getConversionStatus(jobId: string): Promise<ConversionResponse> {
    const response = await api.get<ConversionResponse>(`/convert/${jobId}`);
    return response.data;
  }

  static async getConversionProgress(jobId: string): Promise<ConversionProgress> {
    const response = await api.get<ConversionProgress>(`/convert/${jobId}/progress`);
    return response.data;
  }

  static async deleteConversionJob(jobId: string): Promise<void> {
    await api.delete(`/convert/${jobId}`);
  }

  static async healthCheck(): Promise<{ status: string; service: string }> {
    const response = await api.get('/health');
    return response.data;
  }
}

export default ApiService; 