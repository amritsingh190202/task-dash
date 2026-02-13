'use client'

import { 
  CheckSquare, 
  Cloud, 
  Monitor, 
  BarChart3, 
  Bell, 
  Calendar, 
  Clock, 
  FileText,
  Github,
  Eye,
  EyeOff
} from 'lucide-react'
import { useDashboardStore } from '@/stores/dashboard'
import type { WidgetType } from '@/types'

const widgetInfo: Record<WidgetType, { icon: React.ElementType; description: string }> = {
  tasks: { icon: CheckSquare, description: 'Manage tasks with smart priority' },
  weather: { icon: Cloud, description: 'Current weather & forecast' },
  devices: { icon: Monitor, description: 'Network device monitoring' },
  productivity: { icon: BarChart3, description: 'Productivity analytics' },
  notifications: { icon: Bell, description: 'Unified notification feed' },
  calendar: { icon: Calendar, description: 'Calendar events' },
  clock: { icon: Clock, description: 'Current time display' },
  notes: { icon: FileText, description: 'Quick notes' },
  github: { icon: Github, description: 'GitHub activity' },
}

export function WidgetPalette() {
  const { layout, toggleWidgetVisibility } = useDashboardStore()

  return (
    <div className="space-y-4">
      <h3 className="text-sm font-semibold text-slate-300 uppercase tracking-wide">
        Widgets
      </h3>
      
      <div className="space-y-2">
        {layout.map((widget) => {
          const info = widgetInfo[widget.type]
          const Icon = info?.icon || CheckSquare
          
          return (
            <div
              key={widget.id}
              className={`
                flex items-center justify-between p-3 rounded-lg border transition-all
                ${widget.is_visible 
                  ? 'bg-slate-800 border-slate-700' 
                  : 'bg-slate-800/50 border-slate-700/50 opacity-60'
                }
              `}
            >
              <div className="flex items-center gap-3">
                <Icon className="w-4 h-4 text-primary-400" />
                <div>
                  <p className="text-sm font-medium text-slate-200">
                    {widget.title}
                  </p>
                  <p className="text-xs text-slate-500">
                    {info?.description}
                  </p>
                </div>
              </div>
              
              <button
                onClick={() => toggleWidgetVisibility(widget.id)}
                className={`
                  p-1.5 rounded-md transition-colors
                  ${widget.is_visible 
                    ? 'hover:bg-slate-700 text-slate-400' 
                    : 'hover:bg-slate-700 text-slate-600'
                  }
                `}
                title={widget.is_visible ? 'Hide widget' : 'Show widget'}
              >
                {widget.is_visible ? (
                  <Eye className="w-4 h-4" />
                ) : (
                  <EyeOff className="w-4 h-4" />
                )}
              </button>
            </div>
          )
        })}
      </div>
      
      <div className="pt-4 border-t border-slate-700">
        <p className="text-xs text-slate-500">
          Tip: Drag widget headers to reposition. Drag corners to resize.
        </p>
      </div>
    </div>
  )
}
