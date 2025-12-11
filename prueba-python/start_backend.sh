#!/bin/bash
# Script de inicio para el backend del sistema de plantas IoT

echo "=========================================="
echo "  Sistema de Monitoreo de Plantas IoT"
echo "  Iniciando Backend..."
echo "=========================================="

# Navegar al directorio del proyecto
cd "$(dirname "$0")"

# Activar entorno virtual si existe
if [ -d "venv" ]; then
    echo "✓ Activando entorno virtual..."
    source venv/bin/activate
else
    echo "⚠️  Advertencia: No se encontró entorno virtual"
fi

# Verificar que la base de datos existe
if [ ! -f "plantas.db" ]; then
    echo "⚠️  Base de datos no encontrada, inicializando..."
    python3 init_db.py
fi

# Iniciar servidor
echo "🚀 Iniciando servidor FastAPI en http://localhost:8000"
echo "📡 MQTT broker: localhost:1883"
echo ""
echo "Presiona Ctrl+C para detener el servidor"
echo "=========================================="
echo ""

uvicorn app:app --host 0.0.0.0 --port 8000 --reload
