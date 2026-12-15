"""Contrato de extraccion: como lee el modelo (AGENTS.md §4).

Tres reglas, en este orden:
  1. Literal antes que interpretado.
  2. Vacio antes que plausible.
  3. Nada fuera del papel.

El proveedor por defecto es "stub": NO llama a ningun servicio externo.
Enchufar un proveedor real exige haber resuelto antes la pregunta abierta 3
de AGENTS.md §13 (con que herramienta, bajo que contrato, donde se procesa).
Por eso el fallo es explicito y explica por que, en vez de ser un 501 mudo.
"""
from abc import ABC, abstractmethod

from .config import ajustes
from .dominio import Documento
from .esquema import esquema

# Este texto va al proveedor de vision. Vive aqui, versionado, porque sin
# saber que prompt produjo una lectura no se pueden comparar dos versiones
# (campo `version_lectura`).
PROMPT_EXTRACCION = """\
Eres un asistente que transcribe partes de pesca y bitacoras de a bordo
manuscritos. Devuelves JSON y nada mas.

Reglas que no puedes romper:
1. Transcribe LITERALMENTE lo que ves. No conviertas unidades, no normalices
   nombres de especie, no pases posiciones a decimal, no sumes totales.
2. Si un campo es ilegible o no esta en la hoja, devuelve null. NUNCA inventes
   un valor plausible ni completes por contexto. Un campo vacio es correcto;
   un campo inventado es un error grave.
3. No deduzcas nada que no este escrito: ni la fecha de un lance a partir de
   otro, ni un numero de lance que falte, ni la cuadricula a partir de la
   posicion.
4. Para cada campo indica una confianza "alta" o "baja". La confianza no
   decide nada, pero se guarda.

Este documento es una declaracion jurada: un valor inventado por ti y firmado
por el patron es una declaracion falsa.

Campos a extraer (devuelve exactamente estas claves):
{campos}

Formato de salida:
{{"marea": {{"campo": {{"valor": ..., "confianza": "alta"}}}},
  "cuadriculas": [...], "lances": [...]}}
"""


class ProveedorLectura(ABC):
    """Un proveedor convierte los bytes de una foto en un Documento."""

    nombre: str

    @abstractmethod
    def leer(self, imagen: bytes, tipo_doc: str, foto_id: str) -> Documento:
        ...

    def prompt(self) -> str:
        esq = esquema()
        lineas = [f"- {c.nombre} ({c.nivel}, {c.tipo})"
                  + ("  [obligatorio]" if c.obligatorio else "")
                  for c in esq.leidos]
        return PROMPT_EXTRACCION.format(campos="\n".join(lineas))


class LecturaNoConfigurada(RuntimeError):
    pass


class ProveedorStub(ProveedorLectura):
    """Proveedor por defecto. No lee nada y lo dice claramente.

    Existe para que la aplicacion arranque y se pueda trabajar en todo lo
    demas -transcripcion de referencia, reglas, evaluacion- sin haber enviado
    ni una sola foto a ningun sitio.
    """

    nombre = "stub"

    def leer(self, imagen: bytes, tipo_doc: str, foto_id: str) -> Documento:
        raise LecturaNoConfigurada(
            "No hay proveedor de lectura configurado. Antes de activarlo hay que "
            "resolver con qué herramienta se procesan las fotos, bajo qué contrato "
            "y dónde se procesa el dato (AGENTS.md §9 y §13, pregunta 3). "
            "Las fotos de partes llevan zonas y volúmenes de pesca: no salen del "
            "proyecto sin aprobación del responsable."
        )


_PROVEEDORES: dict[str, type[ProveedorLectura]] = {"stub": ProveedorStub}


def registrar(clase: type[ProveedorLectura]) -> type[ProveedorLectura]:
    _PROVEEDORES[clase.nombre] = clase
    return clase


def proveedor() -> ProveedorLectura:
    nombre = ajustes().proveedor_lectura
    if nombre not in _PROVEEDORES:
        raise LecturaNoConfigurada(
            f"Proveedor de lectura desconocido: {nombre!r}. "
            f"Disponibles: {sorted(_PROVEEDORES)}"
        )
    return _PROVEEDORES[nombre]()
