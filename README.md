# PrismPrep AI Interview Platform

PrismPrep is a full-stack AI-powered interview preparation platform with a cinematic dark SaaS UI, FastAPI REST backend, MongoDB persistence, JWT authentication, resume parsing, Gemini AI integration, analytics, and practice history.

## Stack

- Frontend: React, Vite, Tailwind CSS, Framer Motion, Recharts
- Backend: FastAPI, Motor, MongoDB, JWT, LaTeX PDF generation
- AI: Gemini API with local fallback responses
- Deployment: Dockerfiles and environment examples included

## Project Structure

```text
backend/
  app/
    api/routes/        REST route modules
    core/              config, db, security
    models/            Mongo helpers
    schemas/           Pydantic contracts
    services/          Gemini and resume parsing services
    main.py            FastAPI entrypoint
frontend/
  src/
    api/               API client
    components/        Reusable UI pieces
    context/           Auth and theme state
    data/              Static landing/demo data
    layouts/           App shell
    pages/             Route screens
    styles/            Tailwind styles
```

## Backend Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

Set `MONGODB_URI`, `JWT_SECRET`, and optionally `GEMINI_API_KEY` in `backend/.env`.

### ATS Resume Rebuild System

The resume module now follows a structured rebuild pipeline:

```text
Upload PDF/DOCX
  -> extract readable text
  -> parse structured resume JSON
  -> extract JD/role/company keywords
  -> score ATS evidence with weighted rubric
  -> rewrite truthful bullets and suggestions
  -> render Jake Resume LaTeX template
  -> compile/download PDF
```

Stored resume documents include `parsed_resume`, `optimized_resume_json`, `job_profile`, `job_match`, `resume_diff`, `resume_versions`, `latex_source`, and `ats_report`.

Required backend packages are listed in `backend/requirements.txt`: `PyMuPDF`, `PyPDF2`, `python-docx`, and `reportlab`. Docker also installs:

- `texlive-latex-base`
- `texlive-latex-extra`
- `texlive-fonts-recommended`
- `lmodern`

If `pdflatex` is unavailable locally, the app falls back to a ReportLab PDF so downloads still work. Production Docker builds use LaTeX for the Jake Resume template path.

## Frontend Setup

```bash
cd frontend
corepack enable
corepack pnpm install
corepack pnpm dev
```

The frontend expects `VITE_API_URL=http://localhost:8000/api`.

## API Highlights

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/resumes/upload`
- `GET /api/resumes/latest`
- `POST /api/interviews/questions`
- `POST /api/interviews/evaluate`
- `GET /api/interviews/history`
- `GET /api/analytics/summary`
- `GET /api/profile`
- `PUT /api/profile`

## Deployment Notes

- Backend Dockerfile exposes port `8000` and installs LaTeX tooling for Jake-template PDF compilation.
- Frontend Dockerfile builds Vite assets and serves with Nginx.
- Configure CORS via `BACKEND_CORS_ORIGINS`.
- Use managed MongoDB such as MongoDB Atlas for production.
