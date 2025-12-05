"""
sensor_simulator.py
Simple Python simulator that publishes random telemetry JSON to an MQTT broker.
Usage:
  python sensor_simulator.py --device-id dev01 --broker test.mosquitto.org

This simulates temperature and humidity.
"""
import time
import json
import argparse
import random
import uuid
import paho.mqtt.client as mqtt

def run(device_id: str, broker: str, port: int, interval: float):
    client = mqtt.Client(client_id=f"simulator-{device_id}-{uuid.uuid4().hex[:6]}")
    client.connect(broker, port, keepalive=60)
    client.loop_start()
    topic = f"iot/device/{device_id}/telemetry"
    print(f"[simulator] publishing to {broker}:{port} topic {topic}")
    try:
        while True:
            payload = {
                "device_id": device_id,
                "temperature": round(random.uniform(20.0, 30.0), 2),
                "humidity": round(random.uniform(30.0, 70.0), 2),
                "battery": round(random.uniform(3.3, 4.2), 2),
                "ts": int(time.time())
            }
            client.publish(topic, json.dumps(payload), qos=0)
            print("[simulator] published", payload)
            time.sleep(interval)
    except KeyboardInterrupt:
        print("stopping simulator")
    finally:
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--device-id", default="dev01")
    parser.add_argument("--broker", default="test.mosquitto.org")
    parser.add_argument("--port", type=int, default=1883)
    parser.add_argument("--interval", type=float, default=2.0)
    args = parser.parse_args()
    run(args.device_id, args.broker, args.port, args.interval)