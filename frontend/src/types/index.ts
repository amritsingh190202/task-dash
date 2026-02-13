/**
 * TypeScript type definitions for Task-Dash
 */

// ============== Task Types ==============

export type TaskStatus = 'pending' | 'in_progress' | 'completed' | 'archived'
export type TaskPriority = 'low' | 'medium' | 'high' | 'critical'

export interface Tag {
  id: string
  name: string
  color: string
  created_at: string
}

export interface Subtask {
  id: string
  task_id: string
  title: string
  is_completed: boolean
  order: number
  created_at: string
  completed_at?: string
}

export interface PriorityBreakdown {
  deadline_score: number
  keyword_score: number
  history_score: number
  dependency_score: number
  final_score: number
  explanation: string
}

export interface Task {
  id: string
  title: string
  description?: string
  status: TaskStatus
  manual_priority: TaskPriority
  smart_priority_score: number
  priority_breakdown?: PriorityBreakdown
  due_date?: string
  created_at: string
  updated_at: string
  completed_at?: string
  estimated_minutes?: number
  actual_minutes?: number
  extracted_keywords?: string[]
  tags: Tag[]
  subtasks: Subtask[]
  subtask_progress: number
  is_overdue: boolean
}

export interface TaskListResponse {
  tasks: Task[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface TaskCreate {
  title: string
  description?: string
  manual_priority?: TaskPriority
  due_date?: string
  estimated_minutes?: number
  tag_ids?: string[]
  dependency_ids?: string[]
  subtasks?: { title: string; order?: number }[]
}

export interface TaskUpdate {
  title?: string
  description?: string
  status?: TaskStatus
  manual_priority?: TaskPriority
  due_date?: string
  estimated_minutes?: number
  actual_minutes?: number
  tag_ids?: string[]
}

export interface TagCreate {
  name: string
  color?: string
}

// ============== Device Types ==============

export type DeviceType = 'server' | 'workstation' | 'router' | 'iot' | 'mobile' | 'other'
export type DeviceStatus = 'online' | 'offline' | 'degraded' | 'unknown'

export interface DeviceCreate {
  name: string
  hostname: string
  ip_address: string
  mac_address?: string
  device_type: DeviceType
}

export interface Device {
  id: string
  name: string
  hostname: string
  ip_address: string
  mac_address?: string
  device_type: DeviceType
  status: DeviceStatus
  last_ping_ms?: number
  avg_ping_ms?: number
  ping_std_dev?: number
  uptime_percentage: number
  is_anomaly: boolean
  anomaly_score: number
  last_anomaly_at?: string
  last_seen_at?: string
  created_at: string
  updated_at: string
}

export interface AnomalyAlert {
  device_id: string
  device_name: string
  alert_type: string
  severity: 'warning' | 'critical'
  current_value: number
  expected_value: number
  std_deviation: number
  message: string
  detected_at: string
}

export interface NetworkHealthSummary {
  total_devices: number
  online_count: number
  offline_count: number
  degraded_count: number
  anomaly_count: number
  average_latency_ms: number
  health_score: number
  active_alerts: AnomalyAlert[]
}

// ============== Weather Types ==============

export type WeatherCondition = 
  | 'clear' | 'cloudy' | 'partly_cloudy' 
  | 'rain' | 'drizzle' | 'thunderstorm' 
  | 'snow' | 'fog' | 'windy'

export interface CurrentWeather {
  condition: WeatherCondition
  temperature: number
  feels_like: number
  humidity: number
  wind_speed: number
  wind_direction: string
  pressure: number
  visibility: number
  uv_index: number
  description: string
  icon: string
  updated_at: string
}

export interface DailyForecast {
  date: string
  day_name: string
  condition: WeatherCondition
  temp_high: number
  temp_low: number
  humidity: number
  precipitation_chance: number
  description: string
  icon: string
}

export interface WeatherResponse {
  location: string
  current: CurrentWeather
  forecast: DailyForecast[]
  productivity_insight?: string
}

// ============== Productivity Types ==============

export interface HeatmapDay {
  date: string
  count: number
  level: 0 | 1 | 2 | 3 | 4
}

export interface ProductivityHeatmap {
  days: HeatmapDay[]
  total_tasks: number
  streak_current: number
  streak_longest: number
  most_productive_day?: string
}

export interface ProductivityStats {
  tasks_completed_today: number
  tasks_completed_week: number
  tasks_completed_month: number
  average_completion_time: number
  on_time_rate: number
  most_productive_hour: number
  most_productive_day: string
}

// ============== Notification Types ==============

export type NotificationSource = 'task' | 'calendar' | 'github' | 'device' | 'weather' | 'system'
export type NotificationPriority = 'low' | 'medium' | 'high' | 'urgent'
export type NotificationType = 'info' | 'warning' | 'error' | 'success' | 'message'

export interface Notification {
  id: string
  source: NotificationSource
  type: NotificationType
  title: string
  message: string
  priority: NotificationPriority
  relevance_score: number
  source_id?: string
  source_url?: string
  icon?: string
  read: boolean
  is_dismissed: boolean
  timestamp: string
  expires_at?: string
}

export interface NotificationFeed {
  notifications: Notification[]
  unread_count: number
  high_priority_count: number
}

// ============== Widget Types ==============

export type WidgetType = 
  | 'tasks' | 'weather' | 'devices' | 'calendar' 
  | 'github' | 'notifications' | 'productivity' | 'clock' | 'notes'

export interface WidgetPosition {
  x: number
  y: number
  w: number
  h: number
}

export interface WidgetConfig {
  id: string
  type: WidgetType
  title: string
  position: WidgetPosition
  is_visible: boolean
  settings?: Record<string, any>
}

export interface DashboardLayout {
  id: string
  name: string
  widgets: WidgetConfig[]
  is_default: boolean
  created_at: string
  updated_at: string
}

// ============== API Response Types ==============

export interface ApiError {
  detail: string
}

export interface HealthCheck {
  status: 'healthy' | 'unhealthy'
  app: string
  version: string
}
