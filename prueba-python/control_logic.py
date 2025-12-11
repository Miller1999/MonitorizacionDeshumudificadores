"""
Módulo de lógica de control automático para el sistema de plantas IoT.
Evalúa thresholds y decide acciones de control del ventilador.
"""

import json
import paho.mqtt.client as mqtt
from typing import Dict, Optional
import database as db


class ControlLogic:
    """Gestiona la lógica de control automático basada en thresholds."""
    
    def __init__(self, mqtt_client: mqtt.Client):
        self.mqtt_client = mqtt_client
        self.estado_ventiladores = {}  # {planta_id: bool}
    
    def evaluar_y_controlar(self, planta_id: int, temperatura: float, humedad: float):
        """
        Evalúa las condiciones actuales y decide si activar/desactivar el ventilador.
        
        Args:
            planta_id: ID de la planta
            temperatura: Temperatura actual en °C
            humedad: Humedad actual en %
        """
        # Obtener configuración actual
        config = db.get_configuracion_actual(planta_id)
        
        if not config:
            print(f"⚠️  Planta {planta_id}: Sin configuración, control desactivado")
            return
        
        # Verificar si el modo automático está activado
        if not config.get('modo_automatico', True):
            print(f"ℹ️  Planta {planta_id}: Modo automático desactivado")
            return
        
        temp_objetivo = config.get('temperatura_objetivo')
        hum_objetivo = config.get('humedad_objetivo')
        
        # Determinar si se debe activar el ventilador
        debe_activar = False
        razon = []
        
        if temp_objetivo and temperatura > temp_objetivo:
            debe_activar = True
            razon.append(f"Temp {temperatura}°C > {temp_objetivo}°C")
        
        if hum_objetivo and humedad > hum_objetivo:
            debe_activar = True
            razon.append(f"Hum {humedad}% > {hum_objetivo}%")
        
        # Obtener estado actual del ventilador
        estado_actual = self.estado_ventiladores.get(planta_id, False)
        
        # Solo actuar si hay cambio de estado
        if debe_activar != estado_actual:
            accion = "ACTIVAR" if debe_activar else "DESACTIVAR"
            razon_str = " y ".join(razon) if razon else "Condiciones normales"
            
            print(f"🔧 Planta {planta_id}: {accion} ventilador - {razon_str}")
            
            # Enviar comando MQTT al ESP32
            self._enviar_comando_ventilador(planta_id, debe_activar)
            
            # Registrar acción en la base de datos
            db.insert_accion_control(
                planta_id=planta_id,
                accion=accion,
                razon=razon_str,
                temperatura=temperatura,
                humedad=humedad
            )
            
            # Actualizar estado en memoria
            self.estado_ventiladores[planta_id] = debe_activar
        else:
            # Sin cambios
            estado_str = "ACTIVO" if estado_actual else "INACTIVO"
            print(f"✓ Planta {planta_id}: Ventilador {estado_str} (sin cambios)")
    
    def _enviar_comando_ventilador(self, planta_id: int, activar: bool):
        """Publica comando MQTT para controlar el ventilador."""
        topic = f"planta/{planta_id}/control"
        
        comando = {
            "ventilador": activar,
            "timestamp": db.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        payload = json.dumps(comando)
        
        result = self.mqtt_client.publish(topic, payload, qos=1)
        
        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            print(f"📡 Comando enviado a {topic}: {payload}")
        else:
            print(f"❌ Error enviando comando a {topic}")
    
    def control_manual(self, planta_id: int, activar: bool):
        """
        Permite control manual del ventilador (bypass del automático).
        
        Args:
            planta_id: ID de la planta
            activar: True para activar, False para desactivar
        """
        print(f"🎮 Control manual - Planta {planta_id}: {'ACTIVAR' if activar else 'DESACTIVAR'}")
        
        self._enviar_comando_ventilador(planta_id, activar)
        self.estado_ventiladores[planta_id] = activar
        
        # Registrar acción manual
        db.insert_accion_control(
            planta_id=planta_id,
            accion="MANUAL_ACTIVAR" if activar else "MANUAL_DESACTIVAR",
            razon="Control manual desde API"
        )


def get_historial_acciones(planta_id: int, limit: int = 50) -> list:
    """Obtiene el historial de acciones de control."""
    with db.get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT accion, razon, temperatura, humedad,
                   strftime('%Y-%m-%d %H:%M:%S', timestamp) as timestamp
            FROM acciones_control
            WHERE planta_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        """, (planta_id, limit))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
