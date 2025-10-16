import { createSlice, PayloadAction } from '@reduxjs/toolkit';

interface UIState {
  sidebarOpen: boolean;
  currentView: 'grid' | 'list';
  theme: 'light' | 'dark';
  loading: {
    [key: string]: boolean;
  };
  notifications: Array<{
    id: string;
    type: 'success' | 'error' | 'warning' | 'info';
    message: string;
    duration?: number;
  }>;
  dialogs: {
    fileUpload: boolean;
    filePreview: boolean;
    searchSettings: boolean;
  };
}

const initialState: UIState = {
  sidebarOpen: true,
  currentView: 'grid',
  theme: 'light',
  loading: {},
  notifications: [],
  dialogs: {
    fileUpload: false,
    filePreview: false,
    searchSettings: false,
  },
};

const uiSlice = createSlice({
  name: 'ui',
  initialState,
  reducers: {
    toggleSidebar: (state) => {
      state.sidebarOpen = !state.sidebarOpen;
    },
    setSidebarOpen: (state, action: PayloadAction<boolean>) => {
      state.sidebarOpen = action.payload;
    },
    setCurrentView: (state, action: PayloadAction<'grid' | 'list'>) => {
      state.currentView = action.payload;
    },
    setTheme: (state, action: PayloadAction<'light' | 'dark'>) => {
      state.theme = action.payload;
    },
    setLoading: (state, action: PayloadAction<{ key: string; loading: boolean }>) => {
      state.loading[action.payload.key] = action.payload.loading;
    },
    addNotification: (state, action: PayloadAction<UIState['notifications'][0]>) => {
      state.notifications.push(action.payload);
    },
    removeNotification: (state, action: PayloadAction<string>) => {
      state.notifications = state.notifications.filter(
        notification => notification.id !== action.payload
      );
    },
    clearNotifications: (state) => {
      state.notifications = [];
    },
    openDialog: (state, action: PayloadAction<keyof UIState['dialogs']>) => {
      state.dialogs[action.payload] = true;
    },
    closeDialog: (state, action: PayloadAction<keyof UIState['dialogs']>) => {
      state.dialogs[action.payload] = false;
    },
    closeAllDialogs: (state) => {
      Object.keys(state.dialogs).forEach(key => {
        state.dialogs[key as keyof UIState['dialogs']] = false;
      });
    },
  },
});

export const {
  toggleSidebar,
  setSidebarOpen,
  setCurrentView,
  setTheme,
  setLoading,
  addNotification,
  removeNotification,
  clearNotifications,
  openDialog,
  closeDialog,
  closeAllDialogs,
} = uiSlice.actions;

export default uiSlice.reducer;