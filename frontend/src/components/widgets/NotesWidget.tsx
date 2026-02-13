'use client'

import { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  Plus, 
  Trash2, 
  Pin,
  PinOff,
  Search,
  StickyNote
} from 'lucide-react'
import { cn } from '@/lib/utils'
import type { WidgetConfig } from '@/types'

interface NotesWidgetProps {
  config: WidgetConfig
}

interface Note {
  id: string
  content: string
  color: string
  pinned: boolean
  createdAt: Date
  updatedAt: Date
}

const NOTE_COLORS = [
  { name: 'slate', class: 'bg-slate-700/50 border-slate-600' },
  { name: 'yellow', class: 'bg-yellow-500/20 border-yellow-500/40' },
  { name: 'green', class: 'bg-green-500/20 border-green-500/40' },
  { name: 'blue', class: 'bg-blue-500/20 border-blue-500/40' },
  { name: 'purple', class: 'bg-purple-500/20 border-purple-500/40' },
  { name: 'pink', class: 'bg-pink-500/20 border-pink-500/40' },
]

export function NotesWidget({ config }: NotesWidgetProps) {
  const [notes, setNotes] = useState<Note[]>([])
  const [mounted, setMounted] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [editingId, setEditingId] = useState<string | null>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  // Load notes from localStorage on mount
  useEffect(() => {
    const saved = localStorage.getItem('task-dash-notes')
    if (saved) {
      try {
        const parsed = JSON.parse(saved).map((n: any) => ({
          ...n,
          createdAt: new Date(n.createdAt),
          updatedAt: new Date(n.updatedAt),
        }))
        setNotes(parsed)
      } catch (e) {
        console.error('Failed to parse notes:', e)
      }
    }
    setMounted(true)
  }, [])

  // Persist notes to localStorage
  useEffect(() => {
    if (mounted) {
      localStorage.setItem('task-dash-notes', JSON.stringify(notes))
    }
  }, [notes, mounted])

  // Auto-focus textarea when editing
  useEffect(() => {
    if (editingId && textareaRef.current) {
      textareaRef.current.focus()
    }
  }, [editingId])

  const addNote = () => {
    const newNote: Note = {
      id: Date.now().toString(),
      content: '',
      color: 'slate',
      pinned: false,
      createdAt: new Date(),
      updatedAt: new Date(),
    }
    setNotes(prev => [newNote, ...prev])
    setEditingId(newNote.id)
  }

  const updateNote = (id: string, updates: Partial<Note>) => {
    setNotes(prev => prev.map(note => 
      note.id === id 
        ? { ...note, ...updates, updatedAt: new Date() }
        : note
    ))
  }

  const deleteNote = (id: string) => {
    setNotes(prev => prev.filter(note => note.id !== id))
  }

  const togglePin = (id: string) => {
    setNotes(prev => prev.map(note =>
      note.id === id ? { ...note, pinned: !note.pinned } : note
    ))
  }

  // Filter and sort notes
  const filteredNotes = notes
    .filter(note => 
      note.content.toLowerCase().includes(searchQuery.toLowerCase())
    )
    .sort((a, b) => {
      if (a.pinned !== b.pinned) return a.pinned ? -1 : 1
      return b.updatedAt.getTime() - a.updatedAt.getTime()
    })

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="flex items-center gap-2 mb-3">
        <div className="relative flex-1">
          <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-slate-500" />
          <input
            type="text"
            placeholder="Search notes..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-8 pr-3 py-1.5 text-xs bg-slate-800/50 border border-slate-700 rounded-lg text-slate-300 placeholder:text-slate-500 focus:outline-none focus:border-primary-500"
          />
        </div>
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={addNote}
          className="p-2 bg-primary-500 hover:bg-primary-600 rounded-lg transition-colors"
        >
          <Plus className="w-3.5 h-3.5 text-white" />
        </motion.button>
      </div>

      {/* Notes Grid */}
      <div className="flex-1 overflow-y-auto -mx-1 px-1 scrollbar-thin">
        {filteredNotes.length === 0 ? (
          <div className="h-full flex items-center justify-center text-center">
            <div>
              <StickyNote className="w-10 h-10 text-slate-600 mx-auto mb-2" />
              <p className="text-sm text-slate-500">
                {searchQuery ? 'No matching notes' : 'No notes yet'}
              </p>
              <p className="text-xs text-slate-600 mt-1">
                Click + to create one
              </p>
            </div>
          </div>
        ) : (
          <div className="grid grid-cols-2 gap-2">
            <AnimatePresence mode="popLayout">
              {filteredNotes.map((note) => (
                <NoteCard
                  key={note.id}
                  note={note}
                  isEditing={editingId === note.id}
                  onEdit={() => setEditingId(note.id)}
                  onBlur={() => setEditingId(null)}
                  onUpdate={(updates) => updateNote(note.id, updates)}
                  onDelete={() => deleteNote(note.id)}
                  onTogglePin={() => togglePin(note.id)}
                  textareaRef={editingId === note.id ? textareaRef : undefined}
                />
              ))}
            </AnimatePresence>
          </div>
        )}
      </div>
    </div>
  )
}

function NoteCard({
  note,
  isEditing,
  onEdit,
  onBlur,
  onUpdate,
  onDelete,
  onTogglePin,
  textareaRef,
}: {
  note: Note
  isEditing: boolean
  onEdit: () => void
  onBlur: () => void
  onUpdate: (updates: Partial<Note>) => void
  onDelete: () => void
  onTogglePin: () => void
  textareaRef?: React.RefObject<HTMLTextAreaElement>
}) {
  const colorClass = NOTE_COLORS.find(c => c.name === note.color)?.class || NOTE_COLORS[0].class

  return (
    <motion.div
      layout
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.9 }}
      className={cn(
        'group relative p-2.5 rounded-lg border transition-colors min-h-[80px]',
        colorClass
      )}
    >
      {/* Pin indicator */}
      {note.pinned && (
        <Pin className="absolute top-1.5 right-1.5 w-3 h-3 text-primary-400" />
      )}

      {/* Content */}
      {isEditing ? (
        <textarea
          ref={textareaRef}
          value={note.content}
          onChange={(e) => onUpdate({ content: e.target.value })}
          onBlur={onBlur}
          placeholder="Write something..."
          className="w-full h-full min-h-[60px] bg-transparent text-xs text-slate-200 placeholder:text-slate-500 resize-none focus:outline-none"
        />
      ) : (
        <div 
          onClick={onEdit}
          className="text-xs text-slate-300 whitespace-pre-wrap line-clamp-5 cursor-text"
        >
          {note.content || <span className="text-slate-500">Empty note</span>}
        </div>
      )}

      {/* Actions (visible on hover) */}
      <div className="absolute bottom-1.5 right-1.5 flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
        {/* Color picker */}
        <div className="flex gap-0.5 p-1 bg-slate-900/90 rounded-md">
          {NOTE_COLORS.slice(0, 4).map((color) => (
            <button
              key={color.name}
              onClick={() => onUpdate({ color: color.name })}
              className={cn(
                'w-3 h-3 rounded-full border',
                color.class,
                note.color === color.name && 'ring-1 ring-white'
              )}
            />
          ))}
        </div>
        
        <button
          onClick={onTogglePin}
          className="p-1 bg-slate-900/90 rounded-md hover:bg-slate-800 transition-colors"
          title={note.pinned ? 'Unpin' : 'Pin'}
        >
          {note.pinned ? (
            <PinOff className="w-3 h-3 text-slate-400" />
          ) : (
            <Pin className="w-3 h-3 text-slate-400" />
          )}
        </button>
        
        <button
          onClick={onDelete}
          className="p-1 bg-slate-900/90 rounded-md hover:bg-red-500/50 transition-colors"
          title="Delete"
        >
          <Trash2 className="w-3 h-3 text-slate-400" />
        </button>
      </div>
    </motion.div>
  )
}
