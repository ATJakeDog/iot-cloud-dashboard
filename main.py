"""
main.py
FastAPI app that:
- starts MQTT subscriber (to public Mosquitto broker by default)
- provides REST API to fetch latest telemetry
- serves a simple dashboard (templates/index.html)
"""

import os
import json
import time
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn

from mqtt_client import start_mqtt_client, storage

app = FastAPI(title="IoT Telemetry Bridge")

# Templates folder
templates = Jinja2Templates(directory="templates")

# Mount static if needed (not strictly necessary here)
# app.mount("/static", StaticFiles(directory="static"), name="static")

MQTT_BROKER = os.getenv("MQTT_BROKER", "test.mosquitto.org")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPICS = [("iot/device/+/telemetry", 0)]

mqtt_client = None

@app.on_event("startup")
def startup_event():
    global mqtt_client
    # start mqtt subscriber
    mqtt_client = start_mqtt_client(broker=MQTT_BROKER, port=MQTT_PORT, topics=MQTT_TOPICS, client_id="render-fastapi-subscriber")
    print("[app] startup complete")

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """
    Serves dashboard page (pulls /api/latest via JS)
    """
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/latest")
async def api_latest(limit: int = 100):
    """
    Returns last 'limit' messages from MQTT (default 100).
    Each record: {topic, payload, qos, timestamp}
    """
    latest = storage.get_latest(limit)
    # convert timestamps to readable form if desired
    for r in latest:
        r["timestamp_iso"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(r["timestamp"]))
    return JSONResponse({"count": len(latest), "messages": latest})

@app.get("/api/health")
async def health():
    return JSONResponse({"status": "ok", "mqtt_broker": MQTT_BROKER})

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)