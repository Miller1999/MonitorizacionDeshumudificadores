#!/usr/bin/env python3
"""
Script de inicialización de la base de datos.
Crea el esquema y datos de prueba para el sistema de monitoreo de plantas.
"""

import database as db
from datetime import datetime, timedelta
import random


def generar_datos_historicos(planta_id: int, dias: int = 60):
    """Genera datos históricos de prueba para una planta."""
    print(f"Generando {dias} días de datos históricos para planta {planta_id}...")
    
    # Valores base según la planta
    base_temp = 22 if planta_id == 1 else 24
    base_hum = 55 if planta_id == 1 else 50
    
    fecha = datetime.now() - timedelta(days=dias)
    
    for i in range(dias * 24):  # Una medición por hora
        temp = round(base_temp + random.uniform(-3, 3), 2)
        hum = round(base_hum + random.uniform(-8, 8), 2)
        timestamp = fecha.strftime("%Y-%m-%d %H:%M:%S")
        
        db.insert_medicion(planta_id, temp, hum, timestamp)
        fecha += timedelta(hours=1)
    
    print(f"  ✓ {dias * 24} mediciones generadas")


def main():
    print("=" * 60)
    print("INICIALIZACIÓN DE BASE DE DATOS - Sistema de Plantas IoT")
    print("=" * 60)
    
    # 1. Crear esquema
    print("\n[1/4] Creando esquema de base de datos...")
    db.init_database()
    
    # 2. Insertar plantas
    print("\n[2/4] Insertando plantas de ejemplo...")
    db.insert_planta(1, "Planta A", "Sala de estar")
    db.insert_planta(2, "Planta B", "Cocina")
    print("  ✓ 2 plantas insertadas")
    
    # 3. Generar datos históricos
    print("\n[3/4] Generando datos históricos de prueba...")
    generar_datos_historicos(1, dias=60)
    generar_datos_historicos(2, dias=60)
    
    # 4. Insertar configuraciones iniciales
    print("\n[4/4] Insertando configuraciones iniciales...")
    db.insert_configuracion(1, temperatura_objetivo=25.0, humedad_objetivo=60.0)
    db.insert_configuracion(2, temperatura_objetivo=26.0, humedad_objetivo=55.0)
    print("  ✓ Configuraciones iniciales creadas")
    
    # Resumen
    print("\n" + "=" * 60)
    print("RESUMEN")
    print("=" * 60)
    
    plantas = db.get_plantas()
    for planta in plantas:
        print(f"\n📊 {planta['nombre']} (ID: {planta['id']})")
        print(f"   Ubicación: {planta['ubicacion']}")
        
        stats = db.get_estadisticas(planta['id'], dias=60)
        if stats and stats['total_mediciones'] > 0:
            print(f"   Mediciones: {stats['total_mediciones']}")
            print(f"   Temperatura: {stats['temp_minima']:.1f}°C - {stats['temp_maxima']:.1f}°C (avg: {stats['temp_promedio']:.1f}°C)")
            print(f"   Humedad: {stats['hum_minima']:.1f}% - {stats['hum_maxima']:.1f}% (avg: {stats['hum_promedio']:.1f}%)")
        
        config = db.get_configuracion_actual(planta['id'])
        if config:
            print(f"   Config: Temp objetivo {config['temperatura_objetivo']}°C, Hum objetivo {config['humedad_objetivo']}%")
    
    print("\n" + "=" * 60)
    print("✅ Base de datos inicializada correctamente")
    print("=" * 60)
    print("\nPuedes verificar con: sqlite3 plantas.db \"SELECT COUNT(*) FROM mediciones;\"")


if __name__ == "__main__":
    main()
