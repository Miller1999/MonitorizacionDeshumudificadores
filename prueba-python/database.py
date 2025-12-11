"""
Módulo de base de datos SQLite para el sistema de monitoreo de plantas.
Maneja la persistencia de mediciones, configuraciones y datos de plantas.
"""

import sqlite3
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from contextlib import contextmanager


DB_PATH = "plantas.db"


@contextmanager
def get_db_connection():
    """Context manager para conexiones a la base de datos."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Permite acceso por nombre de columna
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def init_database():
    """Inicializa la base de datos con el esquema completo."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Tabla de plantas
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS plantas (
                id INTEGER PRIMARY KEY,
                nombre TEXT NOT NULL,
                ubicacion TEXT,
                activa BOOLEAN DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Tabla de mediciones (telemetría)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mediciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                planta_id INTEGER NOT NULL,
                temperatura REAL NOT NULL,
                humedad REAL NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (planta_id) REFERENCES plantas(id)
            )
        """)
        
        # Índice para consultas rápidas por planta y fecha
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_planta_timestamp 
            ON mediciones(planta_id, timestamp DESC)
        """)
        
        # Tabla de configuraciones
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS configuraciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                planta_id INTEGER NOT NULL,
                temperatura_objetivo REAL,
                humedad_objetivo REAL,
                ventilador_activo BOOLEAN DEFAULT 0,
                modo_automatico BOOLEAN DEFAULT 1,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (planta_id) REFERENCES plantas(id)
            )
        """)
        
        # Tabla de acciones de control (historial)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS acciones_control (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                planta_id INTEGER NOT NULL,
                accion TEXT NOT NULL,
                razon TEXT,
                temperatura REAL,
                humedad REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (planta_id) REFERENCES plantas(id)
            )
        """)
        
        print("✓ Base de datos inicializada correctamente")


def insert_planta(planta_id: int, nombre: str, ubicacion: str = None) -> bool:
    """Inserta una nueva planta."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT OR REPLACE INTO plantas (id, nombre, ubicacion) VALUES (?, ?, ?)",
                (planta_id, nombre, ubicacion)
            )
        return True
    except Exception as e:
        print(f"Error insertando planta: {e}")
        return False


def get_plantas() -> List[Dict]:
    """Obtiene todas las plantas activas."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM plantas WHERE activa = 1 ORDER BY id")
        rows = cursor.fetchall()
        return [dict(row) for row in rows]


def insert_medicion(planta_id: int, temperatura: float, humedad: float, 
                   timestamp: str = None) -> bool:
    """Inserta una nueva medición de telemetría."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            if timestamp:
                cursor.execute(
                    "INSERT INTO mediciones (planta_id, temperatura, humedad, timestamp) VALUES (?, ?, ?, ?)",
                    (planta_id, temperatura, humedad, timestamp)
                )
            else:
                cursor.execute(
                    "INSERT INTO mediciones (planta_id, temperatura, humedad) VALUES (?, ?, ?)",
                    (planta_id, temperatura, humedad)
                )
        return True
    except Exception as e:
        print(f"Error insertando medición: {e}")
        return False


def get_mediciones(planta_id: int, limit: int = 100, dias: int = None) -> List[Dict]:
    """
    Obtiene mediciones de una planta.
    
    Args:
        planta_id: ID de la planta
        limit: Número máximo de registros
        dias: Filtrar últimos N días (opcional)
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        if dias:
            cursor.execute("""
                SELECT temperatura as temp, humedad as hum, 
                       strftime('%Y-%m-%d %H:%M:%S', timestamp) as fecha
                FROM mediciones
                WHERE planta_id = ? 
                  AND timestamp >= datetime('now', '-' || ? || ' days')
                ORDER BY timestamp DESC
                LIMIT ?
            """, (planta_id, dias, limit))
        else:
            cursor.execute("""
                SELECT temperatura as temp, humedad as hum,
                       strftime('%Y-%m-%d %H:%M:%S', timestamp) as fecha
                FROM mediciones
                WHERE planta_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (planta_id, limit))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]


def get_ultima_medicion(planta_id: int) -> Optional[Dict]:
    """Obtiene la última medición de una planta."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT temperatura as temp, humedad as hum,
                   strftime('%Y-%m-%d %H:%M:%S', timestamp) as ts
            FROM mediciones
            WHERE planta_id = ?
            ORDER BY timestamp DESC
            LIMIT 1
        """, (planta_id,))
        
        row = cursor.fetchone()
        return dict(row) if row else None


def insert_configuracion(planta_id: int, temperatura_objetivo: float = None,
                        humedad_objetivo: float = None, 
                        ventilador_activo: bool = False,
                        modo_automatico: bool = True) -> bool:
    """Inserta una nueva configuración para una planta."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO configuraciones 
                (planta_id, temperatura_objetivo, humedad_objetivo, ventilador_activo, modo_automatico)
                VALUES (?, ?, ?, ?, ?)
            """, (planta_id, temperatura_objetivo, humedad_objetivo, 
                  ventilador_activo, modo_automatico))
        return True
    except Exception as e:
        print(f"Error insertando configuración: {e}")
        return False


def get_configuracion_actual(planta_id: int) -> Optional[Dict]:
    """Obtiene la configuración más reciente de una planta."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT temperatura_objetivo, humedad_objetivo, 
                   ventilador_activo, modo_automatico
            FROM configuraciones
            WHERE planta_id = ?
            ORDER BY timestamp DESC
            LIMIT 1
        """, (planta_id,))
        
        row = cursor.fetchone()
        return dict(row) if row else None


def insert_accion_control(planta_id: int, accion: str, razon: str = None,
                         temperatura: float = None, humedad: float = None) -> bool:
    """Registra una acción de control automático."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO acciones_control 
                (planta_id, accion, razon, temperatura, humedad)
                VALUES (?, ?, ?, ?, ?)
            """, (planta_id, accion, razon, temperatura, humedad))
        return True
    except Exception as e:
        print(f"Error insertando acción de control: {e}")
        return False


def get_estadisticas(planta_id: int, dias: int = 7) -> Optional[Dict]:
    """Calcula estadísticas de una planta en los últimos N días."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                COUNT(*) as total_mediciones,
                AVG(temperatura) as temp_promedio,
                MIN(temperatura) as temp_minima,
                MAX(temperatura) as temp_maxima,
                AVG(humedad) as hum_promedio,
                MIN(humedad) as hum_minima,
                MAX(humedad) as hum_maxima
            FROM mediciones
            WHERE planta_id = ?
              AND timestamp >= datetime('now', '-' || ? || ' days')
        """, (planta_id, dias))
        
        row = cursor.fetchone()
        return dict(row) if row else None


def limpiar_mediciones_antiguas(dias: int = 30) -> int:
    """Elimina mediciones más antiguas que N días."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM mediciones
            WHERE timestamp < datetime('now', '-' || ? || ' days')
        """, (dias,))
        return cursor.rowcount


if __name__ == "__main__":
    # Test básico del módulo
    print("Inicializando base de datos...")
    init_database()
    
    print("\nInsertando plantas de prueba...")
    insert_planta(1, "Planta A", "Sala de estar")
    insert_planta(2, "Planta B", "Cocina")
    
    print("\nPlantas registradas:")
    for planta in get_plantas():
        print(f"  - {planta['nombre']} (ID: {planta['id']})")
    
    print("\n✓ Módulo de base de datos funcionando correctamente")
