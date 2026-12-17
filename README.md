# PathVeda AI — Intelligent Career Guidance & Skill-Gap Engine (Python + FastAPI + React)

**PathVeda AI** ("Path" + "Veda" — Knowledge of Career Paths) is a full-stack AI Career Guidance and Recommendation System built with **Python (FastAPI, SQLAlchemy, Scikit-learn)** and **React 18 (Vite, Tailwind CSS, Recharts)**.

## Tech Stack
- **Backend**: Python 3.12, FastAPI, Uvicorn, SQLAlchemy ORM (SQLite default / MySQL ready), Pydantic v2, PyJWT, bcrypt
- **Machine Learning & NLP**: `scikit-learn` (`TfidfVectorizer` + `cosine_similarity`), weighted skill-proficiency scoring, `pypdf` & `python-docx` resume ATS parser
- **Frontend**: React 18, Vite, Tailwind CSS, Recharts, Lucide Icons, Axios

## Hybrid ML Formula
$$\text{Match Score} = 0.48(\text{Skill Fit}) + 0.22(\text{Interest Alignment}) + 0.20(\text{Scikit-Learn TF-IDF Cosine}) + 0.10(\text{Academic Profile})$$

## Quick Start (Single Command Production Mode)
```bash
cd backend
uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Open `http://127.0.0.1:8000` for the React UI and `http://127.0.0.1:8000/docs` for interactive FastAPI Swagger documentation.

## Demo Accounts
- **Student**: `rishi@lnct.ac.in` / `Student@123`
- **Admin**: `admin@lnct.ac.in` / `Admin@123`
