"""
mqtt_client.py
MQTT subscriber that connects to a Mosquitto broker and stores recent messages in memory.
Used by the FastAPI app (main.py).
"""
import threading
import json
import time
from collections import deque
from typing import Deque, Dict, Any
import paho.mqtt.client as mqtt

# Configuration (can be overridden via environment variables in main.py)
DEFAULT_BROKER = "test.mosquitto.org"
DEFAULT_PORT = 1883
DEFAULT_TOPICS = [("iot/device/+/telemetry", 0)]  # subscribe to device telemetry topics

class MQTTStorage:
    def __init__(self, maxlen: int = 1000):
        self.lock = threading.Lock()
        self.messages: Deque[Dict[str, Any]] = deque(maxlen=maxlen)

    def add(self, msg: Dict[str, Any]):
        with self.lock:
            self.messages.append(msg)

    def get_latest(self, limit: int = 100):
        with self.lock:
            return list(self.messages)[-limit:]

storage = MQTTStorage(maxlen=2000)

def _on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("[mqtt] Connected to broker")
        for topic, qos in userdata.get("topics", DEFAULT_TOPICS):
            client.subscribe(topic, qos)
            print(f"[mqtt] Subscribed to {topic}")
    else:
        print(f"[mqtt] Connect failed with rc={rc}")

def _on_message(client, userdata, msg):
    topic = msg.topic
    payload = msg.payload.decode('utf-8', errors='ignore')
    try:
        data = json.loads(payload)
    except Exception:
        # payload might be plain number/string -> wrap it
        data = {"value": payload}
    record = {
        "topic": topic,
        "payload": data,
        "qos": msg.qos,
        "timestamp": time.time(),
    }
    storage.add(record)
    # for debugging
    # print("[mqtt] message", record)

def start_mqtt_client(broker: str = DEFAULT_BROKER, port: int = DEFAULT_PORT, topics=DEFAULT_TOPICS, client_id: str = None):
    """
    Starts MQTT client in a separate thread and returns the client instance.
    """
    userdata = {"topics": topics}
    client = mqtt.Client(client_id=client_id, userdata=userdata)
    client.on_connect = _on_connect
    client.on_message = _on_message

    # connect (blocking)
    client.connect(broker, port, keepalive=60)

    # run loop in background thread
    thread = threading.Thread(target=client.loop_forever, daemon=True)
    thread.start()
    print(f"[mqtt] loop started in background thread (broker={broker}:{port})")
    return client