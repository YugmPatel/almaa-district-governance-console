# Backend

FastAPI, SQLAlchemy, and SQLite service for the district governance prototype.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload --port 8001
```

Run tests with `python -m pytest`. Interactive API documentation is available at
`http://localhost:8001/docs`.
