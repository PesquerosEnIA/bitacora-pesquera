"""API de la bitacora pesquera.

Version 1 = herramienta de la prueba de 2 semanas: subir las fichas de las 20
fotos, cargar la transcripcion humana de referencia, cargar la lectura del
modelo, compararlas campo a campo y sacar el veredicto por campo.
"""
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from .config import ajustes
from .db import crear_tablas, obtener_sesion
from .esquema import NIVELES, esquema
from .esquemas_api import (
    ComparacionSalida,
    CorreccionEntrada,
    CuentaSalida,
    FotoEntrada,
    FotoSalida,
    ResumenSalida,
    TranscripcionEntrada,
    TranscripcionSalida,
)
from .evaluacion import clasificar, resumir
from .lectura import LecturaNoConfigurada, proveedor
from .modelos import Correccion, Foto, Transcripcion, Valor
from .reglas import MOTIVO_INACTIVA


@asynccontextmanager
async def ciclo_de_vida(_: FastAPI):
    crear_tablas()
    yield


app = FastAPI(
    lifespan=ciclo_de_vida,
    title="Bitacora pesquera",
    description=(
        "Herramienta de la prueba de 2 semanas. El veredicto es siempre por campo: "
        "esta API no devuelve una precision global a proposito."
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in ajustes().cors_origenes.split(",") if o.strip()],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Esquema ------------------------------------------------------------

@app.get("/api/esquema", tags=["esquema"])
def ver_esquema() -> dict:
    """El modelo de datos y las reglas, para que el frontend construya los
    formularios sin duplicar la lista de campos."""
    esq = esquema()
    return {
        "version": esq.version,
        "niveles": list(NIVELES),
        "campos": [
            {
                "nombre": c.nombre, "nivel": c.nivel, "tipo": c.tipo,
                "obligatorio": c.obligatorio, "leido": c.leido,
                "supuesto": c.supuesto, "literal": c.literal,
                "critico": c.critico, "nota": c.nota,
            }
            for c in esq.campos.values()
        ],
        "reglas": [
            {
                "id": r.id, "texto": r.texto, "parametro": r.parametro,
                "activa": r.activa, "parcial": r.parcial, "requiere": r.requiere,
                "motivo_inactiva": MOTIVO_INACTIVA.get(r.id),
            }
            for r in esq.reglas.values()
        ],
        "contrato_lectura": list(esq.contrato_lectura),
    }


@app.get("/api/salud", tags=["esquema"])
def salud() -> dict:
    esq = esquema()
    return {
        "estado": "ok",
        "esquema": esq.version,
        "campos_leidos": len(esq.leidos),
        "reglas_activas": [r.id for r in esq.reglas_activas],
        "proveedor_lectura": ajustes().proveedor_lectura,
    }


# --- Fotos --------------------------------------------------------------

@app.get("/api/fotos", response_model=list[FotoSalida], tags=["fotos"])
def listar_fotos(db: Session = Depends(obtener_sesion)) -> list[FotoSalida]:
    fotos = db.scalars(
        select(Foto).options(selectinload(Foto.transcripciones)).order_by(Foto.id)
    ).all()
    salida = []
    for f in fotos:
        origenes = {t.origen for t in f.transcripciones}
        salida.append(FotoSalida(
            id=f.id, tipo_doc=f.tipo_doc, perfil=f.perfil,
            nombre_archivo=f.nombre_archivo, notas=f.notas, creada=f.creada,
            tiene_referencia="referencia" in origenes,
            tiene_lectura="lectura" in origenes,
        ))
    return salida


@app.post("/api/fotos", response_model=FotoSalida, status_code=201, tags=["fotos"])
def crear_foto(entrada: FotoEntrada, db: Session = Depends(obtener_sesion)) -> FotoSalida:
    if db.get(Foto, entrada.id):
        raise HTTPException(409, f"Ya existe una foto con id {entrada.id!r}")
    foto = Foto(**entrada.model_dump())
    db.add(foto)
    db.commit()
    return FotoSalida(**entrada.model_dump(), creada=foto.creada)


# --- Transcripciones ----------------------------------------------------

@app.put("/api/fotos/{foto_id}/transcripcion", response_model=TranscripcionSalida,
         tags=["transcripciones"])
def guardar_transcripcion(foto_id: str, entrada: TranscripcionEntrada,
                          db: Session = Depends(obtener_sesion)) -> TranscripcionSalida:
    """Guarda (o reemplaza) la transcripcion de una foto para un origen dado.

    La referencia humana y la lectura del modelo conviven: nunca se pisan entre
    si, porque compararlas es todo el proposito de la prueba.
    """
    if not db.get(Foto, foto_id):
        raise HTTPException(404, f"No existe la foto {foto_id!r}")

    campos_validos = esquema().campos
    for v in entrada.valores:
        if v.campo not in campos_validos:
            raise HTTPException(422, f"Campo desconocido: {v.campo!r}. "
                                     "El esquema vive en esquema/campos.json")

    previa = db.scalar(select(Transcripcion).where(
        Transcripcion.foto_id == foto_id,
        Transcripcion.origen == entrada.origen,
        Transcripcion.version_lectura == entrada.version_lectura,
    ))
    if previa:
        db.delete(previa)
        db.flush()

    t = Transcripcion(foto_id=foto_id, origen=entrada.origen,
                      version_lectura=entrada.version_lectura)
    t.valores = [Valor(**v.model_dump()) for v in entrada.valores]
    db.add(t)
    db.commit()
    return TranscripcionSalida.model_validate(t)


@app.get("/api/fotos/{foto_id}/transcripciones", response_model=list[TranscripcionSalida],
         tags=["transcripciones"])
def listar_transcripciones(foto_id: str,
                           db: Session = Depends(obtener_sesion)) -> list[TranscripcionSalida]:
    ts = db.scalars(
        select(Transcripcion).options(selectinload(Transcripcion.valores))
        .where(Transcripcion.foto_id == foto_id).order_by(Transcripcion.creada)
    ).all()
    return [TranscripcionSalida.model_validate(t) for t in ts]


@app.post("/api/fotos/{foto_id}/lectura", tags=["transcripciones"])
def lanzar_lectura(foto_id: str) -> dict:
    """Lee la foto con el proveedor configurado.

    Con el proveedor por defecto ("stub") esto falla a proposito, y el mensaje
    explica que decision falta. No es un hueco de implementacion: es que las
    fotos no salen del proyecto sin aprobacion (AGENTS.md §9).
    """
    try:
        proveedor().leer(b"", "parte", foto_id)
    except LecturaNoConfigurada as e:
        raise HTTPException(409, str(e)) from e
    raise HTTPException(500, "El proveedor devolvió sin error pero sin documento")


# --- Evaluacion ---------------------------------------------------------

def _comparar(db: Session, foto_id: str | None = None) -> list[ComparacionSalida]:
    campos = esquema().campos
    consulta = select(Transcripcion).options(selectinload(Transcripcion.valores))
    if foto_id:
        consulta = consulta.where(Transcripcion.foto_id == foto_id)
    transcripciones = db.scalars(consulta).all()

    referencias: dict[tuple[str, str, str], Valor] = {}
    lecturas: dict[tuple[str, str, str], Valor] = {}
    for t in transcripciones:
        destino = referencias if t.origen == "referencia" else lecturas
        for v in t.valores:
            destino[(t.foto_id, v.ruta, v.campo)] = v

    correcciones = {
        (c.foto_id, c.ruta, c.campo): c
        for c in db.scalars(select(Correccion)).all()
    }

    salida: list[ComparacionSalida] = []
    for clave, ref in sorted(referencias.items()):
        foto, ruta, campo = clave
        if campo not in campos or not campos[campo].leido:
            continue
        leido = lecturas.get(clave)
        resultado = clasificar(ref.valor, leido.valor if leido else None,
                               ilegible_para_humano=ref.ilegible)
        correccion = correcciones.get(clave)
        if correccion:
            resultado = correccion.resultado
        salida.append(ComparacionSalida(
            foto_id=foto, ruta=ruta, nivel=campos[campo].nivel, campo=campo,
            valor_referencia=ref.valor,
            valor_leido=leido.valor if leido else None,
            confianza_modelo=leido.confianza if leido else None,
            resultado=resultado,
            corregido_a_mano=correccion is not None,
        ))
    return salida


@app.get("/api/evaluacion/comparacion", response_model=list[ComparacionSalida],
         tags=["evaluacion"])
def comparacion(foto_id: str | None = None,
                db: Session = Depends(obtener_sesion)) -> list[ComparacionSalida]:
    return _comparar(db, foto_id)


@app.post("/api/evaluacion/correccion", status_code=204, tags=["evaluacion"])
def corregir(entrada: CorreccionEntrada, db: Session = Depends(obtener_sesion)) -> None:
    previa = db.scalar(select(Correccion).where(
        Correccion.foto_id == entrada.foto_id,
        Correccion.ruta == entrada.ruta,
        Correccion.campo == entrada.campo,
    ))
    if previa:
        db.delete(previa)
        db.flush()
    db.add(Correccion(**entrada.model_dump()))
    db.commit()


@app.get("/api/evaluacion/resumen", response_model=ResumenSalida, tags=["evaluacion"])
def resumen(db: Session = Depends(obtener_sesion)) -> ResumenSalida:
    """El veredicto, campo a campo. A proposito no hay un numero global."""
    comparaciones = _comparar(db)
    res = resumir([c.model_dump() for c in comparaciones])
    campos = esquema().campos

    por_campo = [
        CuentaSalida(
            campo=campo, nivel=campos[campo].nivel if campo in campos else "",
            ok=c.ok, error=c.error, vacio=c.vacio, ilegible=c.ilegible,
            evaluables=c.evaluables, porcentaje_ok=c.porcentaje_ok,
            veredicto=c.veredicto,
        )
        for campo, c in sorted(
            res.por_campo.items(),
            key=lambda kv: (list(NIVELES).index(campos[kv[0]].nivel)
                            if kv[0] in campos else 99, kv[0]))
    ]

    aviso = None
    if res.muestra_pequena and por_campo:
        aviso = (
            f"Muestra de {len(res.fotos)} fotos: un solo error ya supera cualquier "
            "umbral fino. El veredicto es una señal de cribado para decidir qué "
            "mirar, no una tasa de acierto publicable."
        )

    return ResumenSalida(
        fotos=len(res.fotos), campos=len(por_campo),
        total_errores=res.total_errores, muestra_pequena=res.muestra_pequena,
        aviso=aviso, por_campo=por_campo,
    )
