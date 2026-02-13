'use client'

import { Dashboard } from '@/components/dashboard/Dashboard'
import { Header } from '@/components/layout/Header'

export default function Home() {
  return (
    <main className="min-h-screen dashboard-bg">
      <Header />
      <Dashboard />
    </main>
  )
}
