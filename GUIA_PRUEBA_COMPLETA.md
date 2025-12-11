# 🧪 Guía de Prueba Completa del Sistema (Sin ESP32)

Esta guía te muestra cómo probar el sistema completo sin tener la ESP32 conectada, usando un simulador.

## 📋 Requisitos Previos

1. Mosquitto MQTT corriendo
2. Backend instalado con dependencias

## 🚀 Pasos para Probar el Sistema Completo

### Paso 1: Iniciar Mosquitto

```bash
# Verificar que Mosquitto está corriendo
sudo systemctl status mosquitto

# Si no está corriendo, iniciarlo
sudo systemctl start mosquitto
```

### Paso 2: Iniciar el Backend

Abre una **terminal nueva** (Terminal 1):

```bash
cd /home/miller/Documentos/embebidos/prueba-python
./start_backend.sh
```

Deberías ver:
```
✅ MQTT conectado exitosamente
📡 Suscrito a: planta/+/telemetria
✅ Base de datos lista - 2 plantas registradas
INFO: Uvicorn running on http://0.0.0.0:8000
```

**✅ Deja esta terminal abierta**

### Paso 3: Abrir el Dashboard

Abre tu navegador y ve a:

```
file:///home/miller/Documentos/embebidos/prueba-front/index.html
```

O usa un servidor HTTP:

```bash
# En otra terminal
cd /home/miller/Documentos/embebidos/prueba-front
python3 -m http.server 8080
```

Luego abre: `http://localhost:8080`

**✅ Deberías ver:**
- Dashboard con gráficos
- Estado: "Backend OK, MQTT desconectado" (normal, aún no hay ESP32)
- Datos históricos de los últimos 60 días

### Paso 4: Simular la ESP32

Abre una **terminal nueva** (Terminal 2):

```bash
cd /home/miller/Documentos/embebidos
python3 simular_esp32.py
```

Deberías ver:
```
============================================================
  🌱 Simulador de ESP32 - Planta 1
============================================================
✅ Conectado a MQTT broker en localhost:1883
📡 Suscrito a: planta/1/control

[001] 📤 23.45°C, 52.3% ⏸️
[002] 📤 24.12°C, 58.7% ⏸️
[003] 📤 21.89°C, 51.2% ⏸️
...
```

**✅ Deja esta terminal abierta también**

### Paso 5: Observar el Flujo de Datos

Ahora deberías ver en **Terminal 1 (Backend)**:

```
📥 Telemetría recibida - Planta 1: 23.45°C, 52.3%
✓ Planta 1: Ventilador INACTIVO (sin cambios)
```

Y en el **Dashboard (navegador)**:
- El gráfico se actualiza cada 3 segundos
- La tabla de histórico muestra nuevas mediciones
- "Última lectura" se actualiza con el timestamp actual

### Paso 6: Probar Control Automático

En el **Dashboard**:

1. Selecciona "Planta A" (si no está seleccionada)
2. Configura thresholds:
   - Temperatura objetivo: `22.0`
   - Humedad objetivo: `50.0`
3. Asegúrate que "Modo Automático" esté activado ✅
4. Haz clic en **💾 Guardar**

**¿Qué debería pasar?**

En **Terminal 1 (Backend)**:
```
⚙️ Configuración actualizada para planta 1
🔧 Planta 1: ACTIVAR ventilador - Temp 23.45°C > 22.0°C
📡 Comando enviado a planta/1/control: {"ventilador":true,...}
```

En **Terminal 2 (Simulador ESP32)**:
```
📥 Comando recibido: {'ventilador': True, 'timestamp': '2025-12-02 12:00:00'}
🌀 Ventilador ACTIVADO
[004] 📤 22.15°C, 49.8% 🌀
```

**✅ El ventilador se activó automáticamente!**

### Paso 7: Probar Control Manual

En el **Dashboard**, haz clic en:
- **🌀 ON** para activar manualmente
- **⏸️ OFF** para desactivar manualmente

Deberías ver en **Terminal 2**:
```
📥 Comando recibido: {'ventilador': False, 'timestamp': '...'}
⏸️ Ventilador DESACTIVADO
```

### Paso 8: Ver Estadísticas

En el **Dashboard**, observa la sección "📈 Estadísticas":
- Temp Promedio
- Hum Promedio
- Rangos de temperatura y humedad

Estos se calculan automáticamente de los últimos 7 días.

## 🎯 Flujo Completo Verificado

```
Simulador ESP32 (Python)
    │
    │ Publica cada 5s
    ▼
MQTT Topic: planta/1/telemetria
    │
    ▼
Backend FastAPI
    │
    ├──► Guarda en SQLite ✅
    │
    ├──► Evalúa thresholds ✅
    │
    └──► Publica comando si necesario
            │
            ▼
        MQTT Topic: planta/1/control
            │
            ▼
        Simulador ESP32 recibe ✅
            │
            ▼
        Cambia estado ventilador ✅
```

```
Dashboard (Navegador)
    │
    │ Polling cada 3s
    ▼
Backend API: GET /planta/1/live
    │
    ▼
Actualiza gráfico ✅
```

## 🔍 Verificaciones Adicionales

### Ver datos en la base de datos

```bash
cd /home/miller/Documentos/embebidos/prueba-python
sqlite3 plantas.db "SELECT * FROM mediciones ORDER BY id DESC LIMIT 10;"
```

### Ver acciones de control automático

```bash
sqlite3 plantas.db "SELECT * FROM acciones_control ORDER BY id DESC LIMIT 10;"
```

### Probar endpoints API directamente

```bash
# Última lectura
curl http://localhost:8000/planta/1/live

# Estadísticas
curl http://localhost:8000/planta/1/stats?dias=7

# Histórico
curl http://localhost:8000/planta/1/historico?limit=20
```

## 🎮 Escenarios de Prueba

### Escenario 1: Temperatura Alta

1. En el dashboard, configura:
   - Temperatura objetivo: `20.0`
   - Humedad objetivo: `40.0`
2. Guarda
3. Espera 5-10 segundos
4. El ventilador debería activarse automáticamente

### Escenario 2: Condiciones Normales

1. Configura:
   - Temperatura objetivo: `30.0`
   - Humedad objetivo: `80.0`
2. Guarda
3. El ventilador debería desactivarse

### Escenario 3: Múltiples Plantas

1. Detén el simulador (Ctrl+C)
2. Edita `simular_esp32.py`, cambia `PLANTA_ID = 2`
3. Ejecuta de nuevo
4. En el dashboard, selecciona "Planta B"
5. Verás datos de la segunda planta

## 🐛 Troubleshooting

### "Backend OK, MQTT desconectado"
- El simulador no está corriendo
- Inicia `python3 simular_esp32.py`

### "Desconectado" en rojo
- El backend no está corriendo
- Inicia `./start_backend.sh`

### No se actualizan los gráficos
- Verifica que el backend esté recibiendo datos (Terminal 1)
- Abre la consola del navegador (F12) para ver errores
- Verifica que la URL del API sea correcta (`localhost:8000`)

### El ventilador no se activa
- Verifica que "Modo Automático" esté activado ✅
- Verifica que los thresholds sean menores que los valores actuales
- Revisa los logs del backend para ver la lógica de control

## 📝 Notas Importantes

1. **El simulador reemplaza a la ESP32**: Hace exactamente lo mismo que haría el hardware real
2. **Datos persistentes**: Todo se guarda en `plantas.db`, puedes detener y reiniciar sin perder datos
3. **Tiempo real**: El sistema funciona en tiempo real, igual que con hardware
4. **Múltiples instancias**: Puedes correr varios simuladores con diferentes `PLANTA_ID`

## ✅ Checklist de Verificación

- [ ] Mosquitto corriendo
- [ ] Backend iniciado y conectado a MQTT
- [ ] Dashboard abierto en navegador
- [ ] Simulador ESP32 enviando telemetría
- [ ] Gráficos actualizándose en tiempo real
- [ ] Control automático funcional
- [ ] Control manual funcional
- [ ] Datos guardándose en SQLite

## 🚀 Próximo Paso: Hardware Real

Cuando tengas la ESP32:

1. Edita `esp32_planta/config.h`:
   ```cpp
   #define WIFI_SSID "TU_RED_WIFI"
   #define WIFI_PASSWORD "TU_PASSWORD"
   #define MQTT_BROKER "192.168.1.XXX"  // IP de tu PC
   #define PLANTA_ID 1
   ```

2. Obtén la IP de tu PC:
   ```bash
   hostname -I
   ```

3. Flashea el código a la ESP32

4. Conecta DHT22 y relay según el diagrama

5. ¡El sistema funcionará exactamente igual que con el simulador!
