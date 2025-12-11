# Instrucciones para ESP32 con BME280

## 📦 Hardware Detectado

Según tus imágenes, tienes:
- ✅ **ESP32 DevKit**
- ✅ **Sensor BME280** (I2C en pines 21 y 22)
- ✅ **LED Rojo**: GPIO 5
- ✅ **LED Azul**: GPIO 23
- ✅ **MOC3010 + TRIAC**: GPIO 17 (para controlar lámpara/ventilador AC)

## 🔧 Librerías Necesarias

### 1. **Adafruit BME280** (YA LA TIENES ✅)
Tu código actual ya usa esta librería, así que ya está instalada.

### 2. **PubSubClient** (MQTT)
- Abre Arduino IDE
- Ve a: `Sketch` → `Include Library` → `Manage Libraries...`
- Busca: `PubSubClient`
- Instala: `PubSubClient by Nick O'Leary`

### 3. **ArduinoJson**
- En el Library Manager
- Busca: `ArduinoJson`
- Instala: `ArduinoJson by Benoit Blanchon` (versión 6.x)

## ⚙️ Configuración

### 1. Editar config.h

Abre `esp32_planta/config.h` y actualiza:

```cpp
#define WIFI_SSID "TU_RED_WIFI"           // Tu WiFi
#define WIFI_PASSWORD "TU_CONTRASEÑA"     // Tu contraseña
#define MQTT_BROKER "192.168.1.XXX"       // IP de tu PC Linux
#define PLANTA_ID 1                        // ID de esta planta
```

### 2. Obtener IP de tu PC

En tu PC Linux ejecuta:
```bash
hostname -I
```

Usa la primera IP que aparece (ejemplo: 192.168.1.105)

## 🔌 Conexiones (YA LAS TIENES)

Según tus imágenes, ya tienes todo conectado:

```
ESP32 GPIO21 (SDA) → BME280 SDA
ESP32 GPIO22 (SCL) → BME280 SCL
ESP32 3.3V         → BME280 VCC
ESP32 GND          → BME280 GND

ESP32 GPIO5        → LED Rojo
ESP32 GPIO23       → LED Azul
ESP32 GPIO17       → MOC3010 IN
```

## 📤 Flashear el Código

### 1. Abrir Arduino IDE

Abre el archivo:
```
/home/miller/Documentos/embebidos/esp32_planta/esp32_planta.ino
```

### 2. Verificar Placa

- Ve a: `Tools` → `Board` → `ESP32 Arduino` → `ESP32 Dev Module`

### 3. Seleccionar Puerto

- Ve a: `Tools` → `Port`
- Selecciona el puerto USB donde está tu ESP32 (ejemplo: `/dev/ttyUSB0`)

### 4. Compilar

Haz clic en el botón **Verify** (✓)

Si hay errores de librerías, instala las que falten.

### 5. Subir

Haz clic en el botón **Upload** (→)

### 6. Abrir Serial Monitor

- Haz clic en el icono de lupa (Serial Monitor)
- Configura velocidad: **115200 baud**

## 📊 Qué Deberías Ver en Serial Monitor

```
========================================
  Sistema de Monitoreo de Plantas IoT
  ESP32 + BME280 - Planta ID: 1
========================================
✓ I2C inicializado (SDA=21, SCL=22)
Buscando sensor BME280...
✓ Sensor BME280 encontrado correctamente
Conectando a WiFi: TU_WIFI_SSID
.....
✓ WiFi conectado
  IP: 192.168.1.XXX
  RSSI: -45 dBm
Conectando a MQTT broker... ✓ Conectado
📡 Suscrito a: planta/1/control
✓ Configuración completada
========================================

🔧 Test de MOC3010/TRIAC...
✓ Test completado

📤 Telemetría: 23.45°C, 55.2%, 1013.25hPa
📤 Telemetría: 23.50°C, 55.5%, 1013.30hPa
```

## 🎯 Diferencias con tu Código Original

### Lo que se mantuvo:
- ✅ Sensor BME280 (mismo que usabas)
- ✅ Pines GPIO 5, 23, 17 (mismos)
- ✅ Lectura de temperatura y humedad
- ✅ Control del MOC3010/TRIAC

### Lo que se agregó:
- ✅ **WiFi**: Conexión a tu red
- ✅ **MQTT**: Comunicación con el backend
- ✅ **JSON**: Formato estructurado de datos
- ✅ **Control remoto**: Recibe comandos del backend
- ✅ **Presión atmosférica**: Dato extra del BME280

## 🧪 Probar el Sistema Completo

### 1. Asegúrate que el backend esté corriendo

En tu PC:
```bash
cd /home/miller/Documentos/embebidos/prueba-python
./start_backend.sh
```

### 2. Flashea el ESP32

Sigue los pasos de arriba.

### 3. Abre el Dashboard

```bash
xdg-open /home/miller/Documentos/embebidos/prueba-front/index.html
```

### 4. Observa el Flujo

**En Serial Monitor del ESP32:**
```
📤 Telemetría: 24.5°C, 58.3%, 1013.2hPa
```

**En Terminal del Backend:**
```
📥 Telemetría recibida - Planta 1: 24.5°C, 58.3%
```

**En el Dashboard:**
- Gráfico se actualiza con datos reales
- Última lectura muestra timestamp actual
- Puedes configurar thresholds

### 5. Probar Control Automático

En el Dashboard:
1. Configura temperatura objetivo: `22.0`
2. Guarda
3. Si la temperatura actual > 22°C, verás:

**En Serial Monitor:**
```
📥 Comando recibido: {'ventilador': True, ...}
🔧 Lámpara/Ventilador ACTIVADO
```

**Y el LED azul se encenderá + MOC3010 activará el TRIAC**

## 🔍 Troubleshooting

### "No se encontró el sensor BME280"
- Verifica conexiones I2C
- Prueba con tu código original para confirmar que el sensor funciona

### "WiFi desconectado"
- Verifica SSID y contraseña en `config.h`
- Asegúrate que la red sea 2.4GHz (ESP32 no soporta 5GHz)

### "MQTT Error, rc=-2"
- Verifica que Mosquitto esté corriendo: `systemctl status mosquitto`
- Verifica la IP del broker en `config.h`
- Verifica que el firewall permita puerto 1883

### El MOC3010 no activa
- Verifica que el GPIO17 esté bien conectado
- Prueba con tu código original para confirmar que funciona

## 📝 Notas Importantes

1. **El BME280 también mide presión atmosférica** - Esto se envía al backend pero no se usa en el control automático (puedes agregarlo después si quieres)

2. **El MOC3010 controla cargas AC** - Ten cuidado con las conexiones de alta tensión

3. **Los LEDs indican estado:**
   - LED Rojo parpadeando lento = Sistema funcionando
   - LED Azul encendido = Ventilador/lámpara activo
   - LED Rojo parpadeando rápido = Error de conexión

4. **Timestamp**: Como el ESP32 no tiene RTC, usa "uptime" como timestamp. El backend lo reemplaza con la hora real del servidor.

## ✅ Checklist

- [ ] Librerías instaladas (PubSubClient, ArduinoJson)
- [ ] `config.h` editado con WiFi y MQTT broker
- [ ] Backend corriendo en PC
- [ ] Código compilado sin errores
- [ ] Código subido al ESP32
- [ ] Serial Monitor abierto (115200 baud)
- [ ] WiFi conectado
- [ ] MQTT conectado
- [ ] Telemetría enviándose cada 5 segundos
- [ ] Dashboard mostrando datos reales

¡Listo! Tu ESP32 con BME280 ahora está integrado al sistema IoT completo 🌱
