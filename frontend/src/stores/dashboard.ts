/**
 * Zustand store for dashboard state management
 */
import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type { WidgetConfig, DashboardLayout } from '@/types'

interface DashboardState {
  // Design mode
  isDesignMode: boolean
  toggleDesignMode: () => void
  
  // Layout
  layout: WidgetConfig[]
  setLayout: (layout: WidgetConfig[]) => void
  updateWidgetPosition: (widgetId: string, position: { x: number; y: number; w: number; h: number }) => void
  toggleWidgetVisibility: (widgetId: string) => void
  
  // Widget settings
  updateWidgetSettings: (widgetId: string, settings: Record<string, any>) => void
  
  // User preferences
  preferences: {
    temperatureUnit: 'C' | 'F'
    timeFormat: '12h' | '24h'
    defaultLocation: { lat: number; lon: number } | null
  }
  setPreferences: (prefs: Partial<DashboardState['preferences']>) => void
  
  // UI state
  activeWidget: string | null
  setActiveWidget: (widgetId: string | null) => void
  sidebarOpen: boolean
  toggleSidebar: () => void
}

// Default widget layout
const defaultLayout: WidgetConfig[] = [
  {
    id: 'tasks-main',
    type: 'tasks',
    title: 'Tasks',
    position: { x: 0, y: 0, w: 6, h: 4 },
    is_visible: true,
    settings: { showCompleted: false, sortBy: 'priority' }
  },
  {
    id: 'weather-main',
    type: 'weather',
    title: 'Weather',
    position: { x: 6, y: 0, w: 3, h: 2 },
    is_visible: true,
    settings: { showForecast: true }
  },
  {
    id: 'devices-main',
    type: 'devices',
    title: 'Network Status',
    position: { x: 9, y: 0, w: 3, h: 2 },
    is_visible: true,
    settings: { showOfflineOnly: false }
  },
  {
    id: 'productivity-main',
    type: 'productivity',
    title: 'Productivity',
    position: { x: 6, y: 2, w: 6, h: 2 },
    is_visible: true,
    settings: { period: 'week' }
  },
  {
    id: 'notifications-main',
    type: 'notifications',
    title: 'Notifications',
    position: { x: 0, y: 4, w: 4, h: 3 },
    is_visible: true,
    settings: { maxItems: 10 }
  },
  {
    id: 'calendar-main',
    type: 'calendar',
    title: 'Calendar',
    position: { x: 4, y: 4, w: 4, h: 3 },
    is_visible: true,
    settings: { view: 'week' }
  },
  {
    id: 'clock-main',
    type: 'clock',
    title: 'Clock',
    position: { x: 8, y: 4, w: 2, h: 2 },
    is_visible: true,
    settings: { showSeconds: true, format: '12h' }
  },
  {
    id: 'notes-main',
    type: 'notes',
    title: 'Quick Notes',
    position: { x: 10, y: 4, w: 2, h: 3 },
    is_visible: true,
    settings: {}
  }
]

export const useDashboardStore = create<DashboardState>()(
  persist(
    (set, get) => ({
      // Design mode
      isDesignMode: false,
      toggleDesignMode: () => set((state) => ({ isDesignMode: !state.isDesignMode })),
      
      // Layout
      layout: defaultLayout,
      setLayout: (layout) => set({ layout }),
      
      updateWidgetPosition: (widgetId, position) => set((state) => ({
        layout: state.layout.map((widget) =>
          widget.id === widgetId
            ? { ...widget, position }
            : widget
        )
      })),
      
      toggleWidgetVisibility: (widgetId) => set((state) => ({
        layout: state.layout.map((widget) =>
          widget.id === widgetId
            ? { ...widget, is_visible: !widget.is_visible }
            : widget
        )
      })),
      
      // Widget settings
      updateWidgetSettings: (widgetId, settings) => set((state) => ({
        layout: state.layout.map((widget) =>
          widget.id === widgetId
            ? { ...widget, settings: { ...widget.settings, ...settings } }
            : widget
        )
      })),
      
      // User preferences
      preferences: {
        temperatureUnit: 'C',
        timeFormat: '24h',
        defaultLocation: null
      },
      setPreferences: (prefs) => set((state) => ({
        preferences: { ...state.preferences, ...prefs }
      })),
      
      // UI state
      activeWidget: null,
      setActiveWidget: (widgetId) => set({ activeWidget: widgetId }),
      sidebarOpen: false,
      toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen }))
    }),
    {
      name: 'task-dash-storage',
      partialize: (state) => ({
        layout: state.layout,
        preferences: state.preferences
      })
    }
  )
)
