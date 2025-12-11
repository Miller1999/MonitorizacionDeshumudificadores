/*
 * Archivo de configuración para ESP32 - Sistema de Plantas IoT
 * Adaptado para BME280
 * 
 * IMPORTANTE: Actualiza estos valores según tu configuración
 */

#ifndef CONFIG_H
#define CONFIG_H

// ======================================
// Configuración WiFi
// ======================================
#define WIFI_SSID "FAMILIA MANQUILLO_2.4"           // Nombre de tu red WiFi
#define WIFI_PASSWORD "34541319"   // Contraseña de tu WiFi

// ======================================
// Configuración MQTT
// ======================================
#define MQTT_BROKER "192.168.1.66"     // IP de tu PC Linux con Mosquitto
#define MQTT_PORT 1883                      // Puerto del broker MQTT

// ======================================
// Identificación de Planta
// ======================================
#define PLANTA_ID 1                         // ID único de esta planta (1 o 2)

// ======================================
// Intervalos de Tiempo (milisegundos)
// ======================================
#define TELEMETRY_INTERVAL 5000             // Publicar telemetría cada 5 segundos
#define RECONNECT_INTERVAL 5000             // Intentar reconexión cada 5 segundos

// ======================================
// Configuración de Hardware
// ======================================
// Pines ya definidos en el archivo principal:
// - BME280 I2C: SDA=GPIO21, SCL=GPIO22
// - LED Rojo: GPIO5 (estado de conexión)
// - LED Azul: GPIO23 (ventilador/lámpara activo)
// - MOC3010 (TRIAC): GPIO17 (control de lámpara/ventilador)

// ======================================
// Notas de Hardware
// ======================================
// Tu ESP32 tiene:
// - Sensor BME280 en dirección I2C 0x76
// - MOC3010 + TRIAC para control de AC (lámpara/ventilador)
// - LEDs indicadores de estado
//
// El MOC3010 controla un TRIAC que puede manejar cargas AC
// como lámparas incandescentes o ventiladores AC

#endif // CONFIG_H
