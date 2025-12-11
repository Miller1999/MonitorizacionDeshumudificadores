# 🌿 Sistema de Monitoreo y Control de Plantas IoT - Documentación General

Este documento describe el funcionamiento, arquitectura y uso del sistema IoT para el cuidado de plantas, utilizando ESP32, MQTT, Python (FastAPI) y un Dashboard Web.

---

## 🏗️ Arquitectura del Sistema

El sistema se compone de 4 partes principales que se comunican entre sí:

```mermaid
graph TD
    A[ESP32 / Simulador] -->|MQTT: planta/+/telemetria| B(Mosquitto Broker)
    B -->|MQTT| C[Backend Python]
    C -->|SQLite| D[(Base de Datos)]
    C -->|HTTP API| E[Dashboard Web]
    C -->|MQTT: planta/+/control| B
    B -->|MQTT| A
```

1.  **ESP32 (o Simulador)**: Lee sensores (Temperatura/Humedad) y controla actuadores (Ventilador/Bomba). Publica datos y se suscribe a comandos.
2.  **Mosquitto Broker**: Intermediario de mensajes MQTT.
3.  **Backend (Python/FastAPI)**:
    *   Recibe telemetría vía MQTT.
    *   Guarda datos en base de datos SQLite.
    *   Ejecuta lógica de control automático (si Temp > X, encender Ventilador).
    *   Provee API REST para el Dashboard.
4.  **Dashboard (HTML/JS)**: Visualización en tiempo real y control manual.

---

## 📋 Requisitos Previos

Para ejecutar el sistema necesitas:

*   **Linux** (Ubuntu/Debian recomendado).
*   **Python 3.8+** con `pip`.
*   **Mosquitto MQTT Broker** instalado y corriendo.
    ```bash
    sudo apt install mosquitto mosquitto-clients
    sudo systemctl enable mosquitto
    sudo systemctl start mosquitto
    ```

---

## 🚀 Inicio Rápido (Todo en Uno)

Hemos creado un script maestro que levanta todo el entorno automáticamente.

1.  **Dar permisos de ejecución** (solo la primera vez):
    ```bash
    chmod +x start_project.sh
    ```

2.  **Iniciar el sistema**:
    ```bash
    ./start_project.sh
    ```

Este script:
*   ✅ Verifica que Mosquitto esté corriendo.
*   ✅ Inicia el Backend (API + Cliente MQTT).
*   ✅ Inicia un servidor Web para el Dashboard.
*   ✅ Inicia el Simulador de ESP32 (para pruebas sin hardware).
*   ✅ Abre el Dashboard en tu navegador (si es posible) o te muestra el link.

Para detener todo, simplemente presiona `Ctrl+C` en la terminal donde corre el script.

---

## 🔧 Componentes al Detalle

### 1. Backend (`prueba-python/`)
*   **`main.py`**: Servidor FastAPI y lógica principal.
*   **`database.py`**: Manejo de SQLite (`plantas.db`).
*   **`mqtt_handler.py`**: Gestión de conexión MQTT.

### 2. Frontend (`prueba-front/`)
*   **`index.html`**: Interfaz de usuario.
*   **`app.js`**: Lógica del frontend, gráficas (Chart.js) y comunicación con API.

### 3. Simulador (`simular_esp32.py`)
*   Script de Python que emula una ESP32. Genera datos aleatorios realistas y responde a comandos de control. Útil para desarrollo y pruebas.

### 4. Firmware ESP32 (`esp32_planta/`)
*   Código C++ para Arduino IDE/PlatformIO para el hardware real.
*   Requiere configurar `config.h` con tus credenciales WiFi y la IP de tu servidor.

---

## 🐛 Solución de Problemas Comunes

### "Backend OK, MQTT desconectado" en el Dashboard
*   Significa que el Backend funciona pero no recibe datos.
*   **Solución**: Verifica que el Simulador o la ESP32 estén corriendo y apuntando a la IP correcta del broker MQTT.

### Gráficos vacíos
*   Espera unos segundos. El sistema necesita recibir al menos un dato para graficar.
*   Verifica la consola del navegador (F12) por errores de conexión.

### Error de permisos al ejecutar scripts
*   Asegúrate de dar permisos: `chmod +x nombre_del_script.sh`.

---

## 📡 Endpoints de la API

*   `GET /plantas`: Lista todas las plantas.
*   `GET /planta/{id}/live`: Últimos datos de una planta.
*   `GET /planta/{id}/historico`: Historial de mediciones.
*   `POST /planta/{id}/config`: Configurar thresholds y modo automático.
