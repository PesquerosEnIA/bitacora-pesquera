"""Conversion de posiciones y cuadriculas.

Reglas de AGENTS.md §4: lo literal se conserva siempre; el decimal es un campo
aparte, calculado. Si el literal no es interpretable, el decimal queda en None
y el literal se guarda igual, porque sigue siendo util para quien revise.
"""
import re

# Grados decimales puros: -43.208333 | 43.208333 S
# Va PRIMERO y aparte: si se deja al patron de grados y minutos, "43.208333"
# acaba leido como 4° 3,2' por backtracking del grupo de grados.
_PATRON_DECIMAL = re.compile(
    r"^\s*(?P<signo>[-+])?(?P<valor>\d{1,3}\.\d+)\s*(?P<hemisferio>[NSEWO])?\s*$",
    re.IGNORECASE,
)

# Grados y minutos (y segundos), que es como viene en el papel:
# 43 12.5 S | 43°12,5'S | 43 12 30 S
_PATRON = re.compile(
    r"""^\s*
    (?P<signo>[-+])?
    (?P<grados>\d{1,3})
    \s*[°º:\s]?\s*
    (?:(?P<minutos>\d{1,2}(?:[.,]\d+)?)\s*['´\s]?\s*)?
    (?:(?P<segundos>\d{1,2}(?:[.,]\d+)?)\s*["\s]?\s*)?
    (?P<hemisferio>[NSEWO])?
    \s*$""",
    re.VERBOSE | re.IGNORECASE,
)

# Jurisdiccion provincial de Chubut: paralelos 42°00' S y 46°00' S
# (Ley IX N° 157, art. 5). Es el filtro GRUESO de la regla 3; el fino
# (12 millas desde linea de base, bocas de los golfos) necesita cartografia.
LAT_NORTE_CHUBUT = -42.0
LAT_SUR_CHUBUT = -46.0


def a_decimal(literal: str | None) -> float | None:
    """Convierte una posicion escrita en el papel a grados decimales.

    Devuelve None si no se puede interpretar: eso NO es un error que haya que
    tapar, es informacion para la revision.
    """
    if literal is None:
        return None
    texto = str(literal).strip()
    if not texto:
        return None

    decimal = _PATRON_DECIMAL.match(texto)
    if decimal:
        valor = float(decimal.group("valor"))
        hemisferio = (decimal.group("hemisferio") or "").upper()
        if hemisferio in ("S", "W", "O") or decimal.group("signo") == "-":
            valor = -valor
        if hemisferio in ("N", "S") and abs(valor) > 90:
            return None
        return round(valor, 6) if abs(valor) <= 180 else None

    m = _PATRON.match(texto)
    if not m:
        return None

    grados = float(m.group("grados"))
    minutos = float((m.group("minutos") or "0").replace(",", "."))
    segundos = float((m.group("segundos") or "0").replace(",", "."))
    if minutos >= 60 or segundos >= 60:
        return None

    valor = grados + minutos / 60 + segundos / 3600

    hemisferio = (m.group("hemisferio") or "").upper()
    if hemisferio in ("S", "W", "O") or m.group("signo") == "-":
        valor = -valor

    if hemisferio in ("N", "S") and abs(valor) > 90:
        return None
    if abs(valor) > 180:
        return None
    return round(valor, 6)


def dentro_de_chubut(latitud_dec: float | None) -> bool | None:
    """Filtro grueso de jurisdiccion provincial. None = no se pudo determinar."""
    if latitud_dec is None:
        return None
    return LAT_SUR_CHUBUT <= latitud_dec <= LAT_NORTE_CHUBUT
