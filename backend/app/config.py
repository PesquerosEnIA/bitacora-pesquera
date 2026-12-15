"""Configuracion. Nada de secretos en el codigo: todo por variable de entorno."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

RAIZ_REPO = Path(__file__).resolve().parents[2]


class Ajustes(BaseSettings):
    # Por defecto SQLite para poder trabajar sin levantar nada.
    # En docker-compose se inyecta la URL de Postgres.
    database_url: str = f"sqlite:///{RAIZ_REPO / 'backend' / 'bitacora.db'}"

    # El esquema de campos vive fuera del backend, en la raiz del repo:
    # es la unica fuente del modelo de datos (AGENTS.md §10).
    ruta_esquema: Path = RAIZ_REPO / "esquema" / "campos.json"

    # Las fotos NO se versionan y NO se sirven desde la API.
    directorio_fotos: Path = RAIZ_REPO / "fotos"

    # Proveedor de lectura. "stub" no llama a ningun servicio externo.
    # Cambiarlo exige haber resuelto la pregunta abierta 3 de AGENTS.md §13.
    proveedor_lectura: str = "stub"

    cors_origenes: str = "http://localhost:5173"

    model_config = SettingsConfigDict(
        env_prefix="BITACORA_", env_file=".env", extra="ignore"
    )


@lru_cache
def ajustes() -> Ajustes:
    return Ajustes()
