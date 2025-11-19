import os
import sys
import paho.mqtt.client as mqtt
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass
MQTT_HOST = os.getenv("MOSQ_HOST", "localhost")  # host del broker
MQTT_PORT = int(os.getenv("MOSQ_PORT", "1883"))
MQTT_USER = os.getenv("MOSQ_USER", "usuario")
MQTT_PASS = os.getenv("MOSQ_PASS", "clave")
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "sensores")


def on_connect(client, userdata, flags, rc, properties=None):
    # rc == 0 -> conexión OK
    print(f"[MQTT] Conectado a {MQTT_HOST}:{MQTT_PORT} rc={rc}")
    if rc == 0:
        print(f"[MQTT] Suscribiendo a topic: {MQTT_TOPIC}")
        client.subscribe(MQTT_TOPIC)
    else:
        # códigos típicos: 4 = bad username/password, 5 = not authorized, etc.
        print(f"[MQTT] Error de conexión (rc={rc}), revisa usuario/clave/host/puerto")


def on_disconnect(client, userdata, rc, properties=None):
    print(f"[MQTT] Desconectado rc={rc}")
    if rc != 0:
        print("[MQTT] Desconexión inesperada (¿puente/broker caído?)")


def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode("utf-8", errors="replace")
    except Exception as e:
        print(f"[MQTT] Error decodificando payload: {e}")
        payload = repr(msg.payload)
    print(f"[MSG] topic={msg.topic} -> {payload[:500]}")


def main():
    print(f"[CFG] MQTT_HOST={MQTT_HOST} MQTT_PORT={MQTT_PORT} MQTT_TOPIC={MQTT_TOPIC}")

    c = mqtt.Client(client_id="duma-sub-debug", protocol=mqtt.MQTTv311)
    c.username_pw_set(MQTT_USER, MQTT_PASS)

    c.on_connect = on_connect
    c.on_disconnect = on_disconnect
    c.on_message = on_message

    try:
        c.connect(MQTT_HOST, MQTT_PORT, keepalive=30)
    except Exception as e:
        print(f"[ERROR] No se pudo conectar a MQTT {MQTT_HOST}:{MQTT_PORT} -> {e}")
        sys.exit(1)

    # Bucle de red. loop_forever bloquea y reconecta automáticamente.
    c.loop_forever()


if __name__ == "__main__":
    main()
