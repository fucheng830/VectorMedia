import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface MediaFile {
  id: number;
  userId: number;
  fileName: string;
  originalName: string;
  filePath: string;
  fileType: 'image' | 'video';
  fileFormat: string;
  fileSize: number;
  width?: number;
  height?: number;
  duration?: number;
  thumbnailPath?: string;
  vectorId?: string;
  status: 'uploaded' | 'processing' | 'ready' | 'failed';
  errorMessage?: string;
  metadata?: any;
  createdAt: string;
  updatedAt: string;
}

export interface MediaFilter {
  fileType?: 'image' | 'video' | 'all';
  folderId?: number;
  searchQuery?: string;
  status?: string;
}

interface MediaState {
  files: MediaFile[];
  selectedFiles: number[];
  currentFile: MediaFile | null;
  filter: MediaFilter;
  isLoading: boolean;
  uploadProgress: { [fileId: string]: number };
  error: string | null;
  pagination: {
    page: number;
    limit: number;
    total: number;
    hasMore: boolean;
  };
}

const initialState: MediaState = {
  files: [],
  selectedFiles: [],
  currentFile: null,
  filter: {
    fileType: 'all',
  },
  isLoading: false,
  uploadProgress: {},
  error: null,
  pagination: {
    page: 0,
    limit: 20,
    total: 0,
    hasMore: true,
  },
};

const mediaSlice = createSlice({
  name: 'media',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload;
    },
    setFiles: (state, action: PayloadAction<MediaFile[]>) => {
      state.files = action.payload;
    },
    addFiles: (state, action: PayloadAction<MediaFile[]>) => {
      state.files = [...state.files, ...action.payload];
    },
    updateFile: (state, action: PayloadAction<MediaFile>) => {
      const index = state.files.findIndex(file => file.id === action.payload.id);
      if (index !== -1) {
        state.files[index] = action.payload;
      }
    },
    removeFile: (state, action: PayloadAction<number>) => {
      state.files = state.files.filter(file => file.id !== action.payload);
      state.selectedFiles = state.selectedFiles.filter(id => id !== action.payload);
    },
    setCurrentFile: (state, action: PayloadAction<MediaFile | null>) => {
      state.currentFile = action.payload;
    },
    setSelectedFiles: (state, action: PayloadAction<number[]>) => {
      state.selectedFiles = action.payload;
    },
    toggleFileSelection: (state, action: PayloadAction<number>) => {
      const fileId = action.payload;
      if (state.selectedFiles.includes(fileId)) {
        state.selectedFiles = state.selectedFiles.filter(id => id !== fileId);
      } else {
        state.selectedFiles.push(fileId);
      }
    },
    clearSelection: (state) => {
      state.selectedFiles = [];
    },
    setFilter: (state, action: PayloadAction<Partial<MediaFilter>>) => {
      state.filter = { ...state.filter, ...action.payload };
    },
    clearFilter: (state) => {
      state.filter = { fileType: 'all' };
    },
    setUploadProgress: (state, action: PayloadAction<{ fileId: string; progress: number }>) => {
      state.uploadProgress[action.payload.fileId] = action.payload.progress;
    },
    clearUploadProgress: (state, action: PayloadAction<string>) => {
      delete state.uploadProgress[action.payload];
    },
    setPagination: (state, action: PayloadAction<Partial<MediaState['pagination']>>) => {
      state.pagination = { ...state.pagination, ...action.payload };
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
});

export const {
  setLoading,
  setFiles,
  addFiles,
  updateFile,
  removeFile,
  setCurrentFile,
  setSelectedFiles,
  toggleFileSelection,
  clearSelection,
  setFilter,
  clearFilter,
  setUploadProgress,
  clearUploadProgress,
  setPagination,
  setError,
  clearError,
} = mediaSlice.actions;

export default mediaSlice.reducer;