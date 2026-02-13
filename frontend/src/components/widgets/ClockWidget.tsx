'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Calendar } from 'lucide-react'
import type { WidgetConfig } from '@/types'

interface ClockWidgetProps {
  config: WidgetConfig
}

export function ClockWidget({ config }: ClockWidgetProps) {
  const [time, setTime] = useState<Date | null>(null)
  const [is24Hour, setIs24Hour] = useState(false)
  const [mounted, setMounted] = useState(false)

  useEffect(() => {
    setMounted(true)
    setTime(new Date())
    const timer = setInterval(() => {
      setTime(new Date())
    }, 1000)

    return () => clearInterval(timer)
  }, [])

  // Prevent hydration mismatch by not rendering time until mounted
  if (!mounted || !time) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="text-4xl font-mono text-slate-400 dark:text-slate-600 animate-pulse">
          --:--
        </div>
      </div>
    )
  }

  const hours = time.getHours()
  const minutes = time.getMinutes()
  const seconds = time.getSeconds()

  const displayHours = is24Hour ? hours : hours % 12 || 12
  const ampm = hours >= 12 ? 'PM' : 'AM'

  const dayName = time.toLocaleDateString('en-US', { weekday: 'short' })
  const monthDay = time.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })

  return (
    <div className="h-full flex flex-col items-center justify-center p-3 overflow-hidden">
      {/* Main Time Display */}
      <div className="text-center">
        {/* Digital Clock */}
        <div className="flex items-center justify-center gap-0.5">
          {/* Hours */}
          <motion.div
            key={displayHours}
            initial={{ y: -10, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
          >
            <span className="text-5xl font-bold text-slate-800 dark:text-white font-mono tracking-tighter">
              {String(displayHours).padStart(2, '0')}
            </span>
          </motion.div>
          
          {/* Blinking Colon */}
          <motion.span
            animate={{ opacity: seconds % 2 === 0 ? 1 : 0.2 }}
            transition={{ duration: 0.15 }}
            className="text-5xl font-bold text-primary-500 dark:text-primary-400 -mx-0.5"
          >
            :
          </motion.span>
          
          {/* Minutes */}
          <motion.div
            key={minutes}
            initial={{ y: -10, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
          >
            <span className="text-5xl font-bold text-slate-800 dark:text-white font-mono tracking-tighter">
              {String(minutes).padStart(2, '0')}
            </span>
          </motion.div>

          {/* Seconds + AM/PM */}
          <div className="flex flex-col items-start ml-1.5">
            <motion.span
              key={seconds}
              initial={{ scale: 0.8, opacity: 0.5 }}
              animate={{ scale: 1, opacity: 1 }}
              className="text-xl font-semibold text-primary-500 dark:text-primary-400 font-mono leading-none"
            >
              {String(seconds).padStart(2, '0')}
            </motion.span>
            {!is24Hour && (
              <span className="text-xs font-bold text-slate-500 dark:text-slate-400 mt-0.5">
                {ampm}
              </span>
            )}
          </div>
        </div>

        {/* Date Display */}
        <div className="flex items-center justify-center gap-2 mt-2">
          <Calendar className="w-3.5 h-3.5 text-slate-400 dark:text-slate-500" />
          <span className="text-sm font-medium text-slate-600 dark:text-slate-400">
            {dayName}, {monthDay}
          </span>
        </div>

        {/* Toggle Button */}
        <button
          onClick={() => setIs24Hour(!is24Hour)}
          className="mt-2 px-3 py-1 text-xs font-medium
                     text-slate-500 dark:text-slate-400 
                     hover:text-slate-700 dark:hover:text-slate-200
                     bg-slate-200/50 dark:bg-slate-700/30 
                     hover:bg-slate-300/50 dark:hover:bg-slate-600/50
                     rounded-full transition-all"
        >
          {is24Hour ? '12H' : '24H'}
        </button>
      </div>
    </div>
  )
}
