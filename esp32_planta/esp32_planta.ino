/*
 * Sistema de Monitoreo de Plantas IoT - ESP32 con BME280
 * 
 * Hardware:
 * - ESP32 DevKit
 * - Sensor BME280 (I2C: SDA=21, SCL=22)
 * - LED Rojo: GPIO 5
 * - LED Azul: GPIO 23
 * - MOC3010 + TRIAC: GPIO 17 (control de lámpara/ventilador)
 * 
 * Funcionalidades:
 * - Lectura de sensor BME280 (temperatura, humedad, presión)
 * - Publicación de telemetría vía MQTT
 * - Suscripción a comandos de control
 * - Control de lámpara/ventilador por MOC3010
 * - LEDs de estado
 * 
 * Versión: 2.0.0 - Adaptado para BME280
 */

#include <WiFi.h>
#include <PubSubClient.h>
#include <Wire.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_BME280.h>
#include <ArduinoJson.h>
#include "config.h"

// ======================================
// Configuración de Pines
// ======================================
#define LED_ROJO 5          // GPIO5 - LED rojo (estado)
#define LED_AZUL 23         // GPIO23 - LED azul (ventilador activo)
#define MOC_PIN 17          // GPIO17 - Control MOC3010 (TRIAC)
#define SDA_PIN 21          // GPIO21 - I2C SDA
#define SCL_PIN 22          // GPIO22 - I2C SCL

// ======================================
// Objetos Globales
// ======================================
WiFiClient espClient;
PubSubClient mqttClient(espClient);
Adafruit_BME280 bme;

// ======================================
// Variables Globales
// ======================================
unsigned long lastTelemetry = 0;
unsigned long lastReconnect = 0;
unsigned long lastBlink = 0;
bool fanState = false;
bool ledState = false;

// Topics MQTT
String telemetryTopic = String("planta/") + String(PLANTA_ID) + "/telemetria";
String controlTopic = String("planta/") + String(PLANTA_ID) + "/control";

// ======================================
// Funciones de Conexión WiFi
// ======================================

void setup_wifi() {
  delay(10);
  Serial.println();
  Serial.print("Conectando a WiFi: ");
  Serial.println(WIFI_SSID);
  
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 30) {
    delay(500);
    Serial.print(".");
    // Parpadeo LED rojo durante conexión
    digitalWrite(LED_ROJO, !digitalRead(LED_ROJO));
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println();
    Serial.println("✓ WiFi conectado");
    Serial.print("  IP: ");
    Serial.println(WiFi.localIP());
    Serial.print("  RSSI: ");
    Serial.print(WiFi.RSSI());
    Serial.println(" dBm");
    digitalWrite(LED_ROJO, HIGH); // LED rojo fijo = conectado
  } else {
    Serial.println();
    Serial.println("✗ Error: No se pudo conectar a WiFi");
    digitalWrite(LED_ROJO, LOW);
  }
}

// ======================================
// Funciones MQTT
// ======================================

void callback(char* topic, byte* payload, unsigned int length) {
  Serial.print("📥 Mensaje recibido [");
  Serial.print(topic);
  Serial.print("]: ");
  
  // Convertir payload a string
  String message = "";
  for (int i = 0; i < length; i++) {
    message += (char)payload[i];
  }
  Serial.println(message);
  
  // Parsear JSON
  StaticJsonDocument<256> doc;
  DeserializationError error = deserializeJson(doc, message);
  
  if (error) {
    Serial.print("✗ Error parseando JSON: ");
    Serial.println(error.c_str());
    return;
  }
  
  // Procesar comando de ventilador/lámpara
  if (doc.containsKey("ventilador")) {
    bool newFanState = doc["ventilador"];
    setFan(newFanState);
    
    Serial.print("🔧 Lámpara/Ventilador ");
    Serial.println(newFanState ? "ACTIVADO" : "DESACTIVADO");
  }
}

void reconnect_mqtt() {
  // No intentar reconectar muy frecuentemente
  if (millis() - lastReconnect < 5000) {
    return;
  }
  lastReconnect = millis();
  
  if (!mqttClient.connected()) {
    Serial.print("Conectando a MQTT broker...");
    
    String clientId = "ESP32_BME280_Planta_" + String(PLANTA_ID);
    
    if (mqttClient.connect(clientId.c_str())) {
      Serial.println(" ✓ Conectado");
      
      // Suscribirse al topic de control
      mqttClient.subscribe(controlTopic.c_str(), 1);
      Serial.print("📡 Suscrito a: ");
      Serial.println(controlTopic);
      
      // Publicar mensaje de conexión
      publishStatus("online");
      
    } else {
      Serial.print(" ✗ Error, rc=");
      Serial.println(mqttClient.state());
    }
  }
}

// ======================================
// Funciones de Sensores y Actuadores
// ======================================

void setFan(bool state) {
  fanState = state;
  
  if (state) {
    // Activar MOC3010 (TRIAC) y LED azul
    digitalWrite(MOC_PIN, HIGH);
    digitalWrite(LED_AZUL, HIGH);
  } else {
    // Desactivar MOC3010 (TRIAC) y LED azul
    digitalWrite(MOC_PIN, LOW);
    digitalWrite(LED_AZUL, LOW);
  }
  
  // Parpadeo rápido del LED rojo para indicar cambio
  for (int i = 0; i < 3; i++) {
    digitalWrite(LED_ROJO, LOW);
    delay(50);
    digitalWrite(LED_ROJO, HIGH);
    delay(50);
  }
}

void readAndPublishTelemetry() {
  // Leer sensor BME280
  float temperature = bme.readTemperature();
  float humidity = bme.readHumidity();
  float pressure = bme.readPressure() / 100.0F; // Convertir a hPa
  
  // Verificar si las lecturas son válidas
  if (isnan(temperature) || isnan(humidity) || isnan(pressure)) {
    Serial.println("✗ Error leyendo sensor BME280");
    return;
  }
  
  // Crear timestamp simple (uptime en segundos)
  unsigned long uptime = millis() / 1000;
  
  // Crear JSON de telemetría
  StaticJsonDocument<384> doc;
  doc["temp"] = round(temperature * 100) / 100.0; // 2 decimales
  doc["hum"] = round(humidity * 100) / 100.0;     // 2 decimales
  doc["pressure"] = round(pressure * 100) / 100.0; // Presión atmosférica
  doc["ts"] = String("uptime_") + String(uptime);
  doc["planta_id"] = PLANTA_ID;
  doc["fan"] = fanState;
  doc["rssi"] = WiFi.RSSI(); // Señal WiFi
  
  // Serializar a string
  String payload;
  serializeJson(doc, payload);
  
  // Publicar
  if (mqttClient.publish(telemetryTopic.c_str(), payload.c_str(), true)) {
    Serial.print("📤 Telemetría: ");
    Serial.print(temperature);
    Serial.print("°C, ");
    Serial.print(humidity);
    Serial.print("%, ");
    Serial.print(pressure);
    Serial.print("hPa");
    if (fanState) {
      Serial.print(" 🌀");
    }
    Serial.println();
  } else {
    Serial.println("✗ Error publicando telemetría");
  }
}

void publishStatus(const char* status) {
  String statusTopic = String("planta/") + String(PLANTA_ID) + "/status";
  mqttClient.publish(statusTopic.c_str(), status, true);
}

// ======================================
// Setup y Loop
// ======================================

void setup() {
  // Inicializar Serial
  Serial.begin(115200);
  delay(1000);
  
  Serial.println("\n\n");
  Serial.println("========================================");
  Serial.println("  Sistema de Monitoreo de Plantas IoT");
  Serial.println("  ESP32 + BME280 - Planta ID: " + String(PLANTA_ID));
  Serial.println("========================================");
  
  // Configurar pines
  pinMode(LED_ROJO, OUTPUT);
  pinMode(LED_AZUL, OUTPUT);
  pinMode(MOC_PIN, OUTPUT);
  
  // Estado inicial
  digitalWrite(LED_ROJO, LOW);
  digitalWrite(LED_AZUL, LOW);
  digitalWrite(MOC_PIN, LOW);
  
  // Inicializar I2C
  Wire.begin(SDA_PIN, SCL_PIN);
  Serial.println("✓ I2C inicializado (SDA=21, SCL=22)");
  
  // Inicializar sensor BME280
  Serial.println("Buscando sensor BME280...");
  if (!bme.begin(0x76)) {
    Serial.println("✗ No se encontró el sensor BME280 en 0x76");
    Serial.println("  Verifique las conexiones I2C");
    // Parpadeo rápido de error
    while (1) {
      digitalWrite(LED_ROJO, !digitalRead(LED_ROJO));
      delay(200);
    }
  }
  
  Serial.println("✓ Sensor BME280 encontrado correctamente");
  
  // Configurar BME280
  bme.setSampling(Adafruit_BME280::MODE_NORMAL,
                  Adafruit_BME280::SAMPLING_X2,  // Temperatura
                  Adafruit_BME280::SAMPLING_X16, // Presión
                  Adafruit_BME280::SAMPLING_X1,  // Humedad
                  Adafruit_BME280::FILTER_X16,
                  Adafruit_BME280::STANDBY_MS_500);
  
  // Conectar WiFi
  setup_wifi();
  
  // Configurar MQTT
  mqttClient.setServer(MQTT_BROKER, MQTT_PORT);
  mqttClient.setCallback(callback);
  mqttClient.setKeepAlive(60);
  
  Serial.println("✓ Configuración completada");
  Serial.println("========================================\n");
  
  // Test inicial del MOC/TRIAC
  Serial.println("🔧 Test de MOC3010/TRIAC...");
  setFan(true);
  delay(1000);
  setFan(false);
  Serial.println("✓ Test completado\n");
}

void loop() {
  // Mantener conexión WiFi
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("⚠️  WiFi desconectado, reconectando...");
    setup_wifi();
  }
  
  // Mantener conexión MQTT
  if (!mqttClient.connected()) {
    reconnect_mqtt();
  }
  mqttClient.loop();
  
  // Publicar telemetría cada TELEMETRY_INTERVAL
  unsigned long now = millis();
  if (now - lastTelemetry >= TELEMETRY_INTERVAL) {
    lastTelemetry = now;
    
    if (mqttClient.connected()) {
      readAndPublishTelemetry();
    } else {
      Serial.println("⚠️  MQTT desconectado, no se puede publicar");
    }
  }
  
  // Parpadeo del LED rojo para indicar que está vivo (cada 2 segundos)
  if (now - lastBlink >= 2000) {
    lastBlink = now;
    if (WiFi.status() == WL_CONNECTED && mqttClient.connected()) {
      // Parpadeo suave si todo está bien
      ledState = !ledState;
      digitalWrite(LED_ROJO, ledState);
    }
  }
}
