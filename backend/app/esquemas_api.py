"""Formas de entrada y salida de la API (Pydantic)."""
from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from .evaluacion import RESULTADOS

TIPOS_DOC = ("parte", "bitacora")
PERFILES = ("buenas", "letra", "calidad", "tachones", "lances")


class FotoEntrada(BaseModel):
    id: str = Field(min_length=1, max_length=40)
    tipo_doc: str
    perfil: str
    nombre_archivo: str | None = None
    notas: str | None = None

    @field_validator("tipo_doc")
    @classmethod
    def _tipo(cls, v: str) -> str:
        if v not in TIPOS_DOC:
            raise ValueError(f"tipo_doc debe ser uno de {TIPOS_DOC}")
        return v

    @field_validator("perfil")
    @classmethod
    def _perfil(cls, v: str) -> str:
        if v not in PERFILES:
            raise ValueError(f"perfil debe ser uno de {PERFILES}")
        return v


class FotoSalida(FotoEntrada):
    creada: datetime
    tiene_referencia: bool = False
    tiene_lectura: bool = False

    model_config = {"from_attributes": True}


class ValorEntrada(BaseModel):
    nivel: str
    campo: str
    ruta: str = "marea"
    valor: str | None = None
    confianza: str = "alta"
    ilegible: bool = False


class TranscripcionEntrada(BaseModel):
    origen: str
    version_lectura: str = ""
    valores: list[ValorEntrada]

    @field_validator("origen")
    @classmethod
    def _origen(cls, v: str) -> str:
        if v not in ("referencia", "lectura"):
            raise ValueError("origen debe ser 'referencia' o 'lectura'")
        return v


class ValorSalida(ValorEntrada):
    model_config = {"from_attributes": True}


class TranscripcionSalida(BaseModel):
    id: int
    foto_id: str
    origen: str
    version_lectura: str
    creada: datetime
    valores: list[ValorSalida]

    model_config = {"from_attributes": True}


class CorreccionEntrada(BaseModel):
    foto_id: str
    ruta: str
    campo: str
    resultado: str
    motivo: str | None = None
    revisado_por: str | None = None

    @field_validator("resultado")
    @classmethod
    def _resultado(cls, v: str) -> str:
        if v not in RESULTADOS:
            raise ValueError(f"resultado debe ser uno de {RESULTADOS}")
        return v


class ComparacionSalida(BaseModel):
    foto_id: str
    ruta: str
    nivel: str
    campo: str
    valor_referencia: str | None
    valor_leido: str | None
    confianza_modelo: str | None
    resultado: str
    corregido_a_mano: bool = False


class CuentaSalida(BaseModel):
    campo: str
    nivel: str
    ok: int
    error: int
    vacio: int
    ilegible: int
    evaluables: int
    porcentaje_ok: float | None
    veredicto: str


class ResumenSalida(BaseModel):
    fotos: int
    campos: int
    total_errores: int
    muestra_pequena: bool
    aviso: str | None
    por_campo: list[CuentaSalida]
