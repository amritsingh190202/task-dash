'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { 
  ChevronLeft, 
  ChevronRight,
  Plus
} from 'lucide-react'
import { cn } from '@/lib/utils'
import type { WidgetConfig } from '@/types'

interface CalendarWidgetProps {
  config: WidgetConfig
}

interface CalendarEvent {
  id: string
  title: string
  date: string
  time?: string
  color: string
}

export function CalendarWidget({ config }: CalendarWidgetProps) {
  const [mounted, setMounted] = useState(false)
  const [currentDate, setCurrentDate] = useState<Date | null>(null)
  const [selectedDate, setSelectedDate] = useState<Date | null>(null)
  const [events, setEvents] = useState<CalendarEvent[]>([])

  useEffect(() => {
    const now = new Date()
    setCurrentDate(now)
    setSelectedDate(now)
    // Mock events for demonstration
    setEvents([
      { id: '1', title: 'Team Standup', date: now.toISOString().split('T')[0], time: '09:00', color: 'bg-blue-500' },
      { id: '2', title: 'Code Review', date: now.toISOString().split('T')[0], time: '14:00', color: 'bg-purple-500' },
      { id: '3', title: 'Sprint Planning', date: new Date(Date.now() + 86400000).toISOString().split('T')[0], time: '10:00', color: 'bg-green-500' },
    ])
    setMounted(true)
  }, [])

  if (!mounted || !currentDate || !selectedDate) {
    return (
      <div className="h-full flex flex-col">
        <div className="h-8 bg-slate-700/50 rounded animate-pulse mb-3" />
        <div className="flex-1 bg-slate-700/30 rounded animate-pulse" />
      </div>
    )
  }

  const year = currentDate.getFullYear()
  const month = currentDate.getMonth()

  // Get calendar grid data
  const firstDayOfMonth = new Date(year, month, 1)
  const lastDayOfMonth = new Date(year, month + 1, 0)
  const firstDayWeekday = firstDayOfMonth.getDay()
  const daysInMonth = lastDayOfMonth.getDate()

  // Create calendar grid
  const calendarDays: (number | null)[] = []
  
  // Add empty cells for days before first day
  for (let i = 0; i < firstDayWeekday; i++) {
    calendarDays.push(null)
  }
  
  // Add days of the month
  for (let i = 1; i <= daysInMonth; i++) {
    calendarDays.push(i)
  }

  const weekdays = ['Su', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa']
  const monthNames = ['January', 'February', 'March', 'April', 'May', 'June', 
                      'July', 'August', 'September', 'October', 'November', 'December']

  const navigateMonth = (direction: number) => {
    setCurrentDate(new Date(year, month + direction, 1))
  }

  const isToday = (day: number) => {
    const today = new Date()
    return day === today.getDate() && 
           month === today.getMonth() && 
           year === today.getFullYear()
  }

  const isSelected = (day: number) => {
    return day === selectedDate.getDate() && 
           month === selectedDate.getMonth() && 
           year === selectedDate.getFullYear()
  }

  const hasEvent = (day: number) => {
    const dateStr = `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`
    return events.some(e => e.date === dateStr)
  }

  const getEventsForDate = (date: Date) => {
    const dateStr = date.toISOString().split('T')[0]
    return events.filter(e => e.date === dateStr)
  }

  const todayEvents = getEventsForDate(selectedDate)

  return (
    <div className="h-full flex flex-col">
      {/* Month Navigation */}
      <div className="flex items-center justify-between mb-3">
        <button
          onClick={() => navigateMonth(-1)}
          className="p-1.5 rounded-lg hover:bg-slate-700 transition-colors"
        >
          <ChevronLeft className="w-4 h-4 text-slate-400" />
        </button>
        
        <h3 className="text-sm font-semibold text-slate-200">
          {monthNames[month]} {year}
        </h3>
        
        <button
          onClick={() => navigateMonth(1)}
          className="p-1.5 rounded-lg hover:bg-slate-700 transition-colors"
        >
          <ChevronRight className="w-4 h-4 text-slate-400" />
        </button>
      </div>

      {/* Weekday Headers */}
      <div className="grid grid-cols-7 gap-1 mb-1">
        {weekdays.map((day) => (
          <div key={day} className="text-center text-xs text-slate-500 py-1">
            {day}
          </div>
        ))}
      </div>

      {/* Calendar Grid */}
      <div className="grid grid-cols-7 gap-1 flex-1">
        {calendarDays.map((day, index) => (
          <motion.button
            key={index}
            whileHover={{ scale: day ? 1.1 : 1 }}
            whileTap={{ scale: day ? 0.95 : 1 }}
            onClick={() => day && setSelectedDate(new Date(year, month, day))}
            disabled={!day}
            className={cn(
              'aspect-square rounded-lg text-xs font-medium transition-colors relative',
              day ? 'hover:bg-slate-700' : '',
              isToday(day || 0) && 'bg-primary-500 text-white hover:bg-primary-600',
              isSelected(day || 0) && !isToday(day || 0) && 'bg-slate-700 text-slate-200',
              !isToday(day || 0) && !isSelected(day || 0) && day && 'text-slate-400'
            )}
          >
            {day}
            {day && hasEvent(day) && !isToday(day) && (
              <span className="absolute bottom-1 left-1/2 -translate-x-1/2 w-1 h-1 bg-primary-400 rounded-full" />
            )}
          </motion.button>
        ))}
      </div>

      {/* Events for Selected Date */}
      <div className="mt-3 pt-3 border-t border-slate-700">
        <div className="flex items-center justify-between mb-2">
          <p className="text-xs text-slate-500">
            {selectedDate.toLocaleDateString('en-US', { weekday: 'long', month: 'short', day: 'numeric' })}
          </p>
          <button className="p-1 rounded hover:bg-slate-700 transition-colors">
            <Plus className="w-3.5 h-3.5 text-slate-400" />
          </button>
        </div>
        
        <div className="space-y-1.5 max-h-20 overflow-y-auto">
          {todayEvents.length === 0 ? (
            <p className="text-xs text-slate-600 text-center py-2">No events</p>
          ) : (
            todayEvents.map((event) => (
              <motion.div
                key={event.id}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                className="flex items-center gap-2 p-1.5 rounded-md bg-slate-800/50"
              >
                <div className={cn('w-1.5 h-4 rounded-full', event.color)} />
                <div className="flex-1 min-w-0">
                  <p className="text-xs text-slate-300 truncate">{event.title}</p>
                </div>
                {event.time && (
                  <span className="text-xs text-slate-500">{event.time}</span>
                )}
              </motion.div>
            ))
          )}
        </div>
      </div>
    </div>
  )
}
