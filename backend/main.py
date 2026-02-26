from datetime import datetime
import random
import threading
import time
from pathlib import Path


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import pandas as pd


current_data = {
    "timestamp": None,
    "toll_km": "KM10",
    "vehicle_volume": 0,
    "avg_speed_kmh": 0,
    "congestion_level": "LOW",
    "congestion_risk_pct": 0,
    "weather": "Unknown"
}

data_lock = threading.Lock()

app = FastAPI(title="SIGAP.AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # untuk dev & hackathon
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



def update_realtime_data():
    global current_data
    while True:
        vehicle_volume = random.randint(400, 800)
        avg_speed = random.randint(15, 45)
        risk = min(100, int(vehicle_volume / 8))

        with data_lock:
            current_data = {
                "timestamp": datetime.now().isoformat(),
                "toll_km": "KM10",
                "vehicle_volume": vehicle_volume,
                "avg_speed_kmh": avg_speed,
                "congestion_level": "HIGH" if risk > 70 else "MEDIUM",
                "congestion_risk_pct": risk,
                "weather": "Rain"
            }

        time.sleep(5)

@app.on_event("startup")
def start_updater():
    threading.Thread(target=update_realtime_data, daemon=True).start()


@app.get("/traffic/realtime")
def get_realtime():
    with data_lock:
        return {
            "status": "success",
            "data": [current_data]
        }

@app.get("/traffic/prediction")
def get_prediction():
    df = pd.read_csv("data/traffic_prediction.csv")
    return df.to_dict(orient="records")

@app.get("/ai/recommendation")
def get_recommendation():
    df = pd.read_csv("data/ai_recommendation.csv")
    return df.to_dict(orient="records")

@app.post("/operator/approve")
def approve_action():
    return {
        "status": "APPROVED",
        "message": "Flush Strategy Applied"
    }


@app.get("/api/traffic/live")
def get_live_traffic():
    with data_lock:
        data = dict(current_data)

    volume = int(data.get("vehicle_volume") or 0)
    speed = int(data.get("avg_speed_kmh") or 0)
    risk_pct = int(data.get("congestion_risk_pct") or 0)

    # Simple derived fields for the new frontend
    status = "DANGER" if risk_pct >= 70 else "WARNING" if risk_pct >= 50 else "NORMAL"
    predicted_volume = min(1000, volume + random.randint(40, 160))
    recommended_action = "Increase green duration for mainline flow." if status != "NORMAL" else "Maintain current signal timings."

    return {
        "status": status,
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "current_conditions": {
            "volume": volume,
            "speed_kmh": speed,
        },
        "prediction_15_mins": {
            "predicted_volume": predicted_volume,
            "risk_level": min(100, risk_pct),
            "recommended_action": recommended_action,
        },
        "queue_length": max(0, int(volume * 0.08)),
        "wait_time_mins": max(1, int((100 - min(speed, 100)) / 6)),
        "weather": {
            "temp": random.randint(25, 33),
            "condition": data.get("weather") or "Clear",
        },
        "avg_speed_kmh": speed,
        "accidents": 0,
        "system_confidence": min(99, 80 + int(risk_pct / 5)),
        "peak_forecast": (datetime.now().replace(minute=0, second=0) + pd.Timedelta(hours=1)).strftime("%H:%M"),
        "current_green_duration": 45,
        "recommended_green_duration": 65 if status != "NORMAL" else 45,
    }


@app.post("/api/action/apply")
def apply_action(payload: dict):
    return {
        "status": "OK",
        "message": "Action applied",
        "applied_action": payload.get("action") if isinstance(payload, dict) else None,
    }


# Serve the frontend build from the same FastAPI app (single merged app).
frontend_dist = Path(__file__).resolve().parent.parent / "sigap-frontend" / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")
