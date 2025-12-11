#!/usr/bin/env python3
"""
Simulador de ESP32 - Envía telemetría MQTT simulada
Útil para probar el sistema sin hardware ESP32 real
"""

import paho.mqtt.client as mqtt
import json
import time
import random
from datetime import datetime

# Configuración
MQTT_BROKER = "http://10.5.252.1"
MQTT_PORT = 1883
PLANTA_ID = 1  # Cambiar a 2 para simular la segunda planta

# Valores base para simulación
BASE_TEMP = 22 if PLANTA_ID == 1 else 24
BASE_HUM = 55 if PLANTA_ID == 1 else 50

# Estado del ventilador
fan_state = False


def on_connect(client, userdata, flags, rc):
    """Callback cuando se conecta al broker"""
    if rc == 0:
        print(f"✅ Conectado a MQTT broker en {MQTT_BROKER}:{MQTT_PORT}")
        # Suscribirse a comandos de control
        control_topic = f"planta/{PLANTA_ID}/control"
        client.subscribe(control_topic, qos=1)
        print(f"📡 Suscrito a: {control_topic}")
    else:
        print(f"❌ Error de conexión: código {rc}")


def on_message(client, userdata, msg):
    """Callback cuando se recibe un comando de control"""
    global fan_state
    
    try:
        payload = json.loads(msg.payload.decode())
        print(f"\n📥 Comando recibido: {payload}")
        
        if "ventilador" in payload:
            fan_state = payload["ventilador"]
            print(f"🌀 Ventilador {'ACTIVADO' if fan_state else 'DESACTIVADO'}")
    except Exception as e:
        print(f"❌ Error procesando comando: {e}")


def generar_telemetria():
    """Genera datos de telemetría simulados"""
    # Simular variación de temperatura y humedad
    temp = round(BASE_TEMP + random.uniform(-3, 3), 2)
    hum = round(BASE_HUM + random.uniform(-8, 8), 2)
    
    # Si el ventilador está activo, reducir temperatura y humedad ligeramente
    if fan_state:
        temp -= random.uniform(0.5, 1.5)
        hum -= random.uniform(2, 5)
        temp = round(temp, 2)
        hum = round(hum, 2)
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    telemetria = {
        "temp": temp,
        "hum": hum,
        "ts": timestamp,
        "planta_id": PLANTA_ID,
        "fan": fan_state
    }
    
    return telemetria


def main():
    print("=" * 60)
    print(f"  🌱 Simulador de ESP32 - Planta {PLANTA_ID}")
    print("=" * 60)
    print(f"Broker MQTT: {MQTT_BROKER}:{MQTT_PORT}")
    print(f"Temperatura base: {BASE_TEMP}°C")
    print(f"Humedad base: {BASE_HUM}%")
    print("=" * 60)
    print("\nPresiona Ctrl+C para detener\n")
    
    # Crear cliente MQTT
    client = mqtt.Client(client_id=f"ESP32_Simulado_Planta_{PLANTA_ID}")
    client.on_connect = on_connect
    client.on_message = on_message
    
    # Conectar al broker
    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        client.loop_start()
    except Exception as e:
        print(f"❌ Error conectando a MQTT: {e}")
        print("Asegúrate de que Mosquitto esté corriendo:")
        print("  sudo systemctl start mosquitto")
        return
    
    # Esperar conexión
    time.sleep(1)
    
    # Loop principal - enviar telemetría cada 5 segundos
    contador = 0
    try:
        while True:
            contador += 1
            
            # Generar telemetría
            telemetria = generar_telemetria()
            
            # Publicar a MQTT
            topic = f"planta/{PLANTA_ID}/telemetria"
            payload = json.dumps(telemetria)
            
            result = client.publish(topic, payload, qos=1)
            
            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                fan_icon = "🌀" if fan_state else "⏸️"
                print(f"[{contador:03d}] 📤 {telemetria['temp']}°C, {telemetria['hum']}% {fan_icon}")
            else:
                print(f"❌ Error publicando telemetría")
            
            # Esperar 5 segundos
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Deteniendo simulador...")
        client.loop_stop()
        client.disconnect()
        print("✅ Desconectado correctamente")


if __name__ == "__main__":
    main()
