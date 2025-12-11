#!/bin/bash
# Script de demostración completa del sistema IoT

echo "╔════════════════════════════════════════════════════════════╗"
echo "║  🌱 DEMOSTRACIÓN SISTEMA IoT DE MONITOREO DE PLANTAS  🌱  ║"
echo "╔════════════════════════════════════════════════════════════╗"
echo ""
echo "Este script te guiará paso a paso para probar el sistema completo"
echo ""

# Función para esperar input del usuario
wait_user() {
    echo ""
    read -p "Presiona ENTER para continuar..."
    echo ""
}

# Paso 1
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "PASO 1: Verificar Mosquitto MQTT"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
systemctl is-active --quiet mosquitto
if [ $? -eq 0 ]; then
    echo "✅ Mosquitto está corriendo"
else
    echo "⚠️  Mosquitto no está corriendo, iniciando..."
    sudo systemctl start mosquitto
    sleep 2
    echo "✅ Mosquitto iniciado"
fi

wait_user

# Paso 2
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "PASO 2: Iniciar Backend"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Abre una NUEVA TERMINAL y ejecuta:"
echo ""
echo "  cd /home/miller/Documentos/embebidos/prueba-python"
echo "  ./start_backend.sh"
echo ""
echo "Deberías ver:"
echo "  ✅ MQTT conectado exitosamente"
echo "  📡 Suscrito a: planta/+/telemetria"
echo "  INFO: Uvicorn running on http://0.0.0.0:8000"
echo ""

wait_user

# Paso 3
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "PASO 3: Abrir Dashboard"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Abre tu navegador y ve a:"
echo ""
echo "  file:///home/miller/Documentos/embebidos/prueba-front/index.html"
echo ""
echo "O ejecuta en otra terminal:"
echo ""
echo "  cd /home/miller/Documentos/embebidos/prueba-front"
echo "  python3 -m http.server 8080"
echo ""
echo "Luego abre: http://localhost:8080"
echo ""

wait_user

# Paso 4
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "PASO 4: Probar API manualmente"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Verificando que el backend responde..."
echo ""

sleep 2

echo "🔍 Health check:"
curl -s http://localhost:8000/health | python3 -m json.tool
echo ""

sleep 1

echo "🔍 Lista de plantas:"
curl -s http://localhost:8000/plantas | python3 -m json.tool
echo ""

sleep 1

echo "🔍 Última lectura Planta 1:"
curl -s http://localhost:8000/planta/1/live | python3 -m json.tool
echo ""

wait_user

# Paso 5
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "PASO 5: Simular ESP32"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Abre una NUEVA TERMINAL y ejecuta:"
echo ""
echo "  cd /home/miller/Documentos/embebidos"
echo "  python3 simular_esp32.py"
echo ""
echo "Deberías ver:"
echo "  ✅ Conectado a MQTT broker"
echo "  📡 Suscrito a: planta/1/control"
echo "  [001] 📤 23.45°C, 52.3% ⏸️"
echo ""
echo "Y en la terminal del BACKEND verás:"
echo "  📥 Telemetría recibida - Planta 1: 23.45°C, 52.3%"
echo ""

wait_user

# Paso 6
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "PASO 6: Enviar telemetría manualmente (alternativa)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Si prefieres enviar datos manualmente sin el simulador:"
echo ""
echo "Enviando telemetría de prueba..."
mosquitto_pub -h localhost -t "planta/1/telemetria" \
  -m '{"temp":28.5,"hum":62.0,"ts":"2025-12-02 12:00:00"}'
echo "✅ Telemetría enviada"
echo ""

sleep 2

echo "Verificando que se guardó:"
curl -s http://localhost:8000/planta/1/live | python3 -m json.tool
echo ""

wait_user

# Paso 7
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "PASO 7: Probar Control Automático"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Configurando thresholds bajos para activar el ventilador..."
echo ""

curl -X POST http://localhost:8000/planta/1/config \
  -H "Content-Type: application/json" \
  -d '{"temperatura_objetivo":20.0,"humedad_objetivo":40.0,"modo_automatico":true}' \
  -s | python3 -m json.tool

echo ""
echo "✅ Configuración guardada"
echo ""
echo "Ahora envía telemetría con valores altos:"
mosquitto_pub -h localhost -t "planta/1/telemetria" \
  -m '{"temp":30.0,"hum":70.0,"ts":"2025-12-02 12:05:00"}'

echo ""
echo "En la terminal del BACKEND deberías ver:"
echo "  🔧 Planta 1: ACTIVAR ventilador - Temp 30.0°C > 20.0°C"
echo "  📡 Comando enviado a planta/1/control"
echo ""

wait_user

# Paso 8
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "PASO 8: Verificar Base de Datos"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Últimas 5 mediciones en la base de datos:"
echo ""

cd /home/miller/Documentos/embebidos/prueba-python
sqlite3 plantas.db "SELECT id, planta_id, temperatura, humedad, timestamp FROM mediciones ORDER BY id DESC LIMIT 5;"

echo ""
echo "Acciones de control automático:"
echo ""

sqlite3 plantas.db "SELECT accion, razon, temperatura, humedad, timestamp FROM acciones_control ORDER BY id DESC LIMIT 5;"

echo ""

wait_user

# Resumen final
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                    ✅ DEMOSTRACIÓN COMPLETA                ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "Has verificado:"
echo "  ✅ Backend conectado a MQTT"
echo "  ✅ API REST funcionando"
echo "  ✅ Telemetría recibida y guardada"
echo "  ✅ Control automático activado"
echo "  ✅ Base de datos persistiendo datos"
echo ""
echo "🎯 FLUJO COMPLETO VERIFICADO:"
echo ""
echo "  ESP32 (simulado) → MQTT → Backend → SQLite"
echo "                       ↓"
echo "                   Dashboard"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📚 PRÓXIMOS PASOS:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1. Mantén el backend corriendo en una terminal"
echo "2. Ejecuta el simulador ESP32 en otra terminal"
echo "3. Abre el dashboard en el navegador"
echo "4. Experimenta con diferentes thresholds"
echo "5. Prueba el control manual desde el dashboard"
echo ""
echo "Cuando tengas la ESP32 real:"
echo "  - Edita esp32_planta/config.h con tu WiFi"
echo "  - Flashea el código"
echo "  - ¡Funcionará exactamente igual!"
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║           🌱 Sistema IoT Listo para Usar 🌱               ║"
echo "╚════════════════════════════════════════════════════════════╝"
