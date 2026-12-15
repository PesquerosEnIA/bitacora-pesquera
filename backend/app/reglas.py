"""Motor de reglas de "lo dudoso" (AGENTS.md §6).

Principio: un renglon es dudoso cuando rompe una regla fija y verificable.
La confianza que reporta el modelo NO se usa como criterio: se guarda y punto.

Las reglas que necesitan parametros que todavia no tenemos quedan DECLARADAS
pero INACTIVAS, con el motivo escrito. Mejor una regla apagada y visible que
una regla con un umbral inventado.
"""
from dataclasses import dataclass, field
from datetime import date, time

from .dominio import Captura, Documento
from .esquema import esquema
from .geo import LAT_NORTE_CHUBUT, LAT_SUR_CHUBUT, a_decimal, dentro_de_chubut

# --- Parametros ---------------------------------------------------------
# Solo absorbe ruido de coma flotante al sumar kilos. NO es una tolerancia
# de negocio: esa la tiene que fijar el jefe de flota (AGENTS.md §13, nº 6).
EPSILON_KG = 0.001

# Regla 10: Ley IX N° 157 (Chubut), art. 20 inc. r.
TOLERANCIA_PECES = 0.10
# El texto oficial dice "cinco por ciento (6%)":
# letra y numero no coinciden.
# Hasta resolverlo en el Boletin Oficial usamos el valor MAS ESTRICTO
# y lo marcamos en el hallazgo (AGENTS.md §6, aviso de la regla 10).
TOLERANCIA_CRUSTACEOS = 0.05
TOLERANCIA_CRUSTACEOS_DUDOSA = True

SEVERIDAD_KILOS = "kilos"
SEVERIDAD_POSICION = "posicion"
SEVERIDAD_INTEGRIDAD = "integridad"


@dataclass
class Hallazgo:
    regla: int
    # Donde esta el problema: "marea", "lance[2]", "cuadricula[0].captura[1]"
    ruta: str
    campo: str | None
    mensaje: str
    severidad: str
    # True cuando la regla se disparo con un parametro que todavia no esta
    # confirmado. Quien lea el hallazgo tiene que saberlo.
    parametro_sin_confirmar: bool = False


@dataclass
class Resultado:
    hallazgos: list[Hallazgo] = field(default_factory=list)
    reglas_evaluadas: list[int] = field(default_factory=list)
    reglas_omitidas: dict[int, str] = field(default_factory=dict)

    @property
    def dudoso(self) -> bool:
        return bool(self.hallazgos)

    @property
    def estado(self) -> str:
        return "dudoso" if self.dudoso else "leido"


# --- Reglas activas -----------------------------------------------------

def regla_1_obligatorios(doc: Documento) -> list[Hallazgo]:
    """Campo obligatorio vacio.

    Es la unica red que atrapa al modelo cuando cumple el contrato y deja un
    campo en null. Un modelo que inventa un valor plausible NO la dispara:
    contra eso solo esta el contrato de lectura y la revision al azar.
    """
    esq = esquema()
    out: list[Hallazgo] = []

    def revisar(contenedor: dict, nivel: str, ruta: str) -> None:
        for campo in esq.por_nivel(nivel):
            if not campo.obligatorio or not campo.leido:
                continue
            valor = contenedor.get(campo.nombre)
            if valor is None or valor.vacio:
                out.append(Hallazgo(1, ruta, campo.nombre,
                                    f"Campo obligatorio vacío: {campo.nombre}",
                                    SEVERIDAD_KILOS if campo.critico else SEVERIDAD_INTEGRIDAD))

    revisar(doc.marea, "marea", "marea")

    for i, c in enumerate(doc.cuadriculas):
        contenedor = {k: v for k, v in vars(c).items() if k != "capturas"}
        revisar(contenedor, "cuadricula", f"cuadricula[{i}]")
        for j, cap in enumerate(c.capturas):
            revisar(vars(cap), "captura", f"cuadricula[{i}].captura[{j}]")

    for i, lance in enumerate(doc.lances):
        for j, cap in enumerate(lance.capturas):
            revisar(vars(cap), "captura", f"lance[{i}].captura[{j}]")

    return out


def regla_3_jurisdiccion(doc: Documento) -> list[Hallazgo]:
    """Posicion fuera de la jurisdiccion provincial (filtro grueso).

    Ley IX N° 157, art. 5: entre los paralelos 42°00' S y 46°00' S.
    El recorte fino (12 millas desde linea de base, bocas de los golfos)
    necesita cartografia y todavia no esta.
    """
    out: list[Hallazgo] = []

    def revisar(literal, ruta: str, campo: str) -> None:
        if literal is None or literal.vacio:
            return
        dec = a_decimal(literal.valor)
        if dec is None:
            out.append(Hallazgo(3, ruta, campo,
                                f"Latitud no interpretable: {literal.valor!r}",
                                SEVERIDAD_POSICION))
            return
        if dentro_de_chubut(dec) is False:
            out.append(Hallazgo(
                3, ruta, campo,
                f"Latitud {dec}° fuera de {LAT_SUR_CHUBUT}°..{LAT_NORTE_CHUBUT}° "
                "(jurisdicción provincial de Chubut, filtro grueso)",
                SEVERIDAD_POSICION))

    for i, lance in enumerate(doc.lances):
        revisar(lance.lat_inicio, f"lance[{i}]", "lat_inicio")
    for i, c in enumerate(doc.cuadriculas):
        revisar(c.rect_latitud, f"cuadricula[{i}]", "rect_latitud")
    return out


def regla_6_suma_total(doc: Documento) -> list[Hallazgo]:
    """Suma de kilos por especie distinta del total declarado en la hoja.

    `captura_total_kg` es lo ESCRITO en el papel, no un calculo. Si se
    calculara, esta regla no existiria: comparar ambos es justamente el control.
    """
    out: list[Hallazgo] = []

    def revisar(capturas: list[Captura], ruta: str) -> None:
        totales = [c.captura_total_kg for c in capturas
                   if c.captura_total_kg is not None and not c.captura_total_kg.vacio]
        if not totales:
            return
        declarado = _numero(totales[0].valor)
        suma = sum(_numero(c.kilos.valor) or 0 for c in capturas if not c.kilos.vacio)
        if declarado is None:
            return
        if abs(suma - declarado) > EPSILON_KG:
            out.append(Hallazgo(
                6, ruta, "captura_total_kg",
                f"La suma por especie ({suma:g} kg) no coincide con el total "
                f"declarado ({declarado:g} kg)",
                SEVERIDAD_KILOS,
                parametro_sin_confirmar=True))  # falta la tolerancia del jefe de flota

    for i, c in enumerate(doc.cuadriculas):
        revisar(c.capturas, f"cuadricula[{i}]")
    for i, lance in enumerate(doc.lances):
        revisar(lance.capturas, f"lance[{i}]")
    return out


def regla_8_fechas(doc: Documento) -> list[Hallazgo]:
    """Fecha u hora fuera de la marea, o fin antes que inicio."""
    out: list[Hallazgo] = []
    zarpada = _fecha(doc.campo_marea("fecha_zarpada"))
    desembarque = _fecha(doc.campo_marea("fecha_desembarque"))

    if zarpada and desembarque and desembarque < zarpada:
        out.append(Hallazgo(8, "marea", "fecha_desembarque",
                            f"El desembarque ({desembarque}) es anterior a la zarpada ({zarpada})",
                            SEVERIDAD_INTEGRIDAD))

    for i, lance in enumerate(doc.lances):
        f = _fecha(lance.fecha_lance)
        if f and zarpada and f < zarpada:
            out.append(Hallazgo(8, f"lance[{i}]", "fecha_lance",
                                f"Lance del {f}, anterior a la zarpada ({zarpada})",
                                SEVERIDAD_INTEGRIDAD))
        if f and desembarque and f > desembarque:
            out.append(Hallazgo(8, f"lance[{i}]", "fecha_lance",
                                f"Lance del {f}, posterior al desembarque ({desembarque})",
                                SEVERIDAD_INTEGRIDAD))

        ini, fin = _hora(lance.hora_inicio), _hora(lance.hora_fin)
        if ini and fin and fin < ini:
            # Puede ser un cruce de medianoche legitimo. No lo resolvemos aqui:
            # lo marcamos para que lo mire una persona (AGENTS.md §2).
            out.append(Hallazgo(8, f"lance[{i}]", "hora_fin",
                                f"Hora de fin ({fin}) anterior a la de inicio ({ini}): "
                                "cruce de medianoche o error",
                                SEVERIDAD_INTEGRIDAD))
    return out


def regla_9_numeracion(doc: Documento) -> list[Hallazgo]:
    """Numero de lance repetido o salteado."""
    out: list[Hallazgo] = []
    numeros: list[int] = []
    for i, lance in enumerate(doc.lances):
        n = _entero(lance.n_lance.valor) if lance.n_lance and not lance.n_lance.vacio else None
        if n is None:
            continue
        if n in numeros:
            out.append(Hallazgo(9, f"lance[{i}]", "n_lance",
                                f"Número de lance repetido: {n}", SEVERIDAD_INTEGRIDAD))
        numeros.append(n)

    if len(numeros) >= 2:
        ordenados = sorted(set(numeros))
        esperados = set(range(ordenados[0], ordenados[-1] + 1))
        faltan = sorted(esperados - set(ordenados))
        if faltan:
            out.append(Hallazgo(9, "marea", "n_lance",
                                f"Faltan números de lance: {faltan}", SEVERIDAD_INTEGRIDAD))
    return out


def regla_10_acta_descarga(doc: Documento, acta: dict[str, float] | None,
                           grupo_especie: dict[str, str] | None = None) -> list[Hallazgo]:
    """Parte vs acta de descarga fuera de tolerancia.

    Ley IX N° 157 (Chubut), art. 20 inc. r: 10% para peces, 6% para crustaceos,
    "tanto para un intervalo positivo como para uno negativo".

    `acta` es {especie: kilos} de lo constatado en la inspeccion.
    `grupo_especie` es {especie: "pez"|"crustaceo"}. Si no se sabe el grupo se
    aplica la tolerancia mas estricta y se marca el hallazgo.
    """
    if not acta:
        return []

    out: list[Hallazgo] = []
    declarado: dict[str, float] = {}
    for c in doc.cuadriculas:
        for cap in c.capturas:
            if cap.especie.vacio or cap.kilos.vacio:
                continue
            k = str(cap.especie.valor).strip().upper()
            declarado[k] = declarado.get(k, 0.0) + (_numero(cap.kilos.valor) or 0.0)

    for especie, kilos_acta in acta.items():
        clave = especie.strip().upper()
        kilos_parte = declarado.get(clave)
        if kilos_parte is None:
            out.append(Hallazgo(10, "marea", "especie",
                                f"El acta de descarga declara {especie} y el parte no",
                                SEVERIDAD_KILOS))
            continue
        if kilos_acta == 0:
            continue

        grupo = (grupo_especie or {}).get(clave)
        if grupo == "pez":
            tolerancia, dudosa = TOLERANCIA_PECES, False
        elif grupo == "crustaceo":
            tolerancia, dudosa = TOLERANCIA_CRUSTACEOS, TOLERANCIA_CRUSTACEOS_DUDOSA
        else:
            tolerancia, dudosa = min(TOLERANCIA_PECES, TOLERANCIA_CRUSTACEOS), True

        desvio = abs(kilos_parte - kilos_acta) / kilos_acta
        if desvio > tolerancia:
            nota = "" if grupo else " (grupo de la especie sin determinar: tolerancia más estricta)"
            out.append(Hallazgo(
                10, "marea", "kilos",
                f"{especie}: parte {kilos_parte:g} kg vs acta {kilos_acta:g} kg "
                f"= {desvio:.1%}, por encima del {tolerancia:.0%}{nota}",
                SEVERIDAD_KILOS, parametro_sin_confirmar=dudosa))
    return out


def regla_12_parte_vs_bitacora(parte: Documento, bitacora: Documento | None) -> list[Hallazgo]:
    """Los kilos de la bitacora no cuadran con los del parte, en la misma marea.

    Version ejecutable hoy: compara el TOTAL de la marea. La version por
    cuadricula necesita la grilla de rectangulos estadisticos, que todavia no
    tenemos (AGENTS.md §13, nº 6).
    """
    if bitacora is None:
        return []

    total_parte = sum(_numero(c.kilos.valor) or 0
                      for cu in parte.cuadriculas for c in cu.capturas if not c.kilos.vacio)
    total_bitacora = sum(_numero(c.kilos.valor) or 0
                         for lance in bitacora.lances for c in lance.capturas if not c.kilos.vacio)

    if total_parte == 0 and total_bitacora == 0:
        return []
    if abs(total_parte - total_bitacora) > EPSILON_KG:
        return [Hallazgo(
            12, "marea", "kilos",
            f"El parte declara {total_parte:g} kg y la bitácora suma "
            f"{total_bitacora:g} kg en la misma marea",
            SEVERIDAD_KILOS, parametro_sin_confirmar=True)]
    return []


# --- Reglas declaradas pero inactivas -----------------------------------
# No son codigo pendiente de escribir: son reglas que no se pueden evaluar
# hasta que exista el parametro. Se listan para que nadie las de por hechas.
MOTIVO_INACTIVA = {
    2: "Faltan los rangos de kilos por especie y buque",
    4: "Falta la velocidad máxima por buque",
    5: "Falta la lista cerrada de especies y sus sinónimos",
    7: "Faltan los kg por cajón por especie",
    11: "Falta la grilla de rectángulos estadísticos y la numeración de cuadrículas",
}


def evaluar(parte: Documento,
            bitacora: Documento | None = None,
            acta_descarga: dict[str, float] | None = None,
            grupo_especie: dict[str, str] | None = None) -> Resultado:
    """Aplica todas las reglas activas y devuelve los hallazgos."""
    res = Resultado()
    res.hallazgos += regla_1_obligatorios(parte)
    res.hallazgos += regla_3_jurisdiccion(parte)
    res.hallazgos += regla_6_suma_total(parte)
    res.hallazgos += regla_8_fechas(parte)
    res.hallazgos += regla_9_numeracion(parte)
    res.reglas_evaluadas = [1, 3, 6, 8, 9]

    if acta_descarga:
        res.hallazgos += regla_10_acta_descarga(parte, acta_descarga, grupo_especie)
        res.reglas_evaluadas.append(10)
    else:
        res.reglas_omitidas[10] = "No hay acta de descarga para esta marea"

    if bitacora is not None:
        res.hallazgos += regla_12_parte_vs_bitacora(parte, bitacora)
        res.reglas_evaluadas.append(12)
    else:
        res.reglas_omitidas[12] = "No hay bitacora de a bordo para esta marea"

    res.reglas_omitidas.update(MOTIVO_INACTIVA)
    res.hallazgos.sort(key=lambda h: (h.regla, h.ruta))
    return res


# --- Conversores tolerantes ---------------------------------------------
# Un valor que no se puede convertir NO se sustituye por un cero: devuelve
# None y la regla 1 lo tratara como vacio.

def _numero(v) -> float | None:
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).replace(",", ".").strip())
    except ValueError:
        return None


def _entero(v) -> int | None:
    n = _numero(v)
    return int(n) if n is not None and n == int(n) else None


def _fecha(valor) -> date | None:
    if valor is None or valor.vacio:
        return None
    v = valor.valor
    if isinstance(v, date):
        return v
    try:
        return date.fromisoformat(str(v).strip())
    except ValueError:
        return None


def _hora(valor) -> time | None:
    if valor is None or valor.vacio:
        return None
    v = valor.valor
    if isinstance(v, time):
        return v
    try:
        return time.fromisoformat(str(v).strip())
    except ValueError:
        return None
