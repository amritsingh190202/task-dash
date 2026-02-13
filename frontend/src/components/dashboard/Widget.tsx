'use client'

import { ReactNode } from 'react'
import { motion } from 'framer-motion'
import { 
  GripVertical, 
  Settings, 
  Maximize2, 
  EyeOff,
  MoreVertical 
} from 'lucide-react'
import { useDashboardStore } from '@/stores/dashboard'
import { cn } from '@/lib/utils'
import type { WidgetConfig } from '@/types'

interface WidgetProps {
  config: WidgetConfig
  isDesignMode: boolean
  children: ReactNode
}

export function Widget({ config, isDesignMode, children }: WidgetProps) {
  const { toggleWidgetVisibility, setActiveWidget, activeWidget } = useDashboardStore()
  
  const isActive = activeWidget === config.id

  return (
    <div
      className={cn(
        'widget h-full flex flex-col overflow-hidden',
        isDesignMode && 'cursor-move ring-2 ring-accent-500/40 ring-offset-2 ring-offset-transparent',
        isActive && 'ring-2 ring-primary-500/60'
      )}
      onClick={() => setActiveWidget(config.id)}
    >
      {/* Widget Header */}
      <div className="widget-header flex-shrink-0">
        <div className="flex items-center gap-2">
          {isDesignMode && (
            <div className="widget-drag-handle cursor-grab active:cursor-grabbing">
              <GripVertical className="w-4 h-4 text-slate-400 dark:text-slate-500" />
            </div>
          )}
          <h3 className="widget-title">{config.title}</h3>
        </div>
        
        <div className="flex items-center gap-1">
          {isDesignMode ? (
            <>
              <button
                onClick={(e) => {
                  e.stopPropagation()
                  toggleWidgetVisibility(config.id)
                }}
                className="p-1.5 rounded-lg hover:bg-slate-200/50 dark:hover:bg-slate-700/50 transition-colors"
                title="Hide widget"
              >
                <EyeOff className="w-4 h-4 text-slate-500 dark:text-slate-400" />
              </button>
              <button
                className="p-1.5 rounded-lg hover:bg-slate-200/50 dark:hover:bg-slate-700/50 transition-colors"
                title="Widget settings"
              >
                <Settings className="w-4 h-4 text-slate-500 dark:text-slate-400" />
              </button>
            </>
          ) : (
            <button
              className="p-1.5 rounded-lg hover:bg-slate-200/50 dark:hover:bg-slate-700/50 transition-colors"
              title="More options"
            >
              <MoreVertical className="w-4 h-4 text-slate-500 dark:text-slate-400" />
            </button>
          )}
        </div>
      </div>
      
      {/* Widget Content */}
      <div className="widget-content flex-1 overflow-auto">
        {children}
      </div>
    </div>
  )
}

// Loading skeleton for widgets
export function WidgetSkeleton() {
  return (
    <div className="widget h-full animate-pulse">
      <div className="widget-header">
        <div className="h-4 w-24 bg-slate-300 dark:bg-slate-700 rounded" />
        <div className="h-4 w-4 bg-slate-300 dark:bg-slate-700 rounded" />
      </div>
      <div className="widget-content space-y-3">
        <div className="h-4 w-full bg-slate-300 dark:bg-slate-700 rounded" />
        <div className="h-4 w-3/4 bg-slate-300 dark:bg-slate-700 rounded" />
        <div className="h-4 w-1/2 bg-slate-300 dark:bg-slate-700 rounded" />
      </div>
    </div>
  )
}

// Empty state for widgets
export function WidgetEmpty({ message }: { message: string }) {
  return (
    <div className="h-full flex items-center justify-center text-slate-500 dark:text-slate-400">
      <p className="text-sm">{message}</p>
    </div>
  )
}

// Error state for widgets
export function WidgetError({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="h-full flex flex-col items-center justify-center gap-3">
      <p className="text-sm text-red-500 dark:text-red-400">{message}</p>
      {onRetry && (
        <button onClick={onRetry} className="btn-secondary text-sm py-1 px-3">
          Retry
        </button>
      )}
    </div>
  )
}
