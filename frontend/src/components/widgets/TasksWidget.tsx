'use client'

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  Plus, 
  Check, 
  Circle, 
  ChevronDown, 
  ChevronRight,
  Calendar,
  Tag,
  Zap,
  AlertCircle
} from 'lucide-react'
import { taskApi } from '@/lib/api'
import { cn, formatRelativeTime, getPriorityColor, daysUntil } from '@/lib/utils'
import type { Task, WidgetConfig, TaskStatus } from '@/types'

interface TasksWidgetProps {
  config: WidgetConfig
}

// Demo tasks for when backend is unavailable
const DEMO_TASKS: Task[] = [
  {
    id: '1',
    title: 'Complete project documentation',
    description: 'Write comprehensive docs for the API',
    status: 'in_progress',
    manual_priority: 'high',
    smart_priority_score: 85,
    due_date: new Date(Date.now() + 86400000).toISOString(),
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
    tags: [{ id: '1', name: 'work', color: '#3b82f6', created_at: '' }],
    subtasks: [
      { id: '1', task_id: '1', title: 'API endpoints', is_completed: true, order: 0, created_at: '' },
      { id: '2', task_id: '1', title: 'Authentication', is_completed: false, order: 1, created_at: '' },
    ],
    subtask_progress: 50,
    is_overdue: false,
  },
  {
    id: '2',
    title: 'Review pull requests',
    status: 'pending',
    manual_priority: 'medium',
    smart_priority_score: 72,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
    tags: [{ id: '2', name: 'review', color: '#8b5cf6', created_at: '' }],
    subtasks: [],
    subtask_progress: 0,
    is_overdue: false,
  },
  {
    id: '3',
    title: 'Deploy to production',
    status: 'pending',
    manual_priority: 'critical',
    smart_priority_score: 95,
    due_date: new Date().toISOString(),
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
    tags: [{ id: '3', name: 'urgent', color: '#ef4444', created_at: '' }],
    subtasks: [],
    subtask_progress: 0,
    is_overdue: false,
  },
  {
    id: '4',
    title: 'Team standup meeting',
    status: 'completed',
    manual_priority: 'low',
    smart_priority_score: 45,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
    completed_at: new Date().toISOString(),
    tags: [],
    subtasks: [],
    subtask_progress: 0,
    is_overdue: false,
  },
]

export function TasksWidget({ config }: TasksWidgetProps) {
  const queryClient = useQueryClient()
  const [expandedTask, setExpandedTask] = useState<string | null>(null)
  const [showAddTask, setShowAddTask] = useState(false)
  const [newTaskTitle, setNewTaskTitle] = useState('')

  // Fetch tasks
  const { data, isLoading, error } = useQuery({
    queryKey: ['tasks', config.settings],
    queryFn: () => taskApi.list({
      page: 1,
      page_size: 10,
      sort_by: config.settings?.sortBy || 'smart_priority',
      sort_order: 'desc'
    }),
    refetchInterval: 30000 // Refresh every 30 seconds
  })

  // Create task mutation
  const createTask = useMutation({
    mutationFn: (title: string) => taskApi.create({ title }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] })
      setNewTaskTitle('')
      setShowAddTask(false)
    }
  })

  // Update task mutation
  const updateTask = useMutation({
    mutationFn: ({ id, status }: { id: string; status: TaskStatus }) => 
      taskApi.update(id, { status }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] })
    }
  })

  const handleAddTask = (e: React.FormEvent) => {
    e.preventDefault()
    if (newTaskTitle.trim()) {
      createTask.mutate(newTaskTitle)
    }
  }

  const toggleTaskStatus = (task: Task) => {
    const newStatus: TaskStatus = task.status === 'completed' ? 'pending' : 'completed'
    updateTask.mutate({ id: task.id, status: newStatus })
  }

  if (isLoading) {
    return (
      <div className="space-y-3">
        {[...Array(4)].map((_, i) => (
          <div key={i} className="h-12 bg-slate-700/50 rounded-lg animate-pulse" />
        ))}
      </div>
    )
  }

  // Use demo data if API fails
  const tasks = error ? DEMO_TASKS : (data?.tasks || [])
  const isDemo = !!error

  return (
    <div className="space-y-3 h-full flex flex-col">
      {/* Quick Add Task */}
      <AnimatePresence>
        {showAddTask ? (
          <motion.form
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            onSubmit={handleAddTask}
            className="flex gap-2"
          >
            <input
              type="text"
              value={newTaskTitle}
              onChange={(e) => setNewTaskTitle(e.target.value)}
              placeholder="Task title..."
              className="input flex-1 text-sm py-2"
              autoFocus
            />
            <button 
              type="submit" 
              className="btn-primary py-2 px-3"
              disabled={createTask.isPending}
            >
              <Check className="w-4 h-4" />
            </button>
          </motion.form>
        ) : (
          <motion.button
            onClick={() => setShowAddTask(true)}
            className="flex items-center gap-2 text-sm text-slate-400 hover:text-primary-400 transition-colors"
          >
            <Plus className="w-4 h-4" />
            <span>Add task</span>
          </motion.button>
        )}
      </AnimatePresence>

      {/* Task List */}
      <div className="flex-1 overflow-auto space-y-2">
        <AnimatePresence>
          {tasks.map((task) => (
            <TaskItem
              key={task.id}
              task={task}
              isExpanded={expandedTask === task.id}
              onToggleExpand={() => setExpandedTask(
                expandedTask === task.id ? null : task.id
              )}
              onToggleStatus={() => toggleTaskStatus(task)}
            />
          ))}
        </AnimatePresence>

        {tasks.length === 0 && (
          <div className="text-center py-8 text-slate-500">
            <p className="text-sm">No tasks yet</p>
            <p className="text-xs mt-1">Add your first task above</p>
          </div>
        )}
      </div>

      {/* Summary Footer */}
      {data && (
        <div className="pt-3 border-t border-slate-700 flex items-center justify-between text-xs text-slate-500">
          <span>{data.total} total tasks</span>
          <span>{tasks.filter(t => t.status === 'completed').length} completed</span>
        </div>
      )}
    </div>
  )
}

// Individual Task Item Component
function TaskItem({ 
  task, 
  isExpanded, 
  onToggleExpand, 
  onToggleStatus 
}: { 
  task: Task
  isExpanded: boolean
  onToggleExpand: () => void
  onToggleStatus: () => void
}) {
  const isCompleted = task.status === 'completed'
  const priorityScore = Math.round(task.smart_priority_score * 100)

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      className={cn(
        'bg-slate-800/50 rounded-lg border border-slate-700/50 overflow-hidden',
        isCompleted && 'opacity-60'
      )}
    >
      <div className="p-3 flex items-start gap-3">
        {/* Checkbox */}
        <button
          onClick={onToggleStatus}
          className={cn(
            'mt-0.5 w-5 h-5 rounded border-2 flex items-center justify-center transition-colors',
            isCompleted 
              ? 'bg-primary-500 border-primary-500' 
              : 'border-slate-600 hover:border-primary-500'
          )}
        >
          {isCompleted && <Check className="w-3 h-3 text-white" />}
        </button>

        {/* Task Content */}
        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-2">
            <p className={cn(
              'text-sm font-medium',
              isCompleted && 'line-through text-slate-500'
            )}>
              {task.title}
            </p>
            
            {/* Priority Score */}
            <div className="flex items-center gap-1 shrink-0">
              <Zap className="w-3 h-3 text-primary-400" />
              <span className="text-xs font-mono text-primary-400">
                {priorityScore}
              </span>
            </div>
          </div>

          {/* Tags & Due Date */}
          <div className="flex items-center gap-2 mt-1.5 flex-wrap">
            {task.tags.map((tag) => (
              <span
                key={tag.id}
                className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-xs"
                style={{ 
                  backgroundColor: `${tag.color}20`,
                  color: tag.color 
                }}
              >
                <span className="w-1.5 h-1.5 rounded-full" style={{ backgroundColor: tag.color }} />
                {tag.name}
              </span>
            ))}
            
            {task.due_date && (
              <span className={cn(
                'inline-flex items-center gap-1 text-xs',
                task.is_overdue ? 'text-red-400' : 'text-slate-500'
              )}>
                <Calendar className="w-3 h-3" />
                {daysUntil(task.due_date) === 0 
                  ? 'Today' 
                  : daysUntil(task.due_date) < 0
                    ? 'Overdue'
                    : `${daysUntil(task.due_date)}d`
                }
              </span>
            )}
          </div>

          {/* Subtasks Progress */}
          {task.subtasks.length > 0 && (
            <div className="mt-2 flex items-center gap-2">
              <div className="flex-1 h-1.5 bg-slate-700 rounded-full overflow-hidden">
                <div 
                  className="h-full bg-primary-500 rounded-full transition-all"
                  style={{ width: `${task.subtask_progress * 100}%` }}
                />
              </div>
              <span className="text-xs text-slate-500">
                {task.subtasks.filter(s => s.is_completed).length}/{task.subtasks.length}
              </span>
            </div>
          )}

          {/* Expand/Collapse Button */}
          {(task.description || task.priority_breakdown) && (
            <button
              onClick={onToggleExpand}
              className="mt-2 flex items-center gap-1 text-xs text-slate-500 hover:text-slate-300"
            >
              {isExpanded ? (
                <ChevronDown className="w-3 h-3" />
              ) : (
                <ChevronRight className="w-3 h-3" />
              )}
              <span>{isExpanded ? 'Less' : 'More'}</span>
            </button>
          )}
        </div>
      </div>

      {/* Expanded Details */}
      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="px-3 pb-3 border-t border-slate-700/50"
          >
            <div className="pt-3 space-y-2">
              {task.description && (
                <p className="text-xs text-slate-400">{task.description}</p>
              )}
              
              {task.priority_breakdown && (
                <div className="text-xs">
                  <p className="text-slate-500 mb-1">Priority Breakdown:</p>
                  <p className="text-primary-400">{task.priority_breakdown.explanation}</p>
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}
