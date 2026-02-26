FROM python:3.11-slim

WORKDIR /app

# Copy backend only
COPY backend ./backend

RUN pip install --no-cache-dir -r backend/requirements.txt

EXPOSE 7860

CMD ["uvicorn", "main:app", "--app-dir", "backend", "--host", "0.0.0.0", "--port", "7860"]
