from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import json
import paho.mqtt.client as mqtt
from typing import Optional

# Importar módulos locales
import database as db
from models import Configuracion, ComandoControl
from control_logic import ControlLogic, get_historial_acciones

# ======================================
# Configuración de FastAPI
# ======================================
app = FastAPI(
    title="Sistema de Monitoreo de Plantas IoT",
    description="API REST para monitoreo y control de plantas con ESP32",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ======================================
# Configuración MQTT
# ======================================
MQTT_BROKER = "localhost"
MQTT_PORT = 1883

mqtt_client = mqtt.Client(client_id="backend_plantas", clean_session=False)
control_logic = ControlLogic(mqtt_client)

# Variables globales para datos en vivo
lecturas_en_vivo = {}


def on_connect(client, userdata, flags, rc):
    """Callback cuando se conecta al broker MQTT."""
    if rc == 0:
        print("✅ MQTT conectado exitosamente")
        # Suscribirse a todos los topics de telemetría
        client.subscribe("planta/+/telemetria", qos=1)
        print("📡 Suscrito a: planta/+/telemetria")
    else:
        print(f"❌ Error de conexión MQTT: código {rc}")


def on_message(client, userdata, msg):
    """Callback cuando se recibe un mensaje MQTT."""
    try:
        payload = json.loads(msg.payload.decode())
        
        # Parsear ID de planta desde el topic (formato: planta/1/telemetria)
        parts = msg.topic.split("/")
        planta_id = int(parts[1])
        
        temp = payload.get("temp")
        hum = payload.get("hum")
        # El ESP32 envía "uptime_XXX", reemplazar con timestamp real del servidor
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        print(f"📥 Telemetría recibida - Planta {planta_id}: {temp}°C, {hum}% - ts: {ts}")
        
        # Actualizar lectura en vivo
        lecturas_en_vivo[planta_id] = {
            "temp": temp,
            "hum": hum,
            "ts": ts
        }
        
        # Guardar en base de datos con timestamp del servidor
        db.insert_medicion(planta_id, temp, hum, ts)
        
        # Ejecutar lógica de control automático
        control_logic.evaluar_y_controlar(planta_id, temp, hum)
        
    except Exception as e:
        print(f"❌ Error procesando mensaje MQTT: {e}")
        print(f"   Topic: {msg.topic}, Payload: {msg.payload}")


def on_disconnect(client, userdata, rc):
    """Callback cuando se desconecta del broker."""
    if rc != 0:
        print(f"⚠️  Desconexión inesperada del broker MQTT (código {rc})")
        print("🔄 Intentando reconectar...")


# Configurar callbacks
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message
mqtt_client.on_disconnect = on_disconnect

# Conectar al broker y ejecutar loop en segundo plano
try:
    mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
    mqtt_client.loop_start()
    print(f"🔌 Conectando a broker MQTT en {MQTT_BROKER}:{MQTT_PORT}...")
except Exception as e:
    print(f"❌ Error conectando a MQTT: {e}")


# ======================================
# Inicialización
# ======================================
@app.on_event("startup")
async def startup_event():
    """Inicializa la base de datos al arrancar."""
    print("\n" + "="*60)
    print("🚀 Iniciando Sistema de Monitoreo de Plantas IoT")
    print("="*60)
    
    # Verificar/inicializar base de datos
    try:
        db.init_database()
        plantas = db.get_plantas()
        print(f"✅ Base de datos lista - {len(plantas)} plantas registradas")
        
        # Cargar últimas lecturas en memoria
        for planta in plantas:
            ultima = db.get_ultima_medicion(planta['id'])
            if ultima:
                lecturas_en_vivo[planta['id']] = ultima
        
    except Exception as e:
        print(f"❌ Error inicializando base de datos: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """Limpieza al cerrar."""
    print("\n🛑 Cerrando conexión MQTT...")
    mqtt_client.loop_stop()
    mqtt_client.disconnect()


# ======================================
# Endpoints - Plantas
# ======================================

@app.get("/")
def root():
    """Endpoint raíz con información de la API."""
    return {
        "nombre": "Sistema de Monitoreo de Plantas IoT",
        "version": "1.0.0",
        "status": "online",
        "mqtt_connected": mqtt_client.is_connected()
    }


@app.get("/plantas")
def get_plantas():
    """Obtiene lista de todas las plantas."""
    plantas = db.get_plantas()
    return plantas


@app.get("/planta/{id}")
def get_planta(id: int):
    """Obtiene detalles de una planta específica."""
    plantas = db.get_plantas()
    planta = next((p for p in plantas if p['id'] == id), None)
    
    if not planta:
        raise HTTPException(status_code=404, detail="Planta no encontrada")
    
    return planta


# ======================================
# Endpoints - Telemetría
# ======================================

@app.get("/planta/{id}/live")
def get_live(id: int):
    """Obtiene la última lectura en vivo de una planta."""
    # Primero intentar desde memoria
    if id in lecturas_en_vivo:
        return lecturas_en_vivo[id]
    
    # Si no está en memoria, buscar en DB
    ultima = db.get_ultima_medicion(id)
    if ultima:
        return ultima
    
    raise HTTPException(status_code=404, detail="No hay lecturas disponibles")


@app.get("/planta/{id}/historico")
def get_historico(
    id: int,
    limit: int = Query(100, ge=1, le=1000),
    dias: Optional[int] = Query(None, ge=1, le=365)
):
    """
    Obtiene histórico de mediciones de una planta.
    
    - **limit**: Número máximo de registros (1-1000)
    - **dias**: Filtrar últimos N días (opcional)
    """
    mediciones = db.get_mediciones(id, limit=limit, dias=dias)
    
    # Invertir para que estén en orden cronológico
    mediciones.reverse()
    
    return mediciones


@app.get("/planta/{id}/stats")
def get_stats(id: int, dias: int = Query(7, ge=1, le=365)):
    """
    Obtiene estadísticas de una planta.
    
    - **dias**: Período de análisis en días (default: 7)
    """
    stats = db.get_estadisticas(id, dias=dias)
    
    if not stats or stats['total_mediciones'] == 0:
        raise HTTPException(status_code=404, detail="No hay datos suficientes")
    
    return {
        "planta_id": id,
        "periodo_dias": dias,
        "total_mediciones": stats['total_mediciones'],
        "temperatura": {
            "promedio": round(stats['temp_promedio'], 2),
            "minima": round(stats['temp_minima'], 2),
            "maxima": round(stats['temp_maxima'], 2)
        },
        "humedad": {
            "promedio": round(stats['hum_promedio'], 2),
            "minima": round(stats['hum_minima'], 2),
            "maxima": round(stats['hum_maxima'], 2)
        }
    }


# ======================================
# Endpoints - Configuración
# ======================================

@app.get("/planta/{id}/config")
def get_config(id: int):
    """Obtiene la configuración actual de una planta."""
    config = db.get_configuracion_actual(id)
    
    if not config:
        return {
            "temperatura_objetivo": None,
            "humedad_objetivo": None,
            "ventilador": None,
            "modo_automatico": True
        }
    
    return config


@app.post("/planta/{id}/config")
def set_config(id: int, config: Configuracion):
    """
    Actualiza la configuración de una planta.
    
    Los cambios se guardan en la base de datos y afectan el control automático.
    """
    # Verificar que la planta existe
    plantas = db.get_plantas()
    if not any(p['id'] == id for p in plantas):
        raise HTTPException(status_code=404, detail="Planta no encontrada")
    
    # Guardar configuración
    success = db.insert_configuracion(
        planta_id=id,
        temperatura_objetivo=config.temperatura_objetivo,
        humedad_objetivo=config.humedad_objetivo,
        ventilador_activo=config.ventilador or False,
        modo_automatico=config.modo_automatico if config.modo_automatico is not None else True
    )
    
    if not success:
        raise HTTPException(status_code=500, detail="Error guardando configuración")
    
    print(f"⚙️  Configuración actualizada para planta {id}")
    
    # Si hay una lectura reciente, re-evaluar control
    if id in lecturas_en_vivo:
        lectura = lecturas_en_vivo[id]
        control_logic.evaluar_y_controlar(id, lectura['temp'], lectura['hum'])
    
    return {"status": "ok", "data": config.dict()}


# ======================================
# Endpoints - Control
# ======================================

@app.post("/planta/{id}/control")
def control_manual(id: int, comando: ComandoControl):
    """
    Envía un comando de control manual al ESP32.
    
    Esto bypasea el control automático temporalmente.
    """
    # Verificar que la planta existe
    plantas = db.get_plantas()
    if not any(p['id'] == id for p in plantas):
        raise HTTPException(status_code=404, detail="Planta no encontrada")
    
    # Enviar comando manual
    control_logic.control_manual(id, comando.ventilador)
    
    return {
        "status": "ok",
        "planta_id": id,
        "comando_enviado": comando.dict()
    }


@app.get("/planta/{id}/acciones")
def get_acciones(id: int, limit: int = Query(50, ge=1, le=200)):
    """Obtiene el historial de acciones de control automático."""
    acciones = get_historial_acciones(id, limit=limit)
    return acciones


# ======================================
# Endpoints - Utilidades
# ======================================

@app.get("/metrics")
def get_metrics():
    """Métricas generales del sistema."""
    plantas = db.get_plantas()
    
    total_mediciones = 0
    for planta in plantas:
        stats = db.get_estadisticas(planta['id'], dias=365)
        if stats:
            total_mediciones += stats['total_mediciones']
    
    return {
        "plantas_activas": len(plantas),
        "total_mediciones": total_mediciones,
        "mqtt_connected": mqtt_client.is_connected(),
        "lecturas_en_vivo": len(lecturas_en_vivo)
    }


@app.get("/health")
def health_check():
    """Health check para monitoreo."""
    return {
        "status": "healthy",
        "mqtt": "connected" if mqtt_client.is_connected() else "disconnected",
        "database": "ok"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
