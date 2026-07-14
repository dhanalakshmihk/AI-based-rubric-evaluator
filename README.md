# Intelligent Rubrics-Based Evaluator

A full-stack AI-powered tool that evaluates algorithm pseudocode and flowchart images against customizable, weighted rubrics — including category-specific rubrics for sorting, recursive/DP, and graph algorithms.

## Features
- Parses both **pseudocode/text files** and **flowchart images** (OpenCV shape detection + Tesseract OCR)
- Evaluates submissions using an LLM (Groq's Llama 3.3 70B) against structured, weighted rubrics
- Category-specific rubrics: General, Sorting Algorithms, Recursive/DP, Graph Algorithms
- React frontend with live results dashboard (score breakdown, justifications, strengths/improvements)

## Tech Stack
**Backend:** Python, FastAPI, OpenCV, Tesseract OCR, Pydantic, Groq API
**Frontend:** React, Vite

## Architecture
```
Parser (text/image) → Rubric Schema → LLM Evaluation Engine → FastAPI API → React UI
```

## Setup

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
```
Create a `.env` file with:
```
GROQ_API_KEY=your_key_here
```
Run:
```bash
python -m uvicorn main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Known Limitations
- Flowchart parsing assumes top-to-bottom layout (no arrow/connector tracing yet)
- Supports 3 flowchart shape types (rectangle, diamond, oval)
- LLM evaluation, while generally strong, can occasionally make incorrect claims about specific algorithmic properties (e.g., stability) — verified during testing
- Tested primarily on clean, digitally-created flowcharts; hand-drawn/photographed images not yet validated

## Future Work
- Arrow-based flow tracing for non-linear flowcharts (branches, loops)
- Additional shape types (parallelogram, hexagon)
- Auto-detection of algorithm category to pre-select the matching rubric
