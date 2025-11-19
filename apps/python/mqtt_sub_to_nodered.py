import json, time
import paho.mqtt.client as mqtt
from paho.mqtt.client import CallbackAPIVersion
from duma.generator import generate_duma  

# --- Configuración fija (según tu .env) ---
MOSQ_HOST  = "127.0.0.1"  
MOSQ_PORT  = 1883
MOSQ_USER  = "alek"
MOSQ_PASS  = "123" 
MQTT_TOPIC = "sensores"
INTERVAL_S = 1.0
# ------------------------------------------

def on_connect(client, userdata, flags, reason_code, properties=None):
    if getattr(reason_code, "value", reason_code) == 0:
        print(f"[MQTT] Conectado → publicar en '{MQTT_TOPIC}'")
    else:
        print(f"[MQTT] CONNACK error: {reason_code}")

def main():
    client = mqtt.Client(
        client_id="duma_pub",
        protocol=mqtt.MQTTv311,
        callback_api_version=CallbackAPIVersion.VERSION2,
    )
    client.username_pw_set(MOSQ_USER, MOSQ_PASS)
    client.on_connect = on_connect
    client.connect(MOSQ_HOST, MOSQ_PORT, keepalive=60)
    client.loop_start()

    try:
        while True:
            payload = generate_duma()  # dict con te/hr/pa/.../h10
            msg = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
            info = client.publish(MQTT_TOPIC, msg, qos=0, retain=False)
            # info.wait_for_publish()  # opcional
            print(f"[PUB] {MQTT_TOPIC} -> {msg}")
            time.sleep(INTERVAL_S)
    except KeyboardInterrupt:
        pass
    finally:
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    main()
