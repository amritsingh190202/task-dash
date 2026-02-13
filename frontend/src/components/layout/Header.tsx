'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { 
  LayoutDashboard, 
  Settings, 
  Bell, 
  Search, 
  Palette,
  Moon,
  Sun,
  Menu,
  X
} from 'lucide-react'
import { useDashboardStore } from '@/stores/dashboard'
import { useTheme } from '@/components/providers'

export function Header() {
  const { isDesignMode, toggleDesignMode, toggleSidebar } = useDashboardStore()
  const { theme, toggleTheme } = useTheme()
  const [searchOpen, setSearchOpen] = useState(false)

  return (
    <header className="sticky top-0 z-50 h-16 glass-header">
      <div className="h-full px-6 flex items-center justify-between">
        {/* Left side - Logo & Title */}
        <div className="flex items-center gap-4">
          <button 
            onClick={toggleSidebar}
            className="lg:hidden p-2 rounded-lg hover:bg-slate-200/50 dark:hover:bg-slate-700/50 transition-colors"
          >
            <Menu className="w-5 h-5 text-slate-600 dark:text-slate-400" />
          </button>
          
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center shadow-lg shadow-primary-500/25">
              <LayoutDashboard className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-lg font-bold text-slate-800 dark:text-slate-100">Task-Dash</h1>
              <p className="text-xs text-slate-500 dark:text-slate-400 hidden sm:block">Personal OS Dashboard</p>
            </div>
          </div>
        </div>

        {/* Center - Search (optional) */}
        <div className="hidden md:flex flex-1 max-w-md mx-8">
          <div className="relative w-full">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400 dark:text-slate-500" />
            <input
              type="text"
              placeholder="Search tasks, devices..."
              className="input w-full pl-10 py-2 text-sm"
            />
          </div>
        </div>

        {/* Right side - Actions */}
        <div className="flex items-center gap-2">
          {/* Mobile search toggle */}
          <button 
            onClick={() => setSearchOpen(!searchOpen)}
            className="md:hidden p-2 rounded-lg hover:bg-slate-200/50 dark:hover:bg-slate-700/50 transition-colors"
          >
            <Search className="w-5 h-5 text-slate-600 dark:text-slate-400" />
          </button>

          {/* Theme Toggle */}
          <motion.button
            whileTap={{ scale: 0.95 }}
            onClick={toggleTheme}
            className="p-2.5 rounded-xl bg-white/50 dark:bg-slate-800/50 hover:bg-white/70 dark:hover:bg-slate-700/70 
                       border border-slate-200/50 dark:border-slate-700/50 transition-all
                       shadow-sm hover:shadow-md"
            title={`Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`}
          >
            <motion.div
              initial={false}
              animate={{ rotate: theme === 'dark' ? 0 : 180 }}
              transition={{ duration: 0.3 }}
            >
              {theme === 'dark' ? (
                <Moon className="w-5 h-5 text-primary-400" />
              ) : (
                <Sun className="w-5 h-5 text-amber-500" />
              )}
            </motion.div>
          </motion.button>

          {/* Design Mode Toggle */}
          <motion.button
            whileTap={{ scale: 0.95 }}
            onClick={toggleDesignMode}
            className={`
              flex items-center gap-2 px-4 py-2.5 rounded-xl transition-all
              ${isDesignMode 
                ? 'bg-accent-500/20 text-accent-600 dark:text-accent-400 border border-accent-500/30 shadow-md shadow-accent-500/20' 
                : 'bg-white/50 dark:bg-slate-800/50 hover:bg-white/70 dark:hover:bg-slate-700/70 text-slate-600 dark:text-slate-400 border border-slate-200/50 dark:border-slate-700/50'
              }
            `}
            title="Toggle Design Mode"
          >
            <Palette className="w-4 h-4" />
            <span className="text-sm font-medium hidden sm:inline">
              {isDesignMode ? 'Exit Design' : 'Customize'}
            </span>
          </motion.button>

          {/* Notifications */}
          <button 
            className="relative p-2.5 rounded-xl bg-white/50 dark:bg-slate-800/50 hover:bg-white/70 dark:hover:bg-slate-700/70 
                       border border-slate-200/50 dark:border-slate-700/50 transition-all"
            title="Notifications"
          >
            <Bell className="w-5 h-5 text-slate-600 dark:text-slate-400" />
            <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-red-500 rounded-full ring-2 ring-white dark:ring-slate-900" />
          </button>

          {/* Settings */}
          <button 
            className="p-2.5 rounded-xl bg-white/50 dark:bg-slate-800/50 hover:bg-white/70 dark:hover:bg-slate-700/70 
                       border border-slate-200/50 dark:border-slate-700/50 transition-all"
            title="Settings"
          >
            <Settings className="w-5 h-5 text-slate-600 dark:text-slate-400" />
          </button>

          {/* User Avatar */}
          <div className="ml-2 w-9 h-9 rounded-xl bg-gradient-to-br from-primary-400 to-accent-500 flex items-center justify-center shadow-md shadow-primary-500/25">
            <span className="text-sm font-semibold text-white">U</span>
          </div>
        </div>
      </div>

      {/* Mobile Search Bar */}
      {searchOpen && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="md:hidden px-4 pb-4"
        >
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400 dark:text-slate-500" />
            <input
              type="text"
              placeholder="Search..."
              className="input w-full pl-10 py-2 text-sm"
              autoFocus
            />
            <button 
              onClick={() => setSearchOpen(false)}
              className="absolute right-3 top-1/2 -translate-y-1/2"
            >
              <X className="w-4 h-4 text-slate-400 dark:text-slate-500" />
            </button>
          </div>
        </motion.div>
      )}
    </header>
  )
}
