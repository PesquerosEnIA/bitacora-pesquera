"""Evaluacion de la prueba: comparar lo leido con la referencia humana.

El veredicto es SIEMPRE por campo (AGENTS.md §7). No se calcula una precision
global: que el modelo lea bien la fecha y mal los kilos no es "80% de acierto",
son dos campos con destinos distintos.
"""
from collections import defaultdict
from dataclasses import dataclass, field

OK = "ok"              # coincide con la referencia
ERROR = "error"        # leyo algo distinto: el caso caro, entra mal y nadie lo ve
VACIO = "vacio"        # no leyo y lo marco: coste bajo, es el comportamiento deseado
ILEGIBLE = "ilegible"  # el humano tampoco pudo leerlo: no cuenta contra el modelo

RESULTADOS = (OK, ERROR, VACIO, ILEGIBLE)

AUTOMATIZABLE = "automatizable"
CON_REVISION = "automatizable con revisión"
NO_AUTOMATIZABLE = "NO automatizable (error alto)"
SIN_DATOS = "sin datos"

# Criterio del protocolo (docs/02-PROTOCOLO-PILOTO.md, dia 10).
UMBRAL_OK = 0.95
UMBRAL_ERROR = 0.02


def normalizar(valor) -> str:
    """Comparacion indulgente con el formato, estricta con el contenido.

    Mayusculas, espacios de mas y la coma decimal no son errores de lectura.
    """
    if valor is None:
        return ""
    texto = str(valor).strip().lower()
    texto = " ".join(texto.split())
    # Solo tocamos la coma decimal si el valor parece un numero.
    sin_coma = texto.replace(",", ".")
    try:
        return f"{float(sin_coma):g}"
    except ValueError:
        return texto


def clasificar(referencia, leido, ilegible_para_humano: bool = False) -> str:
    """Clasifica una lectura frente a la referencia humana."""
    if ilegible_para_humano:
        return ILEGIBLE
    ref, lec = normalizar(referencia), normalizar(leido)
    if not lec:
        return VACIO
    return OK if ref == lec else ERROR


@dataclass
class Cuenta:
    ok: int = 0
    error: int = 0
    vacio: int = 0
    ilegible: int = 0

    @property
    def evaluables(self) -> int:
        """`ilegible` no cuenta: si una persona no lo pudo leer, no es fallo del modelo."""
        return self.ok + self.error + self.vacio

    @property
    def porcentaje_ok(self) -> float | None:
        return self.ok / self.evaluables if self.evaluables else None

    @property
    def porcentaje_error(self) -> float | None:
        return self.error / self.evaluables if self.evaluables else None

    @property
    def veredicto(self) -> str:
        if not self.evaluables:
            return SIN_DATOS
        if self.porcentaje_error > UMBRAL_ERROR:
            return NO_AUTOMATIZABLE
        if self.porcentaje_ok >= UMBRAL_OK:
            return AUTOMATIZABLE
        if self.vacio:
            return CON_REVISION
        return "revisar caso a caso"

    def sumar(self, resultado: str) -> None:
        if resultado in RESULTADOS:
            setattr(self, resultado, getattr(self, resultado) + 1)


@dataclass
class Resumen:
    por_campo: dict[str, Cuenta] = field(default_factory=dict)
    niveles: dict[str, str] = field(default_factory=dict)
    fotos: set[str] = field(default_factory=set)

    @property
    def total_errores(self) -> int:
        return sum(c.error for c in self.por_campo.values())

    @property
    def muestra_pequena(self) -> bool:
        """Con pocas fotos, un solo error ya supera cualquier umbral fino.

        El veredicto es una senal de cribado, no una tasa publicable
        (AGENTS.md §10). Que el consumidor del dato lo sepa.
        """
        return len(self.fotos) < 50


def resumir(filas) -> Resumen:
    """`filas`: iterable de dicts con campo, nivel, foto_id y resultado."""
    res = Resumen()
    cuentas: dict[str, Cuenta] = defaultdict(Cuenta)

    for fila in filas:
        campo = (fila.get("campo") or "").strip()
        resultado = (fila.get("resultado") or "").strip().lower()
        if not campo or resultado not in RESULTADOS:
            continue
        cuentas[campo].sumar(resultado)
        res.niveles[campo] = (fila.get("nivel") or "").strip()
        if fila.get("foto_id"):
            res.fotos.add(str(fila["foto_id"]))

    res.por_campo = dict(cuentas)
    return res
