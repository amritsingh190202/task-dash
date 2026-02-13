'use client'

import { useState, useCallback, useMemo } from 'react'
import GridLayout, { Layout } from 'react-grid-layout'
import { motion, AnimatePresence } from 'framer-motion'
import { useDashboardStore } from '@/stores/dashboard'
import { Widget } from '@/components/dashboard/Widget'
import {
  TasksWidget,
  WeatherWidget,
  DevicesWidget,
  ProductivityWidget,
  NotificationsWidget,
  CalendarWidget,
  ClockWidget,
  NotesWidget,
} from '@/components/widgets'
import type { WidgetConfig, WidgetType } from '@/types'

import 'react-grid-layout/css/styles.css'
import 'react-resizable/css/styles.css'

const COLS = 12
const ROW_HEIGHT = 100
const MARGIN: [number, number] = [16, 16]

// Widget component mapping
const widgetComponents: Record<WidgetType, React.ComponentType<{ config: WidgetConfig }>> = {
  tasks: TasksWidget,
  weather: WeatherWidget,
  devices: DevicesWidget,
  productivity: ProductivityWidget,
  notifications: NotificationsWidget,
  calendar: CalendarWidget,
  clock: ClockWidget,
  notes: NotesWidget,
  github: NotesWidget, // Placeholder
}

export function WidgetGrid() {
  const { layout, updateWidgetPosition, isDesignMode } = useDashboardStore()
  const [containerWidth, setContainerWidth] = useState(1200)

  // Filter visible widgets
  const visibleWidgets = useMemo(
    () => layout.filter((w) => w.is_visible),
    [layout]
  )

  // Convert to react-grid-layout format
  const gridLayout: Layout[] = useMemo(
    () =>
      visibleWidgets.map((widget) => ({
        i: widget.id,
        x: widget.position.x,
        y: widget.position.y,
        w: widget.position.w,
        h: widget.position.h,
        minW: 2,
        minH: 1,
        maxW: 12,
        maxH: 8,
      })),
    [visibleWidgets]
  )

  // Handle layout changes
  const handleLayoutChange = useCallback(
    (newLayout: Layout[]) => {
      if (!isDesignMode) return

      newLayout.forEach((item) => {
        updateWidgetPosition(item.i, {
          x: item.x,
          y: item.y,
          w: item.w,
          h: item.h,
        })
      })
    },
    [isDesignMode, updateWidgetPosition]
  )

  // Measure container width
  const containerRef = useCallback((node: HTMLDivElement | null) => {
    if (node !== null) {
      const resizeObserver = new ResizeObserver((entries) => {
        for (const entry of entries) {
          setContainerWidth(entry.contentRect.width)
        }
      })
      resizeObserver.observe(node)
    }
  }, [])

  return (
    <div 
      ref={containerRef} 
      className={`w-full ${isDesignMode ? 'design-mode' : ''}`}
    >
      <GridLayout
        className="layout"
        layout={gridLayout}
        cols={COLS}
        rowHeight={ROW_HEIGHT}
        width={containerWidth}
        margin={MARGIN}
        containerPadding={[0, 0]}
        isDraggable={isDesignMode}
        isResizable={isDesignMode}
        onLayoutChange={handleLayoutChange}
        draggableHandle=".widget-drag-handle"
        resizeHandles={['se']}
        compactType="vertical"
        preventCollision={false}
      >
        {visibleWidgets.map((widget) => {
          const WidgetComponent = widgetComponents[widget.type]
          
          return (
            <div key={widget.id}>
              <AnimatePresence mode="wait">
                <motion.div
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.95 }}
                  transition={{ duration: 0.2 }}
                  className="h-full"
                >
                  <Widget config={widget} isDesignMode={isDesignMode}>
                    {WidgetComponent && <WidgetComponent config={widget} />}
                  </Widget>
                </motion.div>
              </AnimatePresence>
            </div>
          )
        })}
      </GridLayout>
    </div>
  )
}
