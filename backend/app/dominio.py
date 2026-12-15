"""Estructuras de trabajo en memoria: lo que se lee de una foto.

No son las tablas de la base: son la forma en que viaja un parte o una bitacora
entre la lectura, las reglas y la evaluacion.
"""
from dataclasses import dataclass, field
from typing import Any

# Un valor leido lleva SIEMPRE su confianza al lado. La confianza se guarda,
# pero no decide nada: lo dudoso lo deciden las reglas (AGENTS.md §6).
Confianza = str  # "alta" | "baja"


@dataclass
class Valor:
    valor: Any | None
    confianza: Confianza = "alta"

    @property
    def vacio(self) -> bool:
        return self.valor is None or (isinstance(self.valor, str) and not self.valor.strip())


@dataclass
class Captura:
    especie: Valor
    kilos: Valor
    captura_total_kg: Valor | None = None
    cajones: Valor | None = None
    descarte: Valor | None = None


@dataclass
class Cuadricula:
    rect_latitud: Valor
    rect_longitud: Valor
    cuadricula: Valor
    cantidad_lances: Valor
    tiempo_pesca: Valor | None = None
    capturas: list[Captura] = field(default_factory=list)


@dataclass
class Lance:
    n_lance: Valor
    fecha_lance: Valor | None = None
    hora_inicio: Valor | None = None
    hora_fin: Valor | None = None
    lat_inicio: Valor | None = None
    lon_inicio: Valor | None = None
    profundidad_m: Valor | None = None
    capturas: list[Captura] = field(default_factory=list)
    # Cuadricula a la que cae el lance, calculada desde la posicion.
    # Se guarda aparte de la declarada: compararlas es la regla 11.
    cuadricula_calculada: str | None = None


@dataclass
class Documento:
    """Un parte de pesca o una bitacora, tal como se leyo de una foto."""
    foto_id: str
    tipo_doc: str                       # "parte" | "bitacora"
    marea: dict[str, Valor] = field(default_factory=dict)
    cuadriculas: list[Cuadricula] = field(default_factory=list)
    lances: list[Lance] = field(default_factory=list)
    version_lectura: str = "sin-lectura"

    def campo_marea(self, nombre: str) -> Valor | None:
        return self.marea.get(nombre)
