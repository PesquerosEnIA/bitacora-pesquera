"""Conexion a la base. SQLite por defecto para poder trabajar sin levantar nada;
Postgres en docker-compose."""
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from .config import ajustes


class Base(DeclarativeBase):
    pass


url = ajustes().database_url
motor = create_engine(
    url,
    echo=False,
    future=True,
    connect_args={"check_same_thread": False} if url.startswith("sqlite") else {},
)
SesionLocal = sessionmaker(bind=motor, autoflush=False, expire_on_commit=False)


def crear_tablas() -> None:
    from . import modelos  # noqa: F401  (registra los modelos antes de crear)
    Base.metadata.create_all(motor)


def obtener_sesion() -> Iterator[Session]:
    sesion = SesionLocal()
    try:
        yield sesion
    finally:
        sesion.close()
