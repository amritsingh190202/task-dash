/**
 * API client for Task-Dash backend
 */
import axios, { AxiosInstance, AxiosError } from 'axios'
import type {
  Task, TaskCreate, TaskUpdate, TaskListResponse,
  Tag, TagCreate,
  Device, DeviceCreate, NetworkHealthSummary,
  WeatherResponse, ProductivityHeatmap, ProductivityStats,
  DashboardLayout, NotificationFeed
} from '@/types'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
const API_PREFIX = '/api/v1'

// Create axios instance
const api: AxiosInstance = axios.create({
  baseURL: `${API_BASE_URL}${API_PREFIX}`,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
})

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    console.error('API Error:', error.response?.data || error.message)
    return Promise.reject(error)
  }
)

// ============== Task API ==============

export const taskApi = {
  list: async (params?: {
    page?: number
    page_size?: number
    status?: string
    priority?: string
    sort_by?: string
    sort_order?: string
  }): Promise<TaskListResponse> => {
    const { data } = await api.get('/tasks', { params })
    return data
  },

  get: async (id: string): Promise<Task> => {
    const { data } = await api.get(`/tasks/${id}`)
    return data
  },

  create: async (task: TaskCreate): Promise<Task> => {
    const { data } = await api.post('/tasks', task)
    return data
  },

  update: async (id: string, task: TaskUpdate): Promise<Task> => {
    const { data } = await api.patch(`/tasks/${id}`, task)
    return data
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/tasks/${id}`)
  },

  // Subtasks
  addSubtask: async (taskId: string, subtask: { title: string; order?: number }): Promise<any> => {
    const { data } = await api.post(`/tasks/${taskId}/subtasks`, subtask)
    return data
  },

  updateSubtask: async (taskId: string, subtaskId: string, updates: { title?: string; is_completed?: boolean }): Promise<any> => {
    const { data } = await api.patch(`/tasks/${taskId}/subtasks/${subtaskId}`, updates)
    return data
  },

  deleteSubtask: async (taskId: string, subtaskId: string): Promise<void> => {
    await api.delete(`/tasks/${taskId}/subtasks/${subtaskId}`)
  },

  // Tags
  listTags: async (): Promise<Tag[]> => {
    const { data } = await api.get('/tasks/tags/all')
    return data
  },

  createTag: async (tag: TagCreate): Promise<Tag> => {
    const { data } = await api.post('/tasks/tags', tag)
    return data
  },
}

// ============== Device API ==============

export const deviceApi = {
  list: async (params?: { status?: string; device_type?: string }): Promise<Device[]> => {
    const { data } = await api.get('/devices', { params })
    return data
  },

  get: async (id: string): Promise<Device> => {
    const { data } = await api.get(`/devices/${id}`)
    return data
  },

  create: async (device: DeviceCreate): Promise<Device> => {
    const { data } = await api.post('/devices', device)
    return data
  },

  ping: async (id: string): Promise<any> => {
    const { data } = await api.post(`/devices/${id}/ping`)
    return data
  },

  getMetrics: async (id: string, hours?: number): Promise<any> => {
    const { data } = await api.get(`/devices/${id}/metrics`, { params: { hours } })
    return data
  },

  getNetworkHealth: async (): Promise<NetworkHealthSummary> => {
    const { data } = await api.get('/devices/health/summary')
    return data
  },
}

// ============== Weather API ==============

export const weatherApi = {
  getCurrent: async (lat: number, lon: number): Promise<WeatherResponse> => {
    const { data } = await api.get('/weather', { params: { lat, lon } })
    return data
  },

  getProductivityCorrelation: async (days?: number): Promise<any> => {
    const { data } = await api.get('/weather/productivity-correlation', { params: { days } })
    return data
  },

  getHeatmap: async (days?: number): Promise<ProductivityHeatmap> => {
    const { data } = await api.get('/weather/productivity/heatmap', { params: { days } })
    return data
  },

  getStats: async (): Promise<ProductivityStats> => {
    const { data } = await api.get('/weather/productivity/stats')
    return data
  },
}

// ============== Dashboard API ==============

export const dashboardApi = {
  getLayout: async (): Promise<DashboardLayout> => {
    const { data } = await api.get('/dashboard/layout')
    return data
  },

  saveLayout: async (layout: DashboardLayout): Promise<DashboardLayout> => {
    const { data } = await api.put('/dashboard/layout', layout)
    return data
  },

  resetLayout: async (): Promise<DashboardLayout> => {
    const { data } = await api.post('/dashboard/layout/reset')
    return data
  },

  updateWidget: async (widgetId: string, updates: any): Promise<void> => {
    await api.patch(`/dashboard/layout/widget/${widgetId}`, updates)
  },

  getNotifications: async (): Promise<NotificationFeed> => {
    const { data } = await api.get('/dashboard/notifications')
    return data
  },

  markNotificationRead: async (id: string): Promise<void> => {
    await api.post(`/dashboard/notifications/${id}/read`)
  },

  markAllNotificationsRead: async (): Promise<void> => {
    await api.post('/dashboard/notifications/read-all')
  },
}

// ============== Health Check ==============

export const healthCheck = async (): Promise<{ status: string; app: string; version: string }> => {
  const { data } = await axios.get(`${API_BASE_URL}/health`)
  return data
}

export default api
