# 🚀 Guía Paso a Paso: Pruebas con ESP32 Real

## ✅ Configuración Verificada

Tu `config.h` está configurado con:
- **WiFi SSID**: "FAMILIA MANQUILLO_2.4" ✅
- **WiFi Password**: "34541319" ✅
- **MQTT Broker**: 192.168.1.66 ✅ (IP de tu PC)
- **Planta ID**: 1 ✅

---

## 📋 Preparación Previa

### 1. Verificar que Mosquitto esté corriendo

```bash
sudo systemctl status mosquitto
```

Si no está activo:
```bash
sudo systemctl start mosquitto
```

### 2. Iniciar el Backend

Abre una **Terminal 1**:
```bash
cd /home/miller/Documentos/embebidos/prueba-python
./start_backend.sh
```

Deberías ver:
```
✅ MQTT conectado exitosamente
📡 Suscrito a: planta/+/telemetria
INFO: Uvicorn running on http://0.0.0.0:8000
```

**✅ Deja esta terminal abierta**

### 3. Abrir Dashboard

Abre una **Terminal 2**:
```bash
cd /home/miller/Documentos/embebidos/prueba-front
python3 -m http.server 8080
```

Luego abre en navegador: **http://localhost:8080**

**✅ Deja esta terminal abierta y el navegador abierto**

---

## 🔌 Paso 1: Conectar ESP32 a la PC

1. Conecta el ESP32 a tu PC por USB
2. Verifica que se detecte:

```bash
ls /dev/ttyUSB*
```

Deberías ver algo como `/dev/ttyUSB0` o `/dev/ttyACM0`

---

## 💻 Paso 2: Abrir Arduino IDE

1. Abre Arduino IDE
2. Ve a: **File** → **Open**
3. Navega a: `/home/miller/Documentos/embebidos/esp32_planta/esp32_planta.ino`
4. Haz clic en **Open**

---

## 📚 Paso 3: Verificar/Instalar Librerías

Ve a: **Sketch** → **Include Library** → **Manage Libraries**

Busca e instala (si no las tienes):

### ✅ Librerías que YA TIENES:
- **Adafruit BME280** (ya la usabas)
- **Adafruit Unified Sensor** (dependencia del BME280)

### 📦 Librerías NUEVAS a instalar:

#### 1. PubSubClient
- Busca: `PubSubClient`
- Instala: **PubSubClient by Nick O'Leary**
- Versión: Última disponible

#### 2. ArduinoJson
- Busca: `ArduinoJson`
- Instala: **ArduinoJson by Benoit Blanchon**
- Versión: **6.x** (importante, no la 7.x)

---

## ⚙️ Paso 4: Configurar Arduino IDE

### 1. Seleccionar Placa
- Ve a: **Tools** → **Board** → **ESP32 Arduino** → **ESP32 Dev Module**

### 2. Seleccionar Puerto
- Ve a: **Tools** → **Port**
- Selecciona: `/dev/ttyUSB0` (o el que viste en el paso 1)

### 3. Configurar Velocidad de Upload (opcional pero recomendado)
- Ve a: **Tools** → **Upload Speed**
- Selecciona: **115200**

---

## 🔨 Paso 5: Compilar el Código

1. Haz clic en el botón **Verify** (✓) en la esquina superior izquierda
2. Espera a que compile

**Si hay errores:**
- Verifica que las librerías estén instaladas
- Verifica que la placa sea "ESP32 Dev Module"
- Lee el mensaje de error y busca qué librería falta

**Si compila correctamente:**
```
Sketch uses XXXXX bytes (XX%) of program storage space.
Global variables use XXXXX bytes (XX%) of dynamic memory.
```

---

## 📤 Paso 6: Subir el Código al ESP32

1. Haz clic en el botón **Upload** (→)
2. Verás en la consola:

```
Connecting........_____.....
Writing at 0x00001000... (XX %)
...
Hash of data verified.

Leaving...
Hard resetting via RTS pin...
```

**Si dice "Connecting..." y se queda ahí:**
- Presiona el botón **BOOT** en el ESP32 mientras dice "Connecting..."
- Mantén presionado hasta que empiece a subir

---

## 🔍 Paso 7: Abrir Serial Monitor

1. Haz clic en el icono de **lupa** (Serial Monitor) en la esquina superior derecha
2. En la parte inferior, selecciona velocidad: **115200 baud**
3. Deberías ver:

```
========================================
  Sistema de Monitoreo de Plantas IoT
  ESP32 + BME280 - Planta ID: 1
========================================
✓ I2C inicializado (SDA=21, SCL=22)
Buscando sensor BME280...
✓ Sensor BME280 encontrado correctamente
Conectando a WiFi: FAMILIA MANQUILLO_2.4
.....
✓ WiFi conectado
  IP: 192.168.1.XXX
  RSSI: -XX dBm
Conectando a MQTT broker... ✓ Conectado
📡 Suscrito a: planta/1/control
✓ Configuración completada
========================================

🔧 Test de MOC3010/TRIAC...
✓ Test completado

📤 Telemetría: 23.5°C, 55.2%, 1013.2hPa
📤 Telemetría: 23.6°C, 55.4%, 1013.3hPa
📤 Telemetría: 23.7°C, 55.6%, 1013.4hPa
```

---

## 🎯 Paso 8: Verificar en el Backend

En la **Terminal 1** (donde corre el backend) deberías ver:

```
📥 Telemetría recibida - Planta 1: 23.5°C, 55.2%
✓ Planta 1: Ventilador INACTIVO (sin cambios)
📥 Telemetría recibida - Planta 1: 23.6°C, 55.4%
✓ Planta 1: Ventilador INACTIVO (sin cambios)
```

---

## 🌐 Paso 9: Verificar en el Dashboard

En el **navegador** (http://localhost:8080) deberías ver:

✅ **Indicador de conexión**: Verde "Conectado"  
✅ **Gráfico**: Actualizándose con datos reales cada 3 segundos  
✅ **Última lectura**: Timestamp actual  
✅ **Tabla histórico**: Nuevas filas con datos del ESP32  
✅ **Estadísticas**: Valores reales de temperatura y humedad  

---

## 🧪 Paso 10: Probar Control Automático

### En el Dashboard:

1. Selecciona **"Planta A"** (si no está seleccionada)
2. Configura thresholds **bajos** para forzar activación:
   - **Temperatura objetivo**: `20.0`
   - **Humedad objetivo**: `40.0`
3. Asegúrate que **"Modo Automático"** esté ✅ activado
4. Haz clic en **💾 Guardar**

### ¿Qué debería pasar?

**En Serial Monitor del ESP32:**
```
📥 Comando recibido: {'ventilador': True, 'timestamp': '2025-12-02 13:45:00'}
🔧 Lámpara/Ventilador ACTIVADO
```

**En Terminal 1 (Backend):**
```
⚙️ Configuración actualizada para planta 1
🔧 Planta 1: ACTIVAR ventilador - Temp 23.5°C > 20.0°C
📡 Comando enviado a planta/1/control: {"ventilador":true,...}
```

**En el ESP32 físico:**
- ✅ **LED Azul** se enciende
- ✅ **GPIO17** se activa (MOC3010)
- ✅ **TRIAC** activa la lámpara/ventilador

---

## 🎮 Paso 11: Probar Control Manual

### En el Dashboard:

Haz clic en:
- **🌀 ON** → Activa el ventilador manualmente
- **⏸️ OFF** → Desactiva el ventilador manualmente

### Observa:

**En Serial Monitor:**
```
📥 Comando recibido: {'ventilador': False, 'timestamp': '...'}
⏸️ Ventilador DESACTIVADO
```

**En el ESP32:**
- LED Azul se apaga
- MOC3010 se desactiva
- Lámpara/ventilador se apaga

---

## 🔍 Paso 12: Verificar Base de Datos

En una **Terminal 3**:

```bash
cd /home/miller/Documentos/embebidos/prueba-python
sqlite3 plantas.db "SELECT * FROM mediciones ORDER BY id DESC LIMIT 10;"
```

Deberías ver las últimas 10 mediciones con datos reales del ESP32.

---

## 📊 Flujo Completo Verificado

```
ESP32 Real (BME280)
    │
    │ Lee cada 5s
    ▼
WiFi: FAMILIA MANQUILLO_2.4
    │
    ▼
MQTT: 192.168.1.66:1883
    │
    │ Topic: planta/1/telemetria
    ▼
Backend (Terminal 1)
    │
    ├──► SQLite (guarda datos) ✅
    │
    └──► Evalúa thresholds ✅
            │
            ▼
        Publica: planta/1/control
            │
            ▼
        ESP32 recibe ✅
            │
            ▼
        GPIO17 → MOC3010 → TRIAC ✅
            │
            ▼
        Lámpara/Ventilador ON 💡
```

```
Dashboard (Navegador)
    │
    │ Polling cada 3s
    ▼
GET /planta/1/live
    │
    ▼
Muestra datos reales del ESP32 ✅
```

---

## 🐛 Troubleshooting

### "No se encontró sensor BME280"
**Solución:**
- Verifica conexiones I2C (SDA=21, SCL=22)
- Prueba con tu código original para confirmar que funciona
- Verifica que el sensor esté en dirección 0x76

### "WiFi desconectado"
**Solución:**
- Verifica SSID: "FAMILIA MANQUILLO_2.4"
- Verifica password: "34541319"
- Asegúrate que sea red 2.4GHz (ESP32 no soporta 5GHz)
- Acércate más al router

### "MQTT Error rc=-2"
**Solución:**
```bash
# Verifica que Mosquitto esté corriendo
sudo systemctl status mosquitto

# Verifica que el backend esté escuchando
curl http://localhost:8000/health

# Verifica la IP
hostname -I
```

### "Error compilando"
**Solución:**
- Instala las librerías faltantes (PubSubClient, ArduinoJson)
- Verifica que la placa sea "ESP32 Dev Module"
- Cierra y abre Arduino IDE

### "No se puede subir el código"
**Solución:**
- Presiona botón BOOT en el ESP32 mientras dice "Connecting..."
- Verifica el puerto USB: `ls /dev/ttyUSB*`
- Prueba con otro cable USB

### El MOC3010 no activa
**Solución:**
- Verifica que GPIO17 esté bien conectado
- Prueba con tu código original para confirmar que funciona
- Mide voltaje en GPIO17 con multímetro (debería ser 3.3V cuando activo)

---

## ✅ Checklist de Verificación

- [ ] Mosquitto corriendo
- [ ] Backend corriendo (Terminal 1)
- [ ] Dashboard abierto en navegador
- [ ] ESP32 conectado por USB
- [ ] Librerías instaladas (PubSubClient, ArduinoJson)
- [ ] Código compilado sin errores
- [ ] Código subido al ESP32
- [ ] Serial Monitor abierto (115200 baud)
- [ ] WiFi conectado (ver Serial)
- [ ] MQTT conectado (ver Serial)
- [ ] Telemetría enviándose cada 5 segundos
- [ ] Backend recibiendo datos
- [ ] Dashboard mostrando datos reales
- [ ] Control automático probado
- [ ] Control manual probado
- [ ] LED azul funciona
- [ ] MOC3010 activa correctamente

---

## 🎉 ¡Sistema Completo Funcionando!

Si llegaste hasta aquí y todo funciona:

✅ **ESP32 real** enviando datos  
✅ **Backend** recibiendo y guardando  
✅ **Dashboard** mostrando en tiempo real  
✅ **Control automático** activando ventilador  
✅ **Control manual** desde UI  
✅ **Base de datos** persistiendo todo  

**¡Felicidades! Tu sistema IoT está 100% operativo** 🌱🎉

---

## 📝 Próximos Pasos (Opcionales)

1. **Ajustar thresholds** según tus plantas reales
2. **Agregar más plantas** (cambiar PLANTA_ID a 2, 3, etc.)
3. **Configurar servicio systemd** para que el backend inicie automáticamente
4. **Agregar notificaciones** por email o Telegram
5. **Crear gráficos históricos** de más días
6. **Exportar datos** a CSV o Excel

---

## 🆘 Si Necesitas Ayuda

Si algo no funciona:
1. Revisa el Serial Monitor del ESP32
2. Revisa los logs del Backend (Terminal 1)
3. Revisa la consola del navegador (F12)
4. Verifica cada paso del checklist
5. Compara con la sección de Troubleshooting

¡Mucha suerte con tu sistema IoT! 🚀
