# Lead Analysis

Localhost demo for the FDE Capstone Lead Analysis application.

## Requirements

- Node.js 24
- Python 3.13

## Backend

```bash
cd backend
py -3.13 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## Frontend

```bash
cd frontend
npm ci
npm start
```

Open `http://localhost:4200`.

## Tests

```bash
cd backend
ruff check .
pytest

cd ../frontend
npm run lint
npm test
npm run build
```
