'use client'

import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { 
  Server, 
  Laptop, 
  Router, 
  Smartphone,
  Activity,
  Wifi,
  WifiOff,
  AlertTriangle,
  CheckCircle,
  XCircle,
  MoreHorizontal
} from 'lucide-react'
import { deviceApi } from '@/lib/api'
import { cn, getStatusColor } from '@/lib/utils'
import type { WidgetConfig, Device, DeviceType, DeviceStatus } from '@/types'

interface DevicesWidgetProps {
  config: WidgetConfig
}

const deviceIcons: Record<DeviceType, React.ElementType> = {
  server: Server,
  workstation: Laptop,
  router: Router,
  iot: Activity,
  mobile: Smartphone,
  other: Activity,
}

const statusIcons: Record<DeviceStatus, React.ElementType> = {
  online: CheckCircle,
  offline: XCircle,
  degraded: AlertTriangle,
  unknown: MoreHorizontal,
}

// Demo data for when backend is unavailable
const DEMO_HEALTH = {
  total_devices: 5,
  online_count: 4,
  offline_count: 0,
  degraded_count: 1,
  anomaly_count: 1,
  average_latency_ms: 24,
  health_score: 92,
  active_alerts: [
    {
      device_id: '1',
      device_name: 'Home Server',
      alert_type: 'latency_spike',
      severity: 'warning' as const,
      current_value: 85,
      expected_value: 25,
      std_deviation: 2.4,
      message: 'Latency spike detected (85ms vs 25ms avg)',
      detected_at: new Date().toISOString(),
    }
  ],
}

const DEMO_DEVICES: Device[] = [
  { id: '1', name: 'Home Server', hostname: 'server.local', ip_address: '192.168.1.100', device_type: 'server', status: 'online', last_ping_ms: 12, avg_ping_ms: 15, uptime_percentage: 99.9, is_anomaly: false, anomaly_score: 0, created_at: '', updated_at: '' },
  { id: '2', name: 'Main Router', hostname: 'router.local', ip_address: '192.168.1.1', device_type: 'router', status: 'online', last_ping_ms: 2, avg_ping_ms: 3, uptime_percentage: 100, is_anomaly: false, anomaly_score: 0, created_at: '', updated_at: '' },
  { id: '3', name: 'Work Laptop', hostname: 'laptop.local', ip_address: '192.168.1.42', device_type: 'workstation', status: 'online', last_ping_ms: 5, avg_ping_ms: 6, uptime_percentage: 98.5, is_anomaly: false, anomaly_score: 0, created_at: '', updated_at: '' },
  { id: '4', name: 'Smart TV', hostname: 'tv.local', ip_address: '192.168.1.80', device_type: 'iot', status: 'degraded', last_ping_ms: 85, avg_ping_ms: 25, uptime_percentage: 95, is_anomaly: true, anomaly_score: 2.4, created_at: '', updated_at: '' },
  { id: '5', name: 'iPhone', hostname: 'phone.local', ip_address: '192.168.1.55', device_type: 'mobile', status: 'online', last_ping_ms: 18, avg_ping_ms: 20, uptime_percentage: 90, is_anomaly: false, anomaly_score: 0, created_at: '', updated_at: '' },
]

export function DevicesWidget({ config }: DevicesWidgetProps) {
  // Fetch network health summary
  const { data: healthData, isLoading: healthLoading, error: healthError } = useQuery({
    queryKey: ['network-health'],
    queryFn: () => deviceApi.getNetworkHealth(),
    refetchInterval: 30000 // 30 seconds
  })

  // Fetch devices list
  const { data: devicesData, isLoading: devicesLoading, error: devicesError } = useQuery({
    queryKey: ['devices'],
    queryFn: () => deviceApi.list(),
    refetchInterval: 30000
  })

  const isLoading = healthLoading || devicesLoading
  
  // Use demo data if API fails
  const health = healthError ? DEMO_HEALTH : healthData
  const devices = devicesError ? DEMO_DEVICES : devicesData

  if (isLoading) {
    return (
      <div className="space-y-3">
        <div className="h-20 bg-slate-700/50 rounded-lg animate-pulse" />
        <div className="space-y-2">
          {[...Array(3)].map((_, i) => (
            <div key={i} className="h-10 bg-slate-700/50 rounded-lg animate-pulse" />
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="h-full flex flex-col">
      {/* Network Health Overview */}
      {health && (
        <div className="bg-slate-800/50 rounded-lg p-3 mb-4">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2">
              <div className={cn(
                'w-3 h-3 rounded-full',
                health.health_score >= 90 ? 'bg-green-500' :
                health.health_score >= 70 ? 'bg-yellow-500' : 'bg-red-500'
              )} />
              <span className="text-sm font-medium text-slate-200">
                Network Health
              </span>
            </div>
            <span className={cn(
              'text-2xl font-bold',
              health.health_score >= 90 ? 'text-green-400' :
              health.health_score >= 70 ? 'text-yellow-400' : 'text-red-400'
            )}>
              {Math.round(health.health_score)}%
            </span>
          </div>

          {/* Quick Stats */}
          <div className="grid grid-cols-4 gap-2 text-center">
            <StatusStat 
              count={health.online_count} 
              label="Online" 
              color="text-green-400" 
            />
            <StatusStat 
              count={health.offline_count} 
              label="Offline" 
              color="text-red-400" 
            />
            <StatusStat 
              count={health.anomaly_count} 
              label="Alerts" 
              color="text-yellow-400" 
            />
            <StatusStat 
              count={Math.round(health.average_latency_ms)} 
              label="Avg ms" 
              color="text-blue-400" 
            />
          </div>
        </div>
      )}

      {/* Alerts */}
      {health?.active_alerts && health.active_alerts.length > 0 && (
        <div className="mb-3">
          {health.active_alerts.slice(0, 2).map((alert) => (
            <motion.div
              key={`${alert.device_id}-${alert.detected_at}`}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              className={cn(
                'flex items-center gap-2 p-2 rounded-lg mb-2',
                alert.severity === 'critical' 
                  ? 'bg-red-500/20 border border-red-500/30' 
                  : 'bg-yellow-500/20 border border-yellow-500/30'
              )}
            >
              <AlertTriangle className={cn(
                'w-4 h-4',
                alert.severity === 'critical' ? 'text-red-400' : 'text-yellow-400'
              )} />
              <div className="flex-1 min-w-0">
                <p className="text-xs text-slate-200 truncate">
                  {alert.device_name}
                </p>
                <p className="text-xs text-slate-400 truncate">
                  {alert.message}
                </p>
              </div>
            </motion.div>
          ))}
        </div>
      )}

      {/* Device List */}
      <div className="flex-1 overflow-auto space-y-2">
        {devices?.map((device) => (
          <DeviceItem key={device.id} device={device} />
        ))}

        {(!devices || devices.length === 0) && (
          <div className="text-center py-4 text-slate-500">
            <p className="text-sm">No devices configured</p>
            <p className="text-xs mt-1">Add devices to monitor</p>
          </div>
        )}
      </div>
    </div>
  )
}

function StatusStat({ 
  count, 
  label, 
  color 
}: { 
  count: number
  label: string
  color: string 
}) {
  return (
    <div>
      <p className={cn('text-lg font-semibold', color)}>{count}</p>
      <p className="text-xs text-slate-500">{label}</p>
    </div>
  )
}

function DeviceItem({ device }: { device: Device }) {
  const DeviceIcon = deviceIcons[device.device_type] || Activity
  const StatusIcon = statusIcons[device.status]
  
  const statusColors: Record<DeviceStatus, string> = {
    online: 'text-green-400',
    offline: 'text-red-400',
    degraded: 'text-yellow-400',
    unknown: 'text-slate-400'
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 5 }}
      animate={{ opacity: 1, y: 0 }}
      className={cn(
        'flex items-center gap-3 p-2 rounded-lg bg-slate-800/30 border',
        device.is_anomaly 
          ? 'border-yellow-500/30' 
          : 'border-slate-700/50'
      )}
    >
      {/* Device Icon */}
      <div className={cn(
        'w-8 h-8 rounded-lg flex items-center justify-center',
        device.status === 'online' ? 'bg-green-500/20' :
        device.status === 'offline' ? 'bg-red-500/20' :
        device.status === 'degraded' ? 'bg-yellow-500/20' :
        'bg-slate-700'
      )}>
        <DeviceIcon className={cn(
          'w-4 h-4',
          statusColors[device.status]
        )} />
      </div>

      {/* Device Info */}
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2">
          <p className="text-sm font-medium text-slate-200 truncate">
            {device.name}
          </p>
          {device.is_anomaly && (
            <AlertTriangle className="w-3 h-3 text-yellow-400 shrink-0" />
          )}
        </div>
        <p className="text-xs text-slate-500 truncate">
          {device.ip_address}
        </p>
      </div>

      {/* Status & Latency */}
      <div className="text-right shrink-0">
        <div className="flex items-center gap-1">
          <StatusIcon className={cn('w-3 h-3', statusColors[device.status])} />
          <span className={cn('text-xs capitalize', statusColors[device.status])}>
            {device.status}
          </span>
        </div>
        {device.last_ping_ms !== null && device.last_ping_ms !== undefined && (
          <p className="text-xs text-slate-500">
            {Math.round(device.last_ping_ms)}ms
          </p>
        )}
      </div>
    </motion.div>
  )
}
