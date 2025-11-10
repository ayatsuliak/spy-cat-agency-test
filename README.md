# 🐾 Spy Cat Agency - FastAPI Project

## 🚀 Overview
CRUD API for managing spy cats, missions, and targets.

## 🧠 Tech Stack
- FastAPI
- SQLAlchemy / SQLModel
- SQLite (local)
- TheCatAPI for breed validation

## Setup Instructions
`python -m venv .venv`

`source .venv/bin/activate`      # Linux/Mac

`.venv\Scripts\activate`   # Windows

`pip install -r requirements.txt`

## Run
`uvicorn app.main:app --reload`

Open http://127.0.0.1:8000/docs for Swagger UI.

## Endpoints (short)
- POST /cats/ -> create cat (validates breed via TheCatAPI)
- GET /cats/ -> list cats
- GET /cats/{id} -> get cat
- PATCH /cats/{id} -> update salary
- DELETE /cats/{id} -> delete cat (forbidden if assigned to mission)

- POST /missions/ -> create mission with targets (1..3 targets)
- GET /missions/ -> list missions
- GET /missions/{id}
- DELETE /missions/{id} -> forbidden if assigned to cat
- POST /missions/{id}/assign -> assign cat to mission

- PATCH /targets/{id}/notes -> update target notes (forbidden if target or mission completed)
- POST /targets/{id}/complete -> mark target as completed (if all targets completed -> mission.completed=true)

## Postman
Import `postman_collection.json` included in repository.

## Notes
- Breed validation uses TheCatAPI: https://api.thecatapi.com/v1/breeds
  - In production cache breed list rather than fetching every request.
- DB: sqlite `spycat.db` in project root.

