'use client'

import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { 
  TrendingUp, 
  Flame, 
  Target, 
  Clock,
  Calendar,
  Award
} from 'lucide-react'
import { weatherApi } from '@/lib/api'
import { cn, formatDuration } from '@/lib/utils'
import type { WidgetConfig, HeatmapDay } from '@/types'

interface ProductivityWidgetProps {
  config: WidgetConfig
}

// Generate demo heatmap data
function generateDemoHeatmap(): HeatmapDay[] {
  const days: HeatmapDay[] = []
  const today = new Date()
  for (let i = 89; i >= 0; i--) {
    const date = new Date(today)
    date.setDate(date.getDate() - i)
    const count = Math.floor(Math.random() * 8)
    const level = count === 0 ? 0 : count <= 2 ? 1 : count <= 4 ? 2 : count <= 6 ? 3 : 4
    days.push({
      date: date.toISOString().split('T')[0],
      count,
      level: level as 0 | 1 | 2 | 3 | 4,
    })
  }
  return days
}

// Demo data for when backend is unavailable
const DEMO_STATS = {
  tasks_completed_today: 5,
  tasks_completed_week: 23,
  tasks_completed_month: 87,
  average_completion_time: 45,
  on_time_rate: 89,
  most_productive_hour: 10,
  most_productive_day: 'Tuesday',
}

const DEMO_HEATMAP = {
  days: generateDemoHeatmap(),
  total_tasks: 234,
  streak_current: 7,
  streak_longest: 14,
  most_productive_day: 'Tuesday',
}

export function ProductivityWidget({ config }: ProductivityWidgetProps) {
  // Fetch productivity stats
  const { data: statsData, isLoading: statsLoading, error: statsError } = useQuery({
    queryKey: ['productivity-stats'],
    queryFn: () => weatherApi.getStats(),
    refetchInterval: 60000 // 1 minute
  })

  // Fetch heatmap data
  const { data: heatmapData, isLoading: heatmapLoading, error: heatmapError } = useQuery({
    queryKey: ['productivity-heatmap'],
    queryFn: () => weatherApi.getHeatmap(90), // Last 90 days
    staleTime: 300000 // 5 minutes
  })

  const isLoading = statsLoading || heatmapLoading
  
  // Use demo data if API fails
  const stats = statsError ? DEMO_STATS : statsData
  const heatmap = heatmapError ? DEMO_HEATMAP : heatmapData

  if (isLoading) {
    return (
      <div className="space-y-4">
        <div className="grid grid-cols-4 gap-3">
          {[...Array(4)].map((_, i) => (
            <div key={i} className="h-16 bg-slate-700/50 rounded-lg animate-pulse" />
          ))}
        </div>
        <div className="h-24 bg-slate-700/50 rounded-lg animate-pulse" />
      </div>
    )
  }

  return (
    <div className="h-full flex flex-col">
      {/* Quick Stats */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-4">
        <StatCard 
          icon={Target} 
          label="Today" 
          value={stats?.tasks_completed_today || 0}
          trend="+2"
          color="primary"
        />
        <StatCard 
          icon={TrendingUp} 
          label="This Week" 
          value={stats?.tasks_completed_week || 0}
          color="green"
        />
        <StatCard 
          icon={Flame} 
          label="Streak" 
          value={heatmap?.streak_current || 0}
          suffix="days"
          color="orange"
        />
        <StatCard 
          icon={Clock} 
          label="Avg Time" 
          value={formatDuration(stats?.average_completion_time || 0)}
          color="blue"
        />
      </div>

      {/* Contribution Heatmap */}
      <div className="flex-1">
        <div className="flex items-center justify-between mb-2">
          <p className="text-xs text-slate-500">Activity (Last 90 Days)</p>
          <div className="flex items-center gap-1 text-xs text-slate-500">
            <span>Less</span>
            <div className="flex gap-0.5">
              {[0, 1, 2, 3, 4].map((level) => (
                <div 
                  key={level} 
                  className={cn('w-2.5 h-2.5 rounded-sm', `heatmap-level-${level}`)} 
                />
              ))}
            </div>
            <span>More</span>
          </div>
        </div>
        
        <HeatmapGrid days={heatmap?.days || []} />
      </div>

      {/* Best Stats */}
      <div className="mt-3 pt-3 border-t border-slate-700 flex items-center justify-between">
        <div className="flex items-center gap-2 text-xs">
          <Award className="w-4 h-4 text-yellow-400" />
          <span className="text-slate-400">Best day:</span>
          <span className="text-slate-200 font-medium">
            {stats?.most_productive_day || 'N/A'}
          </span>
        </div>
        <div className="flex items-center gap-2 text-xs">
          <Clock className="w-4 h-4 text-primary-400" />
          <span className="text-slate-400">Peak hour:</span>
          <span className="text-slate-200 font-medium">
            {stats?.most_productive_hour !== undefined 
              ? `${stats.most_productive_hour}:00` 
              : 'N/A'
            }
          </span>
        </div>
        <div className="flex items-center gap-2 text-xs">
          <Target className="w-4 h-4 text-green-400" />
          <span className="text-slate-400">On-time:</span>
          <span className="text-slate-200 font-medium">
            {stats?.on_time_rate || 0}%
          </span>
        </div>
      </div>
    </div>
  )
}

function StatCard({ 
  icon: Icon, 
  label, 
  value, 
  suffix,
  trend,
  color 
}: { 
  icon: React.ElementType
  label: string
  value: number | string
  suffix?: string
  trend?: string
  color: 'primary' | 'green' | 'orange' | 'blue'
}) {
  const colors = {
    primary: 'text-primary-400 bg-primary-500/20',
    green: 'text-green-400 bg-green-500/20',
    orange: 'text-orange-400 bg-orange-500/20',
    blue: 'text-blue-400 bg-blue-500/20',
  }

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="bg-slate-800/50 rounded-lg p-3 border border-slate-700/50"
    >
      <div className="flex items-center justify-between mb-2">
        <div className={cn('w-7 h-7 rounded-lg flex items-center justify-center', colors[color])}>
          <Icon className={cn('w-4 h-4', colors[color].split(' ')[0])} />
        </div>
        {trend && (
          <span className="text-xs text-green-400">{trend}</span>
        )}
      </div>
      <p className="text-xl font-bold text-slate-100">
        {value}
        {suffix && <span className="text-xs font-normal text-slate-500 ml-1">{suffix}</span>}
      </p>
      <p className="text-xs text-slate-500">{label}</p>
    </motion.div>
  )
}

function HeatmapGrid({ days }: { days: HeatmapDay[] }) {
  // Organize days into weeks
  const weeks: HeatmapDay[][] = []
  let currentWeek: HeatmapDay[] = []

  // Get the first day's weekday to align properly
  if (days.length > 0) {
    const firstDate = new Date(days[0].date)
    const firstDayOfWeek = firstDate.getDay()
    
    // Add empty cells for alignment
    for (let i = 0; i < firstDayOfWeek; i++) {
      currentWeek.push({ date: '', count: 0, level: 0 })
    }
  }

  days.forEach((day) => {
    currentWeek.push(day)
    if (currentWeek.length === 7) {
      weeks.push(currentWeek)
      currentWeek = []
    }
  })

  // Add remaining days
  if (currentWeek.length > 0) {
    weeks.push(currentWeek)
  }

  // Take last 13 weeks to fit in widget
  const displayWeeks = weeks.slice(-13)

  return (
    <div className="flex gap-1 overflow-hidden">
      {displayWeeks.map((week, weekIndex) => (
        <div key={weekIndex} className="flex flex-col gap-1">
          {week.map((day, dayIndex) => (
            <motion.div
              key={day.date || `empty-${weekIndex}-${dayIndex}`}
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: weekIndex * 0.02 }}
              className={cn(
                'w-3 h-3 rounded-sm transition-colors',
                day.date ? `heatmap-level-${day.level}` : 'bg-transparent'
              )}
              title={day.date ? `${day.date}: ${day.count} tasks` : ''}
            />
          ))}
        </div>
      ))}
    </div>
  )
}
