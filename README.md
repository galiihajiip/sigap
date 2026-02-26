# simulasi-sigap

Single-origin setup: FastAPI now serves both API and the built React frontend.

## Run (merged frontend + backend)

1. Build frontend:
   - `cd sigap-frontend`
   - `npm install`
   - `npm run build`
2. Start backend (from `backend`):
   - `python -m venv .venv`
   - `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`
   - `.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000`

App URL: `http://127.0.0.1:8000`  
API example: `http://127.0.0.1:8000/traffic/realtime`
