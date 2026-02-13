<div align="center">

# Task-Dash 🚀

### A Modern Personal OS Dashboard

[![Next.js](https://img.shields.io/badge/Next.js-14.1.0-black?style=for-the-badge&logo=next.js)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-009688?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0-blue?style=for-the-badge&logo=typescript)](https://www.typescriptlang.org/)
[![Python](https://img.shields.io/badge/Python-3.11-yellow?style=for-the-badge&logo=python)](https://python.org/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

A feature-rich, productivity-oriented dashboard combining Python data science backend with modern Next.js frontend. Built with a **Bento Box Grid Layout** featuring glassmorphism aesthetics, draggable/resizable widgets, and dark/light theme support.

[Features](#-features) • [Quick Start](#-quick-start) • [Documentation](DOCUMENTATION.md) • [License](LICENSE)

</div>

---

## ✨ Features

### 🎯 Smart Task Management
- **Priority Scoring Algorithm**: NLP-based keyword extraction with weighted scoring
  - Deadline urgency (35%)
  - Keyword analysis (25%) - "urgent", "critical", "deadline", etc.
  - Historical patterns (20%)
  - Task dependencies (20%)
- Subtask tracking with progress visualization
- Tag-based organization

### 🖥️ Network Health Monitoring
- Real-time device status tracking
- **Anomaly Detection**: Z-score based statistical analysis for ping latency
- Visual health indicators with historical trends

### 📊 Productivity Analytics
- GitHub-style contribution heatmap
- Most productive hours/days identification
- Task completion statistics
- Weather-productivity correlation analysis

### 🔔 Smart Notifications
- Relevance-ranked notification feed
- Multiple notification types (info, warning, error, success)
- Read/unread management

### 🌤️ Weather Integration
- Current conditions with OpenWeatherMap API
- 5-day forecast
- Productivity insights based on weather

### 📅 Additional Widgets
- **Calendar**: Monthly view with events
- **Clock**: Analog + digital display with 12/24h toggle
- **Notes**: Quick notes with color coding and pinning

## 🏗️ Architecture

```
task-dash/
├── backend/                  # FastAPI Python Backend
│   ├── app/
│   │   ├── api/             # REST API endpoints
│   │   ├── core/            # Configuration
│   │   ├── db/              # Database & Redis
│   │   ├── ml/              # ML/Data Science modules
│   │   │   ├── priority_scorer.py     # NLP priority algorithm
│   │   │   ├── anomaly_detector.py    # Statistical anomaly detection
│   │   │   ├── notification_ranker.py # Relevance ranking
│   │   │   └── productivity_analyzer.py # Heatmap generation
│   │   └── models/          # SQLAlchemy & Pydantic schemas
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                 # Next.js React Frontend
│   ├── src/
│   │   ├── app/             # Next.js App Router
│   │   ├── components/
│   │   │   ├── dashboard/   # Grid system, Widget wrapper
│   │   │   ├── layout/      # Header, navigation
│   │   │   └── widgets/     # All widget components
│   │   ├── lib/             # API client, utilities
│   │   ├── stores/          # Zustand state management
│   │   └── types/           # TypeScript definitions
│   ├── Dockerfile
│   └── package.json
├── nginx/                    # Reverse proxy config
├── docker-compose.yml        # Container orchestration
└── .env.example             # Environment template
```

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern async Python web framework
- **SQLAlchemy** (async) - ORM with PostgreSQL
- **Redis** - Caching layer
- **Pydantic v2** - Data validation
- **NumPy/Pandas/SciPy** - Data science operations
- **scikit-learn** - ML utilities

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Utility-first styling
- **Framer Motion** - Animations
- **react-grid-layout** - Drag & resize grid
- **Zustand** - State management
- **TanStack Query** - Server state management
- **Recharts** - Data visualization

### Infrastructure
- **Docker & Docker Compose** - Containerization
- **PostgreSQL** - Primary database
- **Redis** - Caching & sessions
- **Nginx** - Reverse proxy (production)

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 20+ (for local development)
- Python 3.11+ (for local development)

### Using Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone https://github.com/amritsingh190202/task.dash.git
   cd task.dash
   ```

2. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your settings (especially WEATHER_API_KEY)
   ```

3. **Start all services**
   ```bash
   docker-compose up -d
   ```

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Local Development

#### Backend
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql+asyncpg://user:pass@localhost:5432/taskdash"
export REDIS_URL="redis://localhost:6379/0"

# Run development server
uvicorn app.main:app --reload --port 8000
```

#### Frontend
```bash
cd frontend

# Install dependencies
npm install

# Set environment variables
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Run development server
npm run dev
```

## 📡 API Endpoints

### Tasks
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/tasks` | List all tasks |
| POST | `/tasks` | Create new task |
| GET | `/tasks/{id}` | Get task details |
| PUT | `/tasks/{id}` | Update task |
| DELETE | `/tasks/{id}` | Delete task |
| PATCH | `/tasks/{id}/priority` | Recalculate priority |

### Devices
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/devices` | List all devices |
| POST | `/devices` | Add new device |
| POST | `/devices/{id}/ping` | Run ping check |
| GET | `/devices/anomalies` | Get detected anomalies |

### Weather & Productivity
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/weather/current` | Current weather |
| GET | `/weather/forecast` | 5-day forecast |
| GET | `/weather/productivity/stats` | Productivity statistics |
| GET | `/weather/productivity/heatmap` | Contribution heatmap |

### Dashboard
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/dashboard/layout` | Get widget layout |
| PUT | `/dashboard/layout` | Save widget layout |
| GET | `/dashboard/notifications` | Get notifications |

## 🎨 Design Mode

Toggle **Design Mode** in the header to:
- **Drag** widgets to rearrange
- **Resize** widgets from corners
- **Show/Hide** widgets from the palette

Layout is automatically saved and persisted.

## 🧠 ML/DS Features

### Priority Scoring Algorithm
```python
score = (
    deadline_weight * deadline_score +      # 35%
    keyword_weight * keyword_score +        # 25%
    history_weight * history_score +        # 20%
    dependency_weight * dependency_score    # 20%
)
```

### Anomaly Detection
Uses Z-score based detection:
```python
z_score = |value - mean| / std_deviation
is_anomaly = z_score > threshold (default: 2.5)
```

## 📝 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | - |
| `REDIS_URL` | Redis connection string | - |
| `SECRET_KEY` | JWT signing key | - |
| `WEATHER_API_KEY` | OpenWeatherMap API key | - |
| `DEFAULT_CITY` | Default weather location | New York |
| `DEBUG` | Enable debug mode | false |
| `CORS_ORIGINS` | Allowed CORS origins | localhost |

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Built with ❤️ by [Amrit Singh](https://github.com/amritsingh190202)**

⭐ Star this repo if you find it helpful!

</div>
