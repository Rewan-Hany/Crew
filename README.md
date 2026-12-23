# Crew

**Backend for a platform where a company creates, hires and manages AI employees.**

Crew is not a chatbot builder. A company owner describes the employee they need in plain Arabic, the description becomes a structured specification, that specification becomes a running agent, and from then on the employee has a state — pending, hired — a place in the activity log, and a row in the dashboard.

## What it does

1. The owner registers or signs in — JWT authentication, bcrypt-hashed passwords.
2. They describe the employee they want in natural language.
3. Gemini turns that description into structured JSON against a dedicated system prompt, and Pydantic validates it into an `EmployeeSpec`.
4. The employee is stored in PostgreSQL with the status `pending`.
5. Hiring builds and starts a LangGraph agent for that employee and moves it to `hired`.
6. Every create, hire, delete and status change is written to the activity log and summarised in dashboard statistics.

## Architecture

```
api/v1/        routing and auth dependency only — no business logic
services/      the real logic: employees, auth, activity, settings, stats
crud/          direct queries, no business rules
models/        SQLAlchemy ORM: User, Employee, ActivityLog, UserSettings
schemas/       Pydantic request/response and EmployeeSpec
agents/        LangGraph: create / hire / run an employee agent
prompts/       the system prompt that turns a description into a spec
config/        settings from .env through pydantic-settings
utils/         logging, custom exceptions, error handlers, security
```

The separation is deliberate: `services/` never imports FastAPI and raises `CrewException` instead of HTTP errors, so the same code can be called from a worker or a scheduler without changes, and `utils/error_handlers.py` is the single place that turns an exception into a response.

## Stack

Python 3.12 · FastAPI · SQLAlchemy · PostgreSQL · Pydantic · Google Gemini · LangGraph · JWT · bcrypt

## Run it

```bash
cd backend
python3.12 -m venv venv && source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # fill DATABASE_URL, JWT_SECRET_KEY, GEMINI_API_KEY
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Tables are created on first start through `Base.metadata.create_all`, which suits development; for production, use Alembic migrations. There are no fallback values for `DATABASE_URL` or `JWT_SECRET_KEY` in the code — the app reads them from `.env` only.

## Team and credits

Graduation project for an LLM engineering program.

Original repository: [merhanmedhat2006-max/crew](https://github.com/merhanmedhat2006-max/crew). This is a fork, kept so the project sits on my profile with its history intact.

## License

No license file yet. The code is published for viewing; copyright belongs to the team. If you want to reuse it, ask first.
