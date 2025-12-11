# Sistema de Monitoreo y Control de Plantas IoT

Sistema completo de monitoreo y control de plantas usando ESP32, MQTT, SQLite y FastAPI.

## 📋 Características

- ✅ **Telemetría en tiempo real** desde sensores ESP32 (DHT22)
- ✅ **Comunicación MQTT** bidireccional
- ✅ **Persistencia de datos** con SQLite
- ✅ **API REST** completa con FastAPI
- ✅ **Dashboard web** con gráficos en tiempo real
- ✅ **Control automático** basado en thresholds
- ✅ **Control manual** del ventilador
- ✅ **Estadísticas** y históricos

## 🏗️ Arquitectura

```
┌─────────────┐         MQTT          ┌──────────────┐
│   ESP32     │ ◄──────────────────► │   PC Linux   │
│  + DHT22    │   planta/X/telemetria │  + Mosquitto │
│  + Relay    │   planta/X/control    │  + FastAPI   │
└─────────────┘                        │  + SQLite    │
                                       └──────────────┘
                                              │
                                              │ HTTP
                                              ▼
                                       ┌──────────────┐
                                       │   Dashboard  │
                                       │   (Browser)  │
                                       └──────────────┘
```

## 📁 Estructura del Proyecto

```
embebidos/
├── esp32_planta/
│   ├── esp32_planta.ino      # Firmware ESP32
│   ├── config.h              # Configuración WiFi/MQTT
│   └── README.md             # Instrucciones ESP32
│
├── prueba-python/
│   ├── app.py                # Backend FastAPI
│   ├── database.py           # Módulo SQLite

```
# Sistema de Monitoreo y Control de Plantas IoT

Proyecto que integra ESP32 (sensores y actuadores), un broker MQTT, un backend en Python (FastAPI + SQLite) y un dashboard web.
# Sistema de Monitoreo y Control de Plantas IoT

Proyecto que integra ESP32 (sensores y actuadores), un broker MQTT, un backend en Python (FastAPI + SQLite) y un dashboard web.

Este README está pensado para ser el `README.md` del repositorio Git y contiene secciones para:

- Desarrollo y pruebas en Linux (PC/VM)
- Despliegue en LicheeRV Nano (imagen Buildroot / ambiente RISC-V)

----

----

## Evidencia: servidores frontend + backend en ejecución

La siguiente imagen muestra el sistema con el backend y el frontend funcionando (captura del navegador y la consola del servidor):

![Sistema corriendo](./image.png)

_Figura:_ Backend (Flask/FastAPI) escuchando en `:8000` y dashboard servido correctamente.

----

## `app_ll.py` — adaptación para LicheeRV Nano

El archivo `prueba-python/app_ll.py` es la versión adaptada del backend que se creó para ejecutarse en la LicheeRV Nano con un footprint reducido. Cambios y motivos principales:

- Reemplazo de FastAPI/uvicorn por **Flask** en `app_ll.py` para reducir dependencias y simplificar el arranque en entornos Buildroot con soporte limitado de paquetes Python.
- Sirve el frontend estático desde `../prueba-front` usando `Flask.send_from_directory`, por lo que no hace falta un servidor HTTP adicional.
- Conexión MQTT configurada a `localhost` (suponiendo que Mosquitto corre en la misma tarjeta LicheeRV).
- Mantiene la lógica de persistencia en SQLite vía `database.py` y la lógica de control en `control_logic.py`.
- El arranque es sencillo: `python3 app_ll.py` (no requiere `uvicorn` ni `--reload`).

Recomendación para deploy en LicheeRV:

```bash
# copiar /opt/planta/prueba-python
cd /opt/planta/prueba-python
python3 -m venv /opt/planta-venv
source /opt/planta-venv/bin/activate
pip install paho-mqtt
# (si deseas instalar dependencias adicionales, hacerlo aquí)
nohup python3 app_ll.py &
```

Si quieres, puedo añadir un `systemd` unit file basado en `app_ll.py` para el arranque automático en la LicheeRV Nano.
## Contenido rápido

- `esp32_planta/` - Firmware ESP32 (Arduino)
- `prueba-python/` - Backend FastAPI, base de datos SQLite y scripts de inicio
- `prueba-front/` - Dashboard web (HTML/JS)
- `archivo_local` - Configuración Buildroot personalizada para LicheeRV (imagen mínima)

----

## Requisitos (Linux - desarrollo)

- Python 3.8+ (preferible 3.10+)
- pip
- mosquitto (broker MQTT)
- arduino-cli o Arduino IDE para flashear ESP32
- sqlite3 (opcional para inspeccionar DB)

Instalación mínima en Debian/Ubuntu:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip mosquitto sqlite3
```

----

## Inicio rápido (Linux)

1) Clona el repo:

```bash
git clone <url-del-repo>
cd embebidos
```

2) Iniciar Mosquitto (broker local):

```bash
sudo systemctl enable --now mosquitto
sudo systemctl status mosquitto
```

3) Backend (virtualenv recomendado):

```bash
cd prueba-python
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
./start_backend.sh
# el backend por defecto escucha en http://0.0.0.0:8000
```

4) Frontend (servidor estático):

```bash
cd ../prueba-front
python3 -m http.server 8080
# abrir: http://<tu-ip>:8080
```

5) Flashear y configurar ESP32:

- Edita `esp32_planta/config.h` para poner `WIFI_SSID`, `WIFI_PASSWORD` y `MQTT_BROKER` (IP del broker).
- Abre `esp32_planta/esp32_planta.ino` en Arduino IDE o usa `arduino-cli` para compilar y flashear.

----

## Despliegue en LicheeRV Nano (producción)

Este repo incluye instrucciones y una configuración de Buildroot (`archivo_local`) para generar una imagen mínima con Python, SQLite y utilidades necesarias.

Resumen de pasos:

1. Preparar Buildroot en una máquina de compilación x86_64 (o RISC-V si dispone): sigue la guía de Buildroot oficial.

2. Copia `archivo_local` al árbol de Buildroot como `.config` o úsalo como base (se comentó/desactivó paquetes innecesarios para ahorrar espacio).

3. Construir la imagen (ejemplo):

```bash
# en el directorio de buildroot
# usa la configuración personalizada
# make BR2_DEFCONFIG=/ruta/a/archivo_local
make -j$(nproc)
```

4. Grabar la imagen en la tarjeta SD (identifica el dispositivo correcto `/dev/sdX`):

```bash
sudo dd if=output/images/sdcard.img of=/dev/sdX bs=4M status=progress conv=fsync
sync
```

5. Primer arranque: configura red y activa servicios críticos (si no están preconfigurados):

 - Habilitar OpenSSH (si lo deseas): `systemctl enable --now ssh` o instalar `openssh-server` si falta.
 - Instalar paquetes pip que no estén en Buildroot (ej. `fastapi`, `uvicorn`, `pydantic`) mediante un entorno virtual instalado en el usuario root o servicio systemd que los active al inicio.

Ejemplo (post-boot) para instalar dependencias Python en el dispositivo:

```bash
# en LicheeRV (si dispone de pip)
python3 -m venv /opt/planta-venv
source /opt/planta-venv/bin/activate
pip install fastapi uvicorn paho-mqtt pydantic
# copiar carpeta prueba-python a /opt/planta && configurar systemd
```

6. Configurar servicios systemd para backend y servidor estático (ejemplo de nombre `fastapi-plants.service`).

----

## Notas sobre `archivo_local` (Buildroot)

- El archivo `archivo_local` fue modificado para desactivar componentes de GUI (Qt5), multimedia (ffmpeg, alsa), debugging pesado y paquetes no necesarios, reduciendo la imagen y tiempo de compilación.
- Aun así se mantienen: `python3`, `sqlite3`, `mosquitto` (opcional según tu build), `openssh` y utilidades básicas.
- Verifica las variables de red y el servicio mosquitto en la imagen final.

----

## Comprobaciones y troubleshooting rápidas

- Verificar que Mosquitto está corriendo (Linux/LicheeRV):

```bash
sudo systemctl status mosquitto
mosquitto_sub -h localhost -t 'planta/#' -v
```

- Probar publicar telemetría simulada:

```bash
mosquitto_pub -h <broker_ip> -t "planta/1/telemetria" -m '{"temp":28.5,"hum":62.0,"ts":"2025-01-01 14:30:00"}'
```

- Ver logs del backend (systemd/journal o salida de `uvicorn`):

```bash
journalctl -u fastapi-plants -f
# o si arrancas manualmente:
source .venv/bin/activate
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

----

## Estructura recomendada para Git

- Añadir `.gitignore` (recomendado) para evitar subir virtualenvs, imágenes y DBs:

```
*.pyc
__pycache__/
.venv/
planta.db
plantas.db
output/  # buildroot output
*.img
```

----

La imagen se encuentra en https://drive.google.com/file/d/1HVpTJxlS6YPo_hN2oXQ2BQ_QgdP0QA34/view?usp=sharing

