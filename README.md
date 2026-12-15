# DSir — Learn. Practice. Master.

AI-powered adaptive learning platform for CBSE Commerce students.

## Overview

DSir is a comprehensive academic learning environment that combines:
- **Structured Curriculum** - Official CBSE syllabus with progress tracking
- **Interactive Lessons** - Progressive teaching with knowledge checks
- **Adaptive Practice** - Question bank with instant feedback
- **Examination Engine** - Timed mock exams with detailed analysis
- **Mistake Notebook** - Intelligent error tracking and remediation
- **Spaced Revision** - FSRS-based scheduling for long-term retention
- **AI Tutor** - Contextual tutoring with multiple modes
- **Study Planner** - Examination-aware scheduling

## Tech Stack

### Frontend
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **UI Components**: Radix UI + shadcn/ui patterns
- **State**: TanStack Query + Zustand
- **Forms**: React Hook Form + Zod

### Backend
- **Framework**: FastAPI
- **Language**: Python 3.12
- **Database**: PostgreSQL 16 + Prisma ORM
- **Cache**: Redis 7
- **Auth**: JWT (HS256)
- **AI**: Multi-provider (OpenAI, Anthropic, Google)

## Getting Started

### Prerequisites
- Docker & Docker Compose
- Node.js 20+ (for local development)
- Python 3.12+ (for local development)

### Quick Start with Docker

```bash
# Clone the repository
cd dsir

# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# Start all services
docker-compose up -d

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/api/v1/docs
```

### Local Development

#### Backend
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Set up database
cp .env.example .env
# Edit .env with your database URL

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

# Set up environment
cp .env.example .env.local

# Start development server
npm run dev
```

## Project Structure

```
dsir/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/   # API endpoints
│   │   ├── core/               # Configuration
│   │   ├── models/             # Database models
│   │   ├── schemas/            # Pydantic schemas
│   │   └── services/           # Business logic
│   ├── prisma/
│   │   └── schema.prisma       # Database schema
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/                # Next.js App Router pages
│   │   ├── components/         # React components
│   │   ├── lib/                # Utilities
│   │   ├── hooks/              # Custom hooks
│   │   ├── types/              # TypeScript types
│   │   └── styles/             # Global styles
│   └── package.json
└── docker-compose.yml
```

## Key Features

### Curriculum Management
- Hierarchical curriculum (Subject → Unit → Chapter → Topic → Skill)
- Official CBSE syllabus mapping
- Progress tracking at every level
- Prerequisite dependencies

### Learning Experience
- Progressive lesson blocks (objectives → examples → practice → mastery)
- Interactive accounting worksheets
- Graphing tools for Economics
- Code editor for Computer Science
- Contextual AI tutor per lesson

### Practice & Assessment
- 18+ question types (MCQ, numerical, journal entry, code, etc.)
- Difficulty-adaptive question selection
- Deterministic grading for numerical/accounting
- Rubric-based evaluation for written answers
- Timed examination environment

### Intelligence Layer
- Mistake categorization (9 categories)
- FSRS spaced repetition
- Mastery tracking (7 levels)
- Weak topic detection
- AI-driven remediation paths

## API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/api/v1/docs
- ReDoc: http://localhost:8000/api/v1/redoc

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## License

MIT License - see LICENSE file for details.