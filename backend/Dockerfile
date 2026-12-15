FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY backend/pyproject.toml ./pyproject.toml
RUN pip install --no-cache-dir \
      "fastapi>=0.115" "uvicorn[standard]>=0.32" "sqlalchemy>=2.0" \
      "pydantic>=2.9" "pydantic-settings>=2.6" "psycopg[binary]>=3.2" \
      "python-multipart>=0.0.12"

COPY backend/app ./app
# El esquema de campos vive fuera del backend y es la unica fuente del modelo.
COPY esquema /esquema
ENV BITACORA_RUTA_ESQUEMA=/esquema/campos.json

# Usuario sin privilegios.
RUN useradd --create-home --uid 10001 bitacora
USER bitacora

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
