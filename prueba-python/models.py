"""
Modelos Pydantic para validación de datos en el sistema de monitoreo de plantas.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class Medicion(BaseModel):
    """Modelo de telemetría desde ESP32."""
    temp: float = Field(..., ge=-50, le=100, description="Temperatura en °C")
    hum: float = Field(..., ge=0, le=100, description="Humedad relativa en %")
    ts: str = Field(..., description="Timestamp en formato YYYY-MM-DD HH:MM:SS")


class Configuracion(BaseModel):
    """Modelo de configuración de planta."""
    temperatura_objetivo: Optional[float] = Field(None, ge=0, le=50, description="Temperatura objetivo en °C")
    humedad_objetivo: Optional[float] = Field(None, ge=0, le=100, description="Humedad objetivo en %")
    ventilador: Optional[bool] = Field(None, description="Estado manual del ventilador")
    modo_automatico: Optional[bool] = Field(True, description="Activar control automático")


class ComandoControl(BaseModel):
    """Comando de control para ESP32."""
    ventilador: bool = Field(..., description="Activar/desactivar ventilador")
    temperatura_objetivo: Optional[float] = Field(None, description="Temperatura objetivo")
    humedad_objetivo: Optional[float] = Field(None, description="Humedad objetivo")


class Planta(BaseModel):
    """Modelo de planta."""
    id: int
    nombre: str
    ubicacion: Optional[str] = None
    activa: bool = True


class EstadisticasPlanta(BaseModel):
    """Estadísticas de una planta."""
    total_mediciones: int
    temp_promedio: float
    temp_minima: float
    temp_maxima: float
    hum_promedio: float
    hum_minima: float
    hum_maxima: float
