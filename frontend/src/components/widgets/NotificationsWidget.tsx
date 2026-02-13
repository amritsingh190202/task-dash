'use client'

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  Bell, 
  Check, 
  CheckCheck,
  Clock,
  Trash2,
  AlertTriangle,
  Info,
  AlertCircle,
  MessageSquare,
  X
} from 'lucide-react'
import { useState } from 'react'
import { dashboardApi } from '@/lib/api'
import { cn, formatTimeAgo } from '@/lib/utils'
import type { WidgetConfig, Notification } from '@/types'

interface NotificationsWidgetProps {
  config: WidgetConfig
}

// Demo notifications for when backend is unavailable
const DEMO_NOTIFICATIONS: Notification[] = [
  {
    id: '1',
    source: 'task',
    type: 'warning',
    title: 'Task deadline approaching',
    message: 'Deploy to production is due today',
    priority: 'high',
    relevance_score: 0.95,
    read: false,
    is_dismissed: false,
    timestamp: new Date(Date.now() - 1800000).toISOString(),
  },
  {
    id: '2',
    source: 'device',
    type: 'info',
    title: 'Smart TV latency spike',
    message: 'Network anomaly detected - 85ms vs 25ms average',
    priority: 'medium',
    relevance_score: 0.78,
    read: false,
    is_dismissed: false,
    timestamp: new Date(Date.now() - 3600000).toISOString(),
  },
  {
    id: '3',
    source: 'system',
    type: 'success',
    title: 'Backup completed',
    message: 'Daily backup finished successfully',
    priority: 'low',
    relevance_score: 0.45,
    read: true,
    is_dismissed: false,
    timestamp: new Date(Date.now() - 7200000).toISOString(),
  },
  {
    id: '4',
    source: 'weather',
    type: 'info',
    title: 'Weather update',
    message: 'Rain expected tomorrow - plan accordingly',
    priority: 'low',
    relevance_score: 0.35,
    read: true,
    is_dismissed: false,
    timestamp: new Date(Date.now() - 14400000).toISOString(),
  },
]

export function NotificationsWidget({ config }: NotificationsWidgetProps) {
  const queryClient = useQueryClient()
  const [filter, setFilter] = useState<'all' | 'unread'>('all')

  const { data: notifications, isLoading, error } = useQuery({
    queryKey: ['notifications'],
    queryFn: () => dashboardApi.getNotifications(),
    refetchInterval: 30000, // 30 seconds
    select: (data) => data.notifications.slice(0, 50) // Limit to 50
  })

  const markAsRead = useMutation({
    mutationFn: (id: string) => dashboardApi.markNotificationRead(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notifications'] })
    }
  })

  const markAllAsRead = useMutation({
    mutationFn: () => Promise.all(
      (notifications || [])
        .filter(n => !n.read)
        .map(n => dashboardApi.markNotificationRead(n.id))
    ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notifications'] })
    }
  })

  if (isLoading) {
    return (
      <div className="space-y-3">
        {[...Array(4)].map((_, i) => (
          <div key={i} className="h-16 bg-slate-700/50 rounded-lg animate-pulse" />
        ))}
      </div>
    )
  }

  // Use demo data if API fails
  const notificationsList = error ? DEMO_NOTIFICATIONS : (notifications || [])

  const filteredNotifications = notificationsList.filter(n => 
    filter === 'all' ? true : !n.read
  )

  const unreadCount = notificationsList.filter(n => !n.read).length

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          {['all', 'unread'].map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f as typeof filter)}
              className={cn(
                'px-3 py-1 text-xs rounded-full transition-colors capitalize',
                filter === f
                  ? 'bg-primary-500/20 text-primary-400'
                  : 'text-slate-500 hover:text-slate-300'
              )}
            >
              {f}
              {f === 'unread' && unreadCount > 0 && (
                <span className="ml-1 bg-primary-500 text-white text-xs px-1.5 rounded-full">
                  {unreadCount}
                </span>
              )}
            </button>
          ))}
        </div>
        
        {unreadCount > 0 && (
          <button
            onClick={() => markAllAsRead.mutate()}
            className="flex items-center gap-1 text-xs text-slate-500 hover:text-slate-300 transition-colors"
          >
            <CheckCheck className="w-3.5 h-3.5" />
            Mark all read
          </button>
        )}
      </div>

      {/* Notifications List */}
      <div className="flex-1 overflow-y-auto -mx-1 px-1 space-y-2 scrollbar-thin">
        <AnimatePresence mode="popLayout">
          {filteredNotifications.length === 0 ? (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="h-full flex items-center justify-center text-center py-8"
            >
              <div>
                <Bell className="w-10 h-10 text-slate-600 mx-auto mb-2" />
                <p className="text-sm text-slate-500">
                  {filter === 'unread' ? 'No unread notifications' : 'No notifications yet'}
                </p>
              </div>
            </motion.div>
          ) : (
            filteredNotifications.map((notification, index) => (
              <NotificationItem
                key={notification.id}
                notification={notification}
                index={index}
                onMarkAsRead={() => markAsRead.mutate(notification.id)}
              />
            ))
          )}
        </AnimatePresence>
      </div>
    </div>
  )
}

function NotificationItem({ 
  notification, 
  index,
  onMarkAsRead 
}: { 
  notification: Notification
  index: number
  onMarkAsRead: () => void 
}) {
  const iconMap = {
    info: { icon: Info, color: 'text-blue-400' },
    warning: { icon: AlertTriangle, color: 'text-amber-400' },
    error: { icon: AlertCircle, color: 'text-red-400' },
    success: { icon: Check, color: 'text-green-400' },
    message: { icon: MessageSquare, color: 'text-primary-400' },
  }

  const { icon: Icon, color } = iconMap[notification.type] || iconMap.info

  return (
    <motion.div
      layout
      initial={{ opacity: 0, x: -20 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: 20 }}
      transition={{ delay: index * 0.05 }}
      className={cn(
        'group relative p-3 rounded-lg border transition-colors',
        notification.read
          ? 'bg-slate-800/30 border-slate-700/30'
          : 'bg-slate-800/60 border-slate-700/60'
      )}
    >
      <div className="flex gap-3">
        {/* Icon */}
        <div className={cn('w-8 h-8 rounded-lg flex items-center justify-center bg-slate-700/50')}>
          <Icon className={cn('w-4 h-4', color)} />
        </div>

        {/* Content */}
        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-2">
            <p className={cn(
              'text-sm leading-tight',
              notification.read ? 'text-slate-400' : 'text-slate-200'
            )}>
              {notification.title}
            </p>
            {!notification.read && (
              <span className="w-2 h-2 bg-primary-500 rounded-full flex-shrink-0 mt-1.5" />
            )}
          </div>
          
          {notification.message && (
            <p className="text-xs text-slate-500 mt-0.5 line-clamp-2">
              {notification.message}
            </p>
          )}

          <div className="flex items-center gap-3 mt-2">
            <span className="flex items-center gap-1 text-xs text-slate-500">
              <Clock className="w-3 h-3" />
              {formatTimeAgo(notification.timestamp)}
            </span>
            
            {notification.relevance_score !== undefined && (
              <span className="text-xs text-slate-600">
                Score: {Math.round(notification.relevance_score * 100)}%
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Actions (visible on hover) */}
      {!notification.read && (
        <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity">
          <button
            onClick={onMarkAsRead}
            className="p-1.5 rounded-md bg-slate-700 hover:bg-slate-600 transition-colors"
            title="Mark as read"
          >
            <Check className="w-3.5 h-3.5 text-slate-300" />
          </button>
        </div>
      )}
    </motion.div>
  )
}
