# 🔧 Guía Rápida: ESP32 con BME280

## Tu Hardware

![ESP32 con BME280](/home/miller/.gemini/antigravity/brain/1806beea-79ba-47de-9e92-18c0dc0dbf43/uploaded_image_0_1764699734393.jpg)

**Componentes detectados:**
- ESP32 DevKit
- Sensor BME280 (I2C)
- LED Rojo (GPIO 5)
- LED Azul (GPIO 23)
- MOC3010 + TRIAC (GPIO 17)

---

## ⚡ Inicio Rápido

### 1. Instalar Librerías

Solo necesitas instalar 2 librerías nuevas (BME280 ya la tienes):

**En Arduino IDE → Library Manager:**
- `PubSubClient` by Nick O'Leary
- `ArduinoJson` by Benoit Blanchon (v6.x)

### 2. Configurar WiFi y MQTT

Edita `config.h`:

```cpp
#define WIFI_SSID "TU_WIFI"
#define WIFI_PASSWORD "TU_PASSWORD"
#define MQTT_BROKER "192.168.1.XXX"  // IP de tu PC
#define PLANTA_ID 1
```

**Obtener IP de tu PC:**
```bash
hostname -I
```

### 3. Flashear

1. Abre `esp32_planta.ino` en Arduino IDE
2. Selecciona placa: `ESP32 Dev Module`
3. Selecciona puerto: `/dev/ttyUSB0` (o el que corresponda)
4. Click en **Upload** (→)
5. Abre Serial Monitor (115200 baud)

---

## 📊 Qué Hace el Código

### Diferencias con tu código original:

| Tu Código Original | Nuevo Código IoT |
|-------------------|------------------|
| Solo lectura local | Envía datos por MQTT |
| Control local (if temp > 24) | Control remoto desde dashboard |
| Sin WiFi | Con WiFi y MQTT |
| Solo Serial Monitor | Serial + Dashboard web |
| Threshold fijo (24°C) | Threshold configurable desde UI |

### Lo que se mantiene igual:

✅ Sensor BME280 en I2C (21, 22)  
✅ LED Rojo en GPIO 5  
✅ LED Azul en GPIO 23  
✅ MOC3010 en GPIO 17  
✅ Lectura de temperatura y humedad  

---

## 🎯 Flujo del Sistema

```
ESP32 (BME280)
    │
    │ Lee cada 5s: temp, hum, presión
    ▼
Publica MQTT
    │
    ▼
Backend (PC Linux)
    │
    ├─► Guarda en SQLite
    ├─► Muestra en Dashboard
    └─► Evalúa: temp > threshold?
            │
            │ Si SÍ
            ▼
        Publica comando MQTT
            │
            ▼
        ESP32 recibe
            │
            ▼
        Activa GPIO17 (MOC3010)
            │
            ▼
        TRIAC activa lámpara/ventilador
```

---

## 🔍 Verificación Rápida

### En Serial Monitor deberías ver:

```
✓ WiFi conectado
  IP: 192.168.1.XXX
✓ Sensor BME280 encontrado
Conectando a MQTT broker... ✓ Conectado
📡 Suscrito a: planta/1/control

📤 Telemetría: 23.5°C, 55.2%, 1013.2hPa
📤 Telemetría: 23.6°C, 55.4%, 1013.3hPa
```

### En el Dashboard verás:

- Gráfico actualizándose con datos reales
- Temperatura y humedad de tu sensor
- Puedes configurar thresholds
- Puedes activar/desactivar manualmente

---

## 🎮 Probar Control

### Automático:
1. En dashboard, configura temperatura objetivo: `22.0`
2. Si tu sensor lee > 22°C, el MOC3010 se activará automáticamente
3. LED azul se encenderá
4. En Serial verás: `🔧 Lámpara/Ventilador ACTIVADO`

### Manual:
1. En dashboard, click en botón **🌀 ON**
2. MOC3010 se activa inmediatamente
3. LED azul se enciende

---

## 🐛 Problemas Comunes

**"No se encontró sensor BME280"**
→ Prueba con tu código original primero

**"WiFi desconectado"**
→ Verifica SSID/password, usa red 2.4GHz

**"MQTT Error rc=-2"**
→ Verifica IP del broker, asegúrate que Mosquitto esté corriendo

---

## ✅ Checklist

- [ ] Librerías instaladas
- [ ] `config.h` configurado
- [ ] Backend corriendo en PC
- [ ] Código flasheado
- [ ] WiFi conectado (ver Serial)
- [ ] MQTT conectado (ver Serial)
- [ ] Dashboard mostrando datos

---

## 📝 Código Adaptado

El código nuevo está **100% adaptado a tu hardware**:
- ✅ Usa BME280 (no DHT22)
- ✅ Mantiene tus pines (5, 23, 17)
- ✅ Mantiene I2C en 21, 22
- ✅ Agrega WiFi + MQTT
- ✅ Compatible con tu MOC3010

**No necesitas cambiar ningún cable, solo flashear el nuevo código** 🚀
