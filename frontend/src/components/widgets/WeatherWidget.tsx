'use client'

import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { 
  Sun, 
  Cloud, 
  CloudRain, 
  CloudSnow, 
  CloudLightning,
  CloudDrizzle,
  CloudFog,
  Wind,
  Droplets,
  Thermometer,
  Eye as EyeIcon,
  ArrowUp,
  ArrowDown
} from 'lucide-react'
import { weatherApi } from '@/lib/api'
import { formatTemperature } from '@/lib/utils'
import { useDashboardStore } from '@/stores/dashboard'
import type { WidgetConfig, WeatherCondition, DailyForecast } from '@/types'

interface WeatherWidgetProps {
  config: WidgetConfig
}

const weatherIcons: Record<WeatherCondition, React.ElementType> = {
  clear: Sun,
  cloudy: Cloud,
  partly_cloudy: Cloud,
  rain: CloudRain,
  drizzle: CloudDrizzle,
  thunderstorm: CloudLightning,
  snow: CloudSnow,
  fog: CloudFog,
  windy: Wind,
}

// Demo weather data for when backend is unavailable
const DEMO_WEATHER = {
  location: 'New York, US',
  current: {
    condition: 'partly_cloudy' as WeatherCondition,
    temperature: 18,
    feels_like: 16,
    humidity: 65,
    wind_speed: 12,
    wind_direction: 'NW',
    pressure: 1013,
    visibility: 10,
    uv_index: 4,
    description: 'Partly cloudy',
    icon: '02d',
    updated_at: new Date().toISOString(),
  },
  forecast: [
    { date: '', day_name: 'Today', condition: 'partly_cloudy' as WeatherCondition, temp_high: 20, temp_low: 14, humidity: 65, precipitation_chance: 10, description: 'Partly cloudy', icon: '02d' },
    { date: '', day_name: 'Sat', condition: 'clear' as WeatherCondition, temp_high: 22, temp_low: 15, humidity: 55, precipitation_chance: 5, description: 'Clear sky', icon: '01d' },
    { date: '', day_name: 'Sun', condition: 'rain' as WeatherCondition, temp_high: 18, temp_low: 12, humidity: 80, precipitation_chance: 70, description: 'Light rain', icon: '10d' },
    { date: '', day_name: 'Mon', condition: 'cloudy' as WeatherCondition, temp_high: 17, temp_low: 11, humidity: 75, precipitation_chance: 30, description: 'Overcast', icon: '04d' },
    { date: '', day_name: 'Tue', condition: 'clear' as WeatherCondition, temp_high: 21, temp_low: 14, humidity: 60, precipitation_chance: 5, description: 'Sunny', icon: '01d' },
  ],
  productivity_insight: 'Great weather for focused work! Clear skies ahead.',
}

export function WeatherWidget({ config }: WeatherWidgetProps) {
  const { preferences } = useDashboardStore()
  const location = preferences.defaultLocation || { lat: 28.6139, lon: 77.2090 } // Default: Delhi

  const { data, isLoading, error } = useQuery({
    queryKey: ['weather', location],
    queryFn: () => weatherApi.getCurrent(location.lat, location.lon),
    refetchInterval: 300000, // 5 minutes
    staleTime: 180000 // 3 minutes
  })

  if (isLoading) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="animate-pulse space-y-3">
          <div className="w-16 h-16 bg-slate-700 rounded-full mx-auto" />
          <div className="w-24 h-6 bg-slate-700 rounded mx-auto" />
          <div className="w-32 h-4 bg-slate-700 rounded mx-auto" />
        </div>
      </div>
    )
  }

  // Use demo data if API fails
  const weatherData = error || !data ? DEMO_WEATHER : data
  const { current, forecast, location: locationName, productivity_insight } = weatherData
  const WeatherIcon = weatherIcons[current.condition] || Cloud
  const unit = preferences.temperatureUnit || 'C'

  return (
    <div className="h-full flex flex-col">
      {/* Current Weather */}
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs text-slate-500 mb-1">{locationName}</p>
          <div className="flex items-center gap-3">
            <motion.div
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ type: 'spring', stiffness: 200 }}
            >
              <WeatherIcon className="w-12 h-12 text-primary-400" />
            </motion.div>
            <div>
              <p className="text-3xl font-bold text-slate-100">
                {formatTemperature(current.temperature, unit)}
              </p>
              <p className="text-sm text-slate-400 capitalize">
                {current.description}
              </p>
            </div>
          </div>
        </div>

        {/* Feels Like & High/Low */}
        <div className="text-right">
          <p className="text-xs text-slate-500">
            Feels like {formatTemperature(current.feels_like, unit)}
          </p>
          {forecast[0] && (
            <div className="flex items-center gap-2 mt-1 text-xs">
              <span className="flex items-center text-red-400">
                <ArrowUp className="w-3 h-3" />
                {formatTemperature(forecast[0].temp_high, unit)}
              </span>
              <span className="flex items-center text-blue-400">
                <ArrowDown className="w-3 h-3" />
                {formatTemperature(forecast[0].temp_low, unit)}
              </span>
            </div>
          )}
        </div>
      </div>

      {/* Weather Details */}
      <div className="mt-4 grid grid-cols-3 gap-3">
        <WeatherStat 
          icon={Droplets} 
          label="Humidity" 
          value={`${current.humidity}%`} 
        />
        <WeatherStat 
          icon={Wind} 
          label="Wind" 
          value={`${Math.round(current.wind_speed)} km/h`} 
        />
        <WeatherStat 
          icon={EyeIcon} 
          label="Visibility" 
          value={`${current.visibility} km`} 
        />
      </div>

      {/* 5-Day Forecast */}
      {config.settings?.showForecast && forecast.length > 0 && (
        <div className="mt-4 pt-3 border-t border-slate-700">
          <p className="text-xs text-slate-500 mb-2">5-Day Forecast</p>
          <div className="flex justify-between">
            {forecast.slice(0, 5).map((day, i) => (
              <ForecastDay key={day.date} day={day} isFirst={i === 0} unit={unit} />
            ))}
          </div>
        </div>
      )}

      {/* Productivity Insight */}
      {productivity_insight && (
        <div className="mt-auto pt-3">
          <p className="text-xs text-primary-400 bg-primary-500/10 rounded-lg p-2">
            💡 {productivity_insight}
          </p>
        </div>
      )}
    </div>
  )
}

function WeatherStat({ 
  icon: Icon, 
  label, 
  value 
}: { 
  icon: React.ElementType
  label: string
  value: string 
}) {
  return (
    <div className="text-center">
      <Icon className="w-4 h-4 text-slate-500 mx-auto mb-1" />
      <p className="text-sm font-medium text-slate-200">{value}</p>
      <p className="text-xs text-slate-500">{label}</p>
    </div>
  )
}

function ForecastDay({ 
  day, 
  isFirst,
  unit 
}: { 
  day: DailyForecast
  isFirst: boolean
  unit: 'C' | 'F'
}) {
  const Icon = weatherIcons[day.condition] || Cloud
  
  return (
    <div className="text-center">
      <p className="text-xs text-slate-500">
        {isFirst ? 'Today' : day.day_name.slice(0, 3)}
      </p>
      <Icon className="w-5 h-5 text-slate-400 mx-auto my-1" />
      <p className="text-xs font-medium text-slate-300">
        {Math.round(day.temp_high)}°
      </p>
      <p className="text-xs text-slate-500">
        {Math.round(day.temp_low)}°
      </p>
    </div>
  )
}
