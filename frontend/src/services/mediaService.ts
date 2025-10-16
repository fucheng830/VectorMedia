import api from './api';
import { MediaFile } from '../store/slices/mediaSlice';

export interface UploadResponse {
  file: MediaFile;
  message: string;
}

export interface MediaListResponse {
  files: MediaFile[];
  total: number;
  page: number;
  limit: number;
  hasMore: boolean;
}

export interface MediaListParams {
  skip?: number;
  limit?: number;
  fileType?: 'image' | 'video';
  folderId?: number;
  searchQuery?: string;
}

class MediaService {
  async uploadFile(
    file: File,
    folderId?: number,
    onProgress?: (progress: number) => void
  ): Promise<UploadResponse> {
    const formData = new FormData();
    formData.append('file', file);
    if (folderId) {
      formData.append('folder_id', folderId.toString());
    }

    const response = await api.post('/api/v1/media/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        if (onProgress && progressEvent.total) {
          const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          onProgress(progress);
        }
      },
    });

    return response.data;
  }

  async getMediaFiles(params: MediaListParams = {}): Promise<MediaListResponse> {
    const response = await api.get('/api/v1/media/', { params });
    return response.data;
  }

  async getMediaFile(id: number): Promise<MediaFile> {
    const response = await api.get(`/api/v1/media/${id}`);
    return response.data;
  }

  async updateMediaFile(id: number, updates: Partial<MediaFile>): Promise<MediaFile> {
    const response = await api.put(`/api/v1/media/${id}`, updates);
    return response.data;
  }

  async deleteMediaFile(id: number): Promise<void> {
    await api.delete(`/api/v1/media/${id}`);
  }

  async downloadMediaFile(id: number): Promise<Blob> {
    const response = await api.get(`/api/v1/media/${id}/download`, {
      responseType: 'blob',
    });
    return response.data;
  }

  getThumbnailUrl(id: number): string {
    const token = localStorage.getItem('token');
    const baseURL = api.defaults.baseURL;
    return `${baseURL}/api/v1/media/${id}/thumbnail?token=${token}`;
  }

  getFileUrl(id: number): string {
    const token = localStorage.getItem('token');
    const baseURL = api.defaults.baseURL;
    return `${baseURL}/api/v1/media/${id}/download?token=${token}`;
  }

  // 批量上传文件
  async uploadMultipleFiles(
    files: File[],
    folderId?: number,
    onProgress?: (fileIndex: number, progress: number) => void
  ): Promise<UploadResponse[]> {
    const uploadPromises = files.map((file, index) =>
      this.uploadFile(file, folderId, (progress) => {
        if (onProgress) {
          onProgress(index, progress);
        }
      })
    );

    return Promise.all(uploadPromises);
  }

  // 批量删除文件
  async deleteMultipleFiles(ids: number[]): Promise<void> {
    const deletePromises = ids.map(id => this.deleteMediaFile(id));
    await Promise.all(deletePromises);
  }

  // 获取文件统计信息
  async getMediaStats(): Promise<{
    totalFiles: number;
    totalImages: number;
    totalVideos: number;
    totalSize: number;
  }> {
    const response = await api.get('/api/v1/media/stats');
    return response.data;
  }
}

export default new MediaService();