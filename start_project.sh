#!/bin/bash

# Colores para output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Directorios
BASE_DIR="/home/miller/Documentos/embebidos"
BACKEND_DIR="$BASE_DIR/prueba-python"
FRONTEND_DIR="$BASE_DIR/prueba-front"

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║    🚀 INICIANDO SISTEMA IOT DE MONITOREO DE PLANTAS 🚀     ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Función de limpieza al salir
cleanup() {
    echo ""
    echo -e "${RED}🛑 Deteniendo servicios...${NC}"
    
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null
        echo "   - Backend detenido"
    fi
    
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null
        echo "   - Frontend detenido"
    fi
    
    if [ ! -z "$SIMULATOR_PID" ]; then
        kill $SIMULATOR_PID 2>/dev/null
        echo "   - Simulador detenido"
    fi
    
    echo -e "${GREEN}✅ Todo cerrado correctamente. ¡Hasta luego!${NC}"
    exit
}

# Capturar Ctrl+C
trap cleanup SIGINT

# 1. Verificar Mosquitto
echo -e "${BLUE}[1/4] Verificando MQTT Broker...${NC}"
if systemctl is-active --quiet mosquitto; then
    echo -e "${GREEN}✅ Mosquitto está corriendo${NC}"
else
    echo -e "${RED}⚠️ Mosquitto no está corriendo. Intentando iniciar...${NC}"
    sudo systemctl start mosquitto
    sleep 2
    if systemctl is-active --quiet mosquitto; then
        echo -e "${GREEN}✅ Mosquitto iniciado correctamente${NC}"
    else
        echo -e "${RED}❌ Error: No se pudo iniciar Mosquitto. Verifica tu instalación.${NC}"
        exit 1
    fi
fi

# 2. Iniciar Backend
echo -e "${BLUE}[2/4] Iniciando Backend (FastAPI)...${NC}"
cd "$BACKEND_DIR"
# Usamos el python del venv si existe, o el del sistema
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi
uvicorn main:app --host 0.0.0.0 --port 8000 > /dev/null 2>&1 &
BACKEND_PID=$!
echo -e "${GREEN}✅ Backend corriendo en segundo plano (PID: $BACKEND_PID)${NC}"
echo "   ➜ API: http://localhost:8000"

# 3. Iniciar Frontend
echo -e "${BLUE}[3/4] Iniciando Servidor Frontend...${NC}"
cd "$FRONTEND_DIR"
python3 -m http.server 8080 > /dev/null 2>&1 &
FRONTEND_PID=$!
echo -e "${GREEN}✅ Frontend corriendo en segundo plano (PID: $FRONTEND_PID)${NC}"
echo "   ➜ Dashboard: http://localhost:8080"

# 4. Iniciar Simulador
echo -e "${BLUE}[4/4] Iniciando Simulador ESP32...${NC}"
cd "$BASE_DIR"
python3 simular_esp32.py > /dev/null 2>&1 &
SIMULATOR_PID=$!
echo -e "${GREEN}✅ Simulador enviando datos (PID: $SIMULATOR_PID)${NC}"

echo ""
echo -e "${GREEN}🎉 ¡SISTEMA COMPLETAMENTE OPERATIVO! 🎉${NC}"
echo ""
echo "📊 Abre tu navegador en: http://localhost:8080"
echo ""
echo -e "${BLUE}ℹ️  Logs del sistema:${NC}"
echo "   - Backend: http://localhost:8000/docs"
echo "   - Datos:   Observa el dashboard"
echo ""
echo -e "${RED}Presiona Ctrl+C para detener todo el sistema${NC}"

# Mantener el script corriendo para que trap funcione
wait
