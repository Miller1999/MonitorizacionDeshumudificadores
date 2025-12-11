import json
from flask import Flask, request, jsonify, send_from_directory
from datetime import datetime
import paho.mqtt.client as mqtt
import database as db
from control_logic import ControlLogic, get_historial_acciones
import os

# ============================================================
# Config Flask
# ============================================================

app = Flask(
    __name__,
    static_folder="../prueba-front",
    static_url_path=""
)

# Cargar último estado
lecturas_en_vivo = {}

# ============================================================
# MQTT CONFIG
# ============================================================

MQTT_BROKER = "localhost"
MQTT_PORT = 1883

mqtt_client = mqtt.Client(client_id="backend_plantas", clean_session=False)
control_logic = ControlLogic(mqtt_client)


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("MQTT OK")
        client.subscribe("planta/+/telemetria", qos=1)
    else:
        print("MQTT ERROR:", rc)


def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        partes = msg.topic.split("/")
        planta_id = int(partes[1])

        temp = payload.get("temp")
        hum = payload.get("hum")
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        lecturas_en_vivo[planta_id] = {
            "temp": temp,
            "hum": hum,
            "ts": ts
        }

        db.insert_medicion(planta_id, temp, hum, ts)
        control_logic.evaluar_y_controlar(planta_id, temp, hum)

        print(f"[MQTT] P{planta_id}: {temp}C {hum}%")

    except Exception as e:
        print("ERROR MQTT:", e)


mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

try:
    mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
    mqtt_client.loop_start()
except Exception as e:
    print("NO MQTT:", e)

# ============================================================
# SERVIR FRONTEND
# ============================================================

@app.route("/")
def index():
    return send_from_directory("../prueba-front", "index.html")


@app.route("/<path:path>")
def static_files(path):
    return send_from_directory("../prueba-front", path)

# ============================================================
# API REST
# ============================================================

@app.route("/plantas", methods=["GET"])
def get_plantas():
    return jsonify(db.get_plantas())


@app.route("/planta/<int:pid>", methods=["GET"])
def get_planta(pid):
    plantas = db.get_plantas()
    for p in plantas:
        if p["id"] == pid:
            return jsonify(p)
    return jsonify({"error": "no encontrada"}), 404


@app.route("/planta/<int:pid>/live", methods=["GET"])
def get_live(pid):
    if pid in lecturas_en_vivo:
        return jsonify(lecturas_en_vivo[pid])

    ultima = db.get_ultima_medicion(pid)
    if ultima:
        return jsonify(ultima)

    return jsonify({"error": "sin datos"}), 404


@app.route("/planta/<int:pid>/historico", methods=["GET"])
def get_historico(pid):
    limit = int(request.args.get("limit", 100))
    dias = request.args.get("dias", None)
    dias = int(dias) if dias else None

    data = db.get_mediciones(pid, limit=limit, dias=dias)
    data.reverse()
    return jsonify(data)


@app.route("/planta/<int:pid>/stats", methods=["GET"])
def get_stats(pid):
    dias = int(request.args.get("dias", 7))
    stats = db.get_estadisticas(pid, dias=dias)

    if not stats or stats["total_mediciones"] == 0:
        return jsonify({"error": "sin datos"}), 404

    return jsonify({
        "planta_id": pid,
        "dias": dias,
        "total_mediciones": stats["total_mediciones"],
        "temperatura": {
            "promedio": round(stats["temp_promedio"], 2),
            "minima": round(stats["temp_minima"], 2),
            "maxima": round(stats["temp_maxima"], 2)
        },
        "humedad": {
            "promedio": round(stats["hum_promedio"], 2),
            "minima": round(stats["hum_minima"], 2),
            "maxima": round(stats["hum_maxima"], 2)
        }
    })


@app.route("/planta/<int:pid>/config", methods=["GET"])
def get_config(pid):
    config = db.get_configuracion_actual(pid)
    if not config:
        return jsonify({
            "temperatura_objetivo": None,
            "humedad_objetivo": None,
            "ventilador": None,
            "modo_automatico": True
        })
    return jsonify(config)


@app.route("/planta/<int:pid>/config", methods=["POST"])
def set_config(pid):
    data = request.json

    success = db.insert_configuracion(
        planta_id=pid,
        temperatura_objetivo=data.get("temperatura_objetivo"),
        humedad_objetivo=data.get("humedad_objetivo"),
        ventilador_activo=data.get("ventilador", False),
        modo_automatico=data.get("modo_automatico", True)
    )

    if not success:
        return jsonify({"error": "no guardado"}), 500

    if pid in lecturas_en_vivo:
        leer = lecturas_en_vivo[pid]
        control_logic.evaluar_y_controlar(pid, leer["temp"], leer["hum"])

    return jsonify({"status": "ok"})


@app.route("/planta/<int:pid>/control", methods=["POST"])
def control_manual(pid):
    data = request.json
    activar = data.get("ventilador", False)

    control_logic.control_manual(pid, activar)

    return jsonify({
        "status": "ok",
        "cmd": activar
    })


@app.route("/planta/<int:pid>/acciones", methods=["GET"])
def acciones(pid):
    limit = int(request.args.get("limit", 50))
    return jsonify(get_historial_acciones(pid, limit))


@app.route("/metrics", methods=["GET"])
def get_metrics():
    plantas = db.get_plantas()
    total = 0

    for p in plantas:
        stats = db.get_estadisticas(p["id"], dias=365)
        if stats:
            total += stats["total_mediciones"]

    return jsonify({
        "plantas": len(plantas),
        "total_mediciones": total,
        "mqtt": mqtt_client.is_connected(),
        "lecturas_en_vivo": len(lecturas_en_vivo)
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "mqtt": "on" if mqtt_client.is_connected() else "off",
        "database": "ok"
    })


# ============================================================
# RUN SERVER
# ============================================================

if __name__ == "__main__":
    print("Backend Plantas IoT - Flask listo.")
    app.run(host="0.0.0.0", port=8000, debug=False)
