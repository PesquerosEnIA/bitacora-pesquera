"""Tablas.

Decision de fondo (AGENTS.md §5): se guardan SIEMPRE el valor leido y el valor
final. Por eso una foto tiene varias transcripciones -la referencia humana y
una por version de lectura- en vez de una fila que se va pisando. Sin ese par
no se puede medir nada: solo se veria el dato ya corregido, que siempre parece
perfecto.
"""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base

ORIGEN_REFERENCIA = "referencia"   # transcripcion humana: el patron de medida
ORIGEN_LECTURA = "lectura"         # lo que saco el modelo


class Foto(Base):
    """Una foto de un parte o de una bitacora.

    OJO: aqui solo vive la FICHA de la foto. El archivo no se guarda en la base
    ni se versiona ni se sirve por la API (AGENTS.md §9).
    """
    __tablename__ = "foto"

    id: Mapped[str] = mapped_column(String(40), primary_key=True)
    tipo_doc: Mapped[str] = mapped_column(String(20))        # parte | bitacora
    # buenas | letra | calidad | tachones | lances
    perfil: Mapped[str] = mapped_column(String(30))
    nombre_archivo: Mapped[str | None] = mapped_column(String(255), default=None)
    notas: Mapped[str | None] = mapped_column(Text, default=None)
    creada: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    transcripciones: Mapped[list["Transcripcion"]] = relationship(
        back_populates="foto", cascade="all, delete-orphan")


class Transcripcion(Base):
    __tablename__ = "transcripcion"
    __table_args__ = (
        UniqueConstraint("foto_id", "origen", "version_lectura", name="uq_transcripcion"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    foto_id: Mapped[str] = mapped_column(ForeignKey("foto.id", ondelete="CASCADE"))
    origen: Mapped[str] = mapped_column(String(20))
    # Modelo + version de prompt que produjo la lectura. Sin esto no se pueden
    # comparar dos versiones entre si.
    version_lectura: Mapped[str] = mapped_column(String(120), default="")
    creada: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    foto: Mapped[Foto] = relationship(back_populates="transcripciones")
    valores: Mapped[list["Valor"]] = relationship(
        back_populates="transcripcion", cascade="all, delete-orphan")


class Valor(Base):
    """Un campo de una transcripcion.

    `ruta` situa el campo dentro del documento: "marea", "lance[0]",
    "cuadricula[1].captura[0]". Es lo que permite comparar la referencia con la
    lectura sin suponer que las filas vienen en el mismo orden.
    """
    __tablename__ = "valor"
    __table_args__ = (
        UniqueConstraint("transcripcion_id", "ruta", "campo", name="uq_valor"),
        Index("ix_valor_campo", "campo"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    transcripcion_id: Mapped[int] = mapped_column(
        ForeignKey("transcripcion.id", ondelete="CASCADE"))
    nivel: Mapped[str] = mapped_column(String(20))
    campo: Mapped[str] = mapped_column(String(60))
    ruta: Mapped[str] = mapped_column(String(60), default="marea")
    valor: Mapped[str | None] = mapped_column(Text, default=None)
    confianza: Mapped[str] = mapped_column(String(10), default="alta")
    # Marcado por el humano al transcribir: si una persona no lo pudo leer,
    # no es un fallo del modelo y no cuenta en el denominador.
    ilegible: Mapped[bool] = mapped_column(Boolean, default=False)

    transcripcion: Mapped[Transcripcion] = relationship(back_populates="valores")


class Correccion(Base):
    """Correccion manual del veredicto automatico de un campo.

    La comparacion referencia/lectura es automatica, pero no siempre acierta:
    dos formas de escribir la misma especie pueden ser la misma lectura buena.
    Quien revisa puede corregir el resultado, y queda registrado quien y por que.
    """
    __tablename__ = "correccion"
    __table_args__ = (UniqueConstraint("foto_id", "ruta", "campo", name="uq_correccion"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    foto_id: Mapped[str] = mapped_column(ForeignKey("foto.id", ondelete="CASCADE"))
    ruta: Mapped[str] = mapped_column(String(60))
    campo: Mapped[str] = mapped_column(String(60))
    resultado: Mapped[str] = mapped_column(String(10))    # ok | error | vacio | ilegible
    motivo: Mapped[str | None] = mapped_column(Text, default=None)
    revisado_por: Mapped[str | None] = mapped_column(String(80), default=None)
    creada: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
