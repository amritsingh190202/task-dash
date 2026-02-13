# Task-Dash: Personal OS Dashboard

> A feature-rich, productivity-oriented dashboard built with Next.js and FastAPI, featuring a modern Bento Box grid layout with glassmorphism aesthetics.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Next.js](https://img.shields.io/badge/Next.js-14.1.0-black)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-009688)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Workflow](#-workflow)
- [Component Deep Dive](#-component-deep-dive)
- [State Management](#-state-management)
- [Styling System](#-styling-system)
- [API Endpoints](#-api-endpoints)
- [Machine Learning Features](#-machine-learning-features)
- [Installation](#-installation)
- [Development](#-development)
- [Deployment](#-deployment)

---

## 🎯 Overview

Task-Dash is a Personal OS Dashboard that combines the power of a Python/FastAPI backend with data science capabilities and a modern Next.js frontend. It provides a unified interface for managing tasks, monitoring devices, tracking productivity, and staying organized.

### Design Philosophy

- **Bento Box Layout**: A grid-based widget system inspired by Japanese bento boxes, where each widget is a self-contained module
- **Glassmorphism**: Modern frosted-glass UI with transparency, backdrop blur, and subtle gradients
- **Dark/Light Themes**: Full theme support with smooth transitions and proper color adaptation
- **Offline-First**: Widgets function with demo data when the backend is unavailable

---

## ✨ Features

### Core Functionality

| Feature | Description |
|---------|-------------|
| **Task Management** | Priority-scored tasks with ML-based ranking, subtasks, and due dates |
| **Weather Widget** | Current conditions and 5-day forecast with location support |
| **Device Monitoring** | Network health monitoring with device status tracking |
| **Productivity Analytics** | GitHub-style contribution heatmap and productivity statistics |
| **Notifications** | Relevance-ranked notification feed with NLP scoring |
| **Calendar** | Event management with weekly/monthly views |
| **Clock** | Real-time digital clock with 12h/24h toggle |
| **Quick Notes** | Persistent notes with local storage |

### UI Features

- **Draggable Widgets**: Rearrange your dashboard layout
- **Resizable Widgets**: Customize widget sizes
- **Design Mode**: Toggle to show/hide and reorganize widgets
- **Theme Toggle**: Switch between dark and light modes
- **Responsive Design**: Works on mobile, tablet, and desktop
- **Animated Backgrounds**: Subtle gradient animations

---

## 🏗 Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT (Browser)                         │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                    Next.js Frontend                          │ │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │ │
│  │  │  Tasks   │  │ Weather  │  │ Devices  │  │  Clock   │    │ │
│  │  │  Widget  │  │  Widget  │  │  Widget  │  │  Widget  │    │ │
│  │  └────┬─────┘  └────┬─────┘  └────┬─────┘  └──────────┘    │ │
│  │       │              │              │                        │ │
│  │  ┌────▼──────────────▼──────────────▼────┐                  │ │
│  │  │         TanStack Query (React Query)   │                  │ │
│  │  │            + Zustand Store             │                  │ │
│  │  └────────────────────┬───────────────────┘                  │ │
│  └───────────────────────┼───────────────────────────────────────┘ │
│                          │ HTTP/REST                              │
└──────────────────────────┼──────────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────────┐
│                         SERVER (Backend)                            │
│  ┌─────────────────────────────────────────────────────────────────┐│
│  │                      FastAPI Application                        ││
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────────────┐   ││
│  │  │ /tasks  │  │/weather │  │/devices │  │   /dashboard    │   ││
│  │  │ Router  │  │ Router  │  │ Router  │  │     Router      │   ││
│  │  └────┬────┘  └────┬────┘  └────┬────┘  └────────┬────────┘   ││
│  │       │            │            │                 │            ││
│  │  ┌────▼────────────▼────────────▼─────────────────▼────────┐  ││
│  │  │              ML/Data Science Layer                       │  ││
│  │  │  ┌──────────────┐  ┌────────────────┐  ┌─────────────┐  │  ││
│  │  │  │Priority Scorer│  │Anomaly Detector│  │Notification │  │  ││
│  │  │  │   (sklearn)   │  │   (Z-score)    │  │   Ranker    │  │  ││
│  │  │  └──────────────┘  └────────────────┘  └─────────────┘  │  ││
│  │  └─────────────────────────────────────────────────────────┘  ││
│  └───────────────────────────────────────────────────────────────┘│
│                              │                                     │
│  ┌───────────────────────────▼───────────────────────────────────┐│
│  │                     Data Layer                                 ││
│  │  ┌─────────────┐      ┌─────────────┐      ┌─────────────┐   ││
│  │  │  PostgreSQL │      │    Redis    │      │   SQLAlchemy │   ││
│  │  │  (Primary)  │      │   (Cache)   │      │    (ORM)     │   ││
│  │  └─────────────┘      └─────────────┘      └─────────────┘   ││
│  └───────────────────────────────────────────────────────────────┘│
└────────────────────────────────────────────────────────────────────┘
```

---

## 🛠 Tech Stack

### Frontend

| Technology | Purpose |
|------------|---------|
| **Next.js 14** | React framework with App Router |
| **TypeScript** | Type-safe JavaScript |
| **Tailwind CSS** | Utility-first CSS framework |
| **Framer Motion** | Smooth animations |
| **react-grid-layout** | Draggable/resizable grid |
| **Zustand** | Lightweight state management |
| **TanStack Query** | Server state management |
| **Lucide React** | Icon library |

### Backend

| Technology | Purpose |
|------------|---------|
| **FastAPI** | Modern Python web framework |
| **SQLAlchemy** | Async ORM for database |
| **PostgreSQL** | Primary database |
| **Redis** | Caching layer |
| **Pydantic v2** | Data validation |
| **pandas** | Data manipulation |
| **scikit-learn** | ML models |
| **scipy** | Statistical analysis |

### DevOps

| Technology | Purpose |
|------------|---------|
| **Docker** | Containerization |
| **Docker Compose** | Multi-container orchestration |
| **Nginx** | Reverse proxy |

---

## 📁 Project Structure

```
task-dash/
├── backend/                    # FastAPI Backend
│   ├── app/
│   │   ├── api/
│   │   │   └── routers/       # API endpoint handlers
│   │   │       ├── tasks.py   # Task CRUD operations
│   │   │       ├── devices.py # Device monitoring
│   │   │       ├── weather.py # Weather data
│   │   │       └── dashboard.py # Dashboard aggregation
│   │   ├── core/
│   │   │   ├── config.py      # Environment configuration
│   │   │   ├── database.py    # Database connection
│   │   │   └── redis_cache.py # Redis caching utilities
│   │   ├── ml/                # Machine Learning modules
│   │   │   ├── priority_scorer.py      # Task priority ML
│   │   │   ├── anomaly_detector.py     # Anomaly detection
│   │   │   ├── notification_ranker.py  # NLP notification ranking
│   │   │   └── productivity_analyzer.py # Productivity analysis
│   │   ├── models/            # SQLAlchemy ORM models
│   │   │   └── schemas.py     # Pydantic validation schemas
│   │   └── main.py            # FastAPI application entry
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/                   # Next.js Frontend
│   ├── src/
│   │   ├── app/               # Next.js App Router
│   │   │   ├── layout.tsx     # Root layout with providers
│   │   │   ├── page.tsx       # Main dashboard page
│   │   │   └── globals.css    # Global styles & Tailwind
│   │   ├── components/
│   │   │   ├── dashboard/     # Dashboard components
│   │   │   │   ├── Dashboard.tsx
│   │   │   │   ├── Widget.tsx      # Widget wrapper
│   │   │   │   ├── WidgetGrid.tsx  # Grid layout manager
│   │   │   │   └── WidgetPalette.tsx
│   │   │   ├── widgets/       # Individual widget components
│   │   │   │   ├── TasksWidget.tsx
│   │   │   │   ├── WeatherWidget.tsx
│   │   │   │   ├── DevicesWidget.tsx
│   │   │   │   ├── ProductivityWidget.tsx
│   │   │   │   ├── NotificationsWidget.tsx
│   │   │   │   ├── CalendarWidget.tsx
│   │   │   │   ├── ClockWidget.tsx
│   │   │   │   └── NotesWidget.tsx
│   │   │   ├── layout/        # Layout components
│   │   │   │   └── Header.tsx
│   │   │   └── providers.tsx  # React context providers
│   │   ├── lib/
│   │   │   ├── api.ts         # API client functions
│   │   │   └── utils.ts       # Utility functions
│   │   ├── stores/
│   │   │   └── dashboard.ts   # Zustand store
│   │   └── types/
│   │       └── index.ts       # TypeScript type definitions
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   ├── package.json
│   └── Dockerfile
│
├── docker-compose.yml         # Docker orchestration
├── nginx.conf                 # Nginx configuration
└── README.md                  # Project overview
```

---

## 🔄 Workflow

### Application Lifecycle

```
┌─────────────────────────────────────────────────────────────────┐
│                    APPLICATION STARTUP                          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ 1. Backend Initialization                                        │
│    ├─ Load environment configuration                            │
│    ├─ Initialize database connection pool                       │
│    ├─ Connect to Redis cache                                    │
│    ├─ Initialize ML models (Priority Scorer, Anomaly Detector)  │
│    └─ Start FastAPI server on port 8000                         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ 2. Frontend Initialization                                       │
│    ├─ Next.js server starts                                     │
│    ├─ Load theme from localStorage (dark/light)                 │
│    ├─ Initialize Zustand store with persisted layout            │
│    ├─ Setup TanStack Query client                               │
│    └─ Render dashboard with widgets                             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ 3. Widget Data Loading                                           │
│    ├─ Each widget uses useQuery() hook                          │
│    ├─ API calls made to backend endpoints                       │
│    ├─ If API fails → fallback to demo data                      │
│    ├─ Data cached by TanStack Query (1 min stale time)         │
│    └─ UI renders with loading → success/error states            │
└─────────────────────────────────────────────────────────────────┘
```

### User Interaction Flow

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│    User      │     │   Frontend   │     │   Backend    │
└──────┬───────┘     └──────┬───────┘     └──────┬───────┘
       │                    │                    │
       │  Open Dashboard    │                    │
       │───────────────────>│                    │
       │                    │  GET /api/tasks    │
       │                    │───────────────────>│
       │                    │                    │ Query DB
       │                    │                    │ Run ML scoring
       │                    │  JSON Response     │
       │                    │<───────────────────│
       │  Render Widgets    │                    │
       │<───────────────────│                    │
       │                    │                    │
       │  Toggle Theme      │                    │
       │───────────────────>│                    │
       │                    │ Update Context     │
       │                    │ Save to localStorage
       │  Theme Changes     │                    │
       │<───────────────────│                    │
       │                    │                    │
       │  Enter Design Mode │                    │
       │───────────────────>│                    │
       │                    │ Update Zustand     │
       │  Show Drag Handles │                    │
       │<───────────────────│                    │
       │                    │                    │
       │  Drag Widget       │                    │
       │───────────────────>│                    │
       │                    │ Update Layout      │
       │                    │ Persist to localStorage
       │  New Position      │                    │
       │<───────────────────│                    │
       │                    │                    │
```

### Data Flow for Task Priority Scoring

```
┌─────────────────────────────────────────────────────────────────┐
│                    PRIORITY SCORING PIPELINE                     │
└─────────────────────────────────────────────────────────────────┘

   ┌─────────┐
   │  Task   │
   │ Created │
   └────┬────┘
        │
        ▼
┌───────────────────┐
│ Feature Extraction │
│  ├─ deadline_days  │  (days until due)
│  ├─ keyword_count  │  (urgent words found)
│  ├─ history_weight │  (similar task history)
│  └─ dependency_ct  │  (blocking tasks)
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│ Weighted Scoring  │
│                   │
│ deadline:    35%  │
│ keywords:    25%  │
│ history:     20%  │
│ dependencies: 20% │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│ Score Calculation │
│                   │
│ score = Σ(wi × fi)│
│ normalized 0-100  │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│ Priority Mapping  │
│                   │
│ 80-100: Critical  │
│ 60-79:  High      │
│ 40-59:  Medium    │
│ 0-39:   Low       │
└─────────┬─────────┘
          │
          ▼
   ┌─────────┐
   │  Sorted │
   │  Tasks  │
   └─────────┘
```

---

## 🧩 Component Deep Dive

### Widget System

Each widget follows a consistent pattern:

```typescript
// Widget Structure
interface WidgetConfig {
  id: string           // Unique identifier
  type: WidgetType     // 'tasks' | 'weather' | 'clock' | etc.
  title: string        // Display title
  position: {
    x: number          // Grid column (0-11)
    y: number          // Grid row
    w: number          // Width in columns
    h: number          // Height in rows
  }
  is_visible: boolean  // Show/hide toggle
  settings: Record<string, any>  // Widget-specific settings
}
```

### Widget Lifecycle

```
┌─────────────────┐
│  Widget Mount   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌─────────────────┐
│  useQuery Hook  │────>│  API Request    │
│  (TanStack)     │     │  (or demo data) │
└────────┬────────┘     └─────────────────┘
         │
         ▼
┌─────────────────┐
│ Loading State   │  Shows skeleton/spinner
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Success/Error   │  Render data or fallback
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Auto Refresh    │  Refetch based on staleTime
└─────────────────┘
```

### Clock Widget Implementation

```typescript
// Key Features:
// 1. SSR-safe with mounted state
// 2. Real-time updates (1 second interval)
// 3. 12h/24h toggle with persistence
// 4. Animated time transitions
// 5. Theme-aware styling

export function ClockWidget({ config }: ClockWidgetProps) {
  const [time, setTime] = useState<Date | null>(null)
  const [mounted, setMounted] = useState(false)
  
  useEffect(() => {
    setMounted(true)
    setTime(new Date())
    const timer = setInterval(() => setTime(new Date()), 1000)
    return () => clearInterval(timer)
  }, [])
  
  // Prevent hydration mismatch
  if (!mounted || !time) {
    return <LoadingState />
  }
  
  return <AnimatedClockDisplay time={time} />
}
```

---

## 📊 State Management

### Zustand Store Structure

```typescript
interface DashboardState {
  // Design Mode
  isDesignMode: boolean
  toggleDesignMode: () => void
  
  // Layout Management
  layout: WidgetConfig[]
  setLayout: (layout: WidgetConfig[]) => void
  updateWidgetPosition: (id: string, position: Position) => void
  toggleWidgetVisibility: (id: string) => void
  
  // User Preferences
  preferences: {
    temperatureUnit: 'C' | 'F'
    timeFormat: '12h' | '24h'
    defaultLocation: { lat: number; lon: number } | null
  }
  
  // UI State
  activeWidget: string | null
  sidebarOpen: boolean
}
```

### Theme Context

```typescript
interface ThemeContextType {
  theme: 'light' | 'dark'
  toggleTheme: () => void
  setTheme: (theme: Theme) => void
}

// Features:
// - Persists to localStorage
// - Respects system preference on first load
// - Updates document.documentElement class
// - Triggers CSS variable changes
```

### Data Persistence

```
┌─────────────────────────────────────────────┐
│              PERSISTENCE LAYER               │
├─────────────────────────────────────────────┤
│                                             │
│  localStorage                               │
│  ├─ task-dash-storage (Zustand)            │
│  │   ├─ layout[]        (widget positions) │
│  │   └─ preferences{}   (user settings)    │
│  │                                          │
│  ├─ theme               (dark/light)        │
│  │                                          │
│  └─ task-dash-notes     (notes content)    │
│                                             │
└─────────────────────────────────────────────┘
```

---

## 🎨 Styling System

### Glassmorphism Implementation

```css
/* Widget Base Styles */
.widget {
  /* Semi-transparent background */
  background: rgba(255, 255, 255, 0.7);        /* Light mode */
  background: rgba(30, 41, 59, 0.6);           /* Dark mode */
  
  /* Frosted glass effect */
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  
  /* Subtle border */
  border: 1px solid rgba(255, 255, 255, 0.5);
  
  /* Soft shadow */
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
  
  /* Rounded corners */
  border-radius: 1rem;
}

/* Gradient shimmer border */
.widget::before {
  content: '';
  position: absolute;
  inset: 0;
  padding: 1px;
  background: linear-gradient(
    135deg,
    rgba(255, 255, 255, 0.4),
    rgba(255, 255, 255, 0.1)
  );
  mask: linear-gradient(#fff 0 0) content-box,
        linear-gradient(#fff 0 0);
  mask-composite: exclude;
}
```

### Animated Background

```css
.dashboard-bg {
  background: linear-gradient(135deg, 
    #667eea 0%, 
    #764ba2 25%, 
    #6B8DD6 50%, 
    #8E37D7 75%, 
    #667eea 100%
  );
  background-size: 400% 400%;
  animation: gradientShift 15s ease infinite;
}

@keyframes gradientShift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}
```

### Theme Variables

```css
:root {
  /* Light Mode */
  --glass-bg: rgba(255, 255, 255, 0.7);
  --glass-border: rgba(255, 255, 255, 0.5);
  --text-primary: #0f172a;
}

.dark {
  /* Dark Mode */
  --glass-bg: rgba(30, 41, 59, 0.6);
  --glass-border: rgba(71, 85, 105, 0.4);
  --text-primary: #f8fafc;
}
```

---

## 🔌 API Endpoints

### Tasks API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/tasks` | Get all tasks with ML priority scores |
| GET | `/api/tasks/{id}` | Get single task |
| POST | `/api/tasks` | Create new task |
| PUT | `/api/tasks/{id}` | Update task |
| DELETE | `/api/tasks/{id}` | Delete task |
| POST | `/api/tasks/{id}/complete` | Mark task complete |

### Devices API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/devices` | Get all network devices |
| GET | `/api/devices/health` | Get network health score |
| POST | `/api/devices/scan` | Trigger network scan |

### Weather API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/weather/current` | Get current weather |
| GET | `/api/weather/forecast` | Get 5-day forecast |

### Dashboard API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/dashboard` | Get aggregated dashboard data |
| GET | `/api/dashboard/productivity` | Get productivity stats |
| GET | `/api/dashboard/notifications` | Get ranked notifications |

---

## 🤖 Machine Learning Features

### 1. Priority Scorer

**Purpose**: Automatically calculate task priority scores

```python
class PriorityScorer:
    WEIGHTS = {
        'deadline': 0.35,    # Time urgency
        'keywords': 0.25,    # Keyword importance
        'history': 0.20,     # Historical patterns
        'dependencies': 0.20 # Blocking factor
    }
    
    URGENT_KEYWORDS = [
        'urgent', 'asap', 'critical', 'important',
        'deadline', 'emergency', 'priority'
    ]
```

### 2. Anomaly Detector

**Purpose**: Detect unusual patterns in productivity data

```python
class AnomalyDetector:
    def detect_anomalies(self, data: List[float]) -> List[bool]:
        """
        Uses Z-score method for anomaly detection.
        Points with |z-score| > 2.5 are flagged as anomalies.
        """
        z_scores = stats.zscore(data)
        return [abs(z) > 2.5 for z in z_scores]
```

### 3. Notification Ranker

**Purpose**: Rank notifications by relevance using NLP

```python
class NotificationRanker:
    def rank(self, notifications: List[Notification]) -> List[Notification]:
        """
        Scores based on:
        - Keyword presence (high-priority words)
        - Recency (newer = higher score)
        - Source importance (system > user)
        - Read status (unread = higher)
        """
```

### 4. Productivity Analyzer

**Purpose**: Analyze productivity patterns and generate insights

```python
class ProductivityAnalyzer:
    def analyze(self, activities: List[Activity]) -> ProductivityStats:
        """
        Generates:
        - Daily activity heatmap
        - Peak productivity hours
        - Task completion trends
        - Focus time analysis
        """
```

---

## 🚀 Installation

### Prerequisites

- Node.js 18+ 
- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional)

### Quick Start with Docker

```bash
# Clone the repository
git clone https://github.com/yourusername/task-dash.git
cd task-dash

# Start all services
docker-compose up -d

# Access the dashboard
open http://localhost:3000
```

### Manual Installation

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your database credentials

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload --port 8000
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Set environment variables
cp .env.example .env.local
# Edit .env.local with your API URL

# Start development server
npm run dev
```

---

## 🔧 Development

### Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

### Code Style

```bash
# Backend (Python)
black .
isort .
flake8

# Frontend (TypeScript)
npm run lint
npm run format
```

### Building for Production

```bash
# Frontend
cd frontend
npm run build

# Backend (Docker)
cd backend
docker build -t task-dash-backend .
```

---

## 📦 Deployment

### Docker Compose (Production)

```yaml
# docker-compose.yml
services:
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://backend:8000
      
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/taskdash
      - REDIS_URL=redis://redis:6379
    depends_on:
      - db
      - redis
      
  db:
    image: postgres:15
    volumes:
      - postgres_data:/var/lib/postgresql/data
      
  redis:
    image: redis:7-alpine
    
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | - |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379` |
| `SECRET_KEY` | JWT secret key | - |
| `WEATHER_API_KEY` | OpenWeatherMap API key | - |
| `NEXT_PUBLIC_API_URL` | Backend API URL | `http://localhost:8000` |

---

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- [Next.js](https://nextjs.org/) - React framework
- [FastAPI](https://fastapi.tiangolo.com/) - Python web framework
- [Tailwind CSS](https://tailwindcss.com/) - CSS framework
- [Framer Motion](https://www.framer.com/motion/) - Animation library
- [react-grid-layout](https://github.com/react-grid-layout/react-grid-layout) - Grid layout
- [Zustand](https://github.com/pmndrs/zustand) - State management
- [TanStack Query](https://tanstack.com/query) - Server state management

---

<p align="center">
  Built with ❤️ for productivity enthusiasts
</p>
