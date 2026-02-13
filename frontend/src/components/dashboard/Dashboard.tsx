'use client'

import { useMemo } from 'react'
import { motion } from 'framer-motion'
import { WidgetGrid } from './WidgetGrid'
import { useDashboardStore } from '@/stores/dashboard'
import { WidgetPalette } from './WidgetPalette'

export function Dashboard() {
  const { isDesignMode, sidebarOpen } = useDashboardStore()

  return (
    <div className="flex min-h-[calc(100vh-64px)]">
      {/* Main Dashboard Area */}
      <main className="flex-1 p-6">
        {/* Design Mode Banner */}
        {isDesignMode && (
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-4 p-3 bg-accent-500/20 border border-accent-500/30 rounded-lg"
          >
            <p className="text-sm text-accent-300">
              <span className="font-semibold">Design Mode Active</span> — 
              Drag widgets to rearrange, resize from corners, or hide widgets using the eye icon.
            </p>
          </motion.div>
        )}

        {/* Widget Grid */}
        <WidgetGrid />
      </main>

      {/* Widget Palette (Design Mode) */}
      {isDesignMode && (
        <motion.aside
          initial={{ opacity: 0, x: 100 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: 100 }}
          className="w-64 bg-dashboard-card border-l border-dashboard-border p-4"
        >
          <WidgetPalette />
        </motion.aside>
      )}
    </div>
  )
}
