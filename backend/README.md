# Campus Trace backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The SQLite database is created automatically as `backend/campus_trace.db`. Copy `.env.example` to `.env` and set a strong session secret before sharing the app. The backend exposes `/docs` for the local OpenAPI reference.
