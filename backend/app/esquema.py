"""Carga del esquema de campos.

`esquema/campos.json` es la unica fuente del modelo de datos. El backend NO
redefine los campos: los lee de ahi. Asi un cambio en el esquema no deja el
codigo desalineado en silencio (AGENTS.md §10).
"""
import json
from dataclasses import dataclass
from functools import lru_cache

from .config import ajustes

# Niveles del modelo, en el orden en que se muestran.
NIVELES = ("marea", "cuadricula", "captura", "lance", "veda", "control")


@dataclass(frozen=True)
class Campo:
    nombre: str
    nivel: str
    tipo: str
    obligatorio: bool
    leido: bool          # False => no sale de la foto (derivado o de control)
    supuesto: bool
    literal: bool
    critico: bool
    nota: str | None

    @property
    def evaluable(self) -> bool:
        """Solo tiene sentido evaluar la lectura de los campos que salen de la foto."""
        return self.leido


@dataclass(frozen=True)
class Regla:
    id: int
    texto: str
    parametro: str | None
    activa: bool
    parcial: bool
    requiere: str | None


@dataclass(frozen=True)
class Esquema:
    version: str
    campos: dict[str, Campo]
    reglas: dict[int, Regla]
    contrato_lectura: tuple[str, ...]

    def por_nivel(self, nivel: str) -> list[Campo]:
        return [c for c in self.campos.values() if c.nivel == nivel]

    @property
    def leidos(self) -> list[Campo]:
        return [c for c in self.campos.values() if c.evaluable]

    @property
    def obligatorios(self) -> list[Campo]:
        return [c for c in self.campos.values() if c.obligatorio]

    @property
    def reglas_activas(self) -> list[Regla]:
        return [r for r in self.reglas.values() if r.activa]


@lru_cache
def esquema() -> Esquema:
    bruto = json.loads(ajustes().ruta_esquema.read_text(encoding="utf-8"))

    campos: dict[str, Campo] = {}
    for nivel in NIVELES:
        for nombre, d in bruto.get(nivel, {}).items():
            if nombre.startswith("_"):   # claves de nota dentro del nivel
                continue
            campos[nombre] = Campo(
                nombre=nombre,
                nivel=nivel,
                tipo=d["tipo"],
                obligatorio=d["obligatorio"],
                leido=d["leido"],
                supuesto=d.get("supuesto", False),
                literal=d.get("literal", False),
                critico=d.get("critico", False),
                nota=d.get("nota"),
            )

    reglas = {
        r["id"]: Regla(
            id=r["id"],
            texto=r["regla"],
            parametro=r.get("parametro"),
            activa=r["activa_en_prueba"],
            parcial=r.get("parcial", False),
            requiere=r.get("requiere"),
        )
        for r in bruto["reglas_dudoso"]
    }

    return Esquema(
        version=bruto["version"],
        campos=campos,
        reglas=reglas,
        contrato_lectura=tuple(bruto["contrato_lectura"]),
    )
