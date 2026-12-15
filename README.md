# Bitácora pesquera

Que lo que se escribe a bordo no se vuelva a teclear en tierra.
Foto del parte o de la bitácora → tabla cargada a tiempo, con una persona
revisando solo lo dudoso.

**Jurisdicción:** Provincia del Chubut, Argentina.
**Estado:** prueba de 2 semanas. La aplicación existe y funciona; el producto, todavía no.

### ▶ [Ver la demostración](https://pesquerosenia.github.io/bitacora-pesquera/)

Datos **ficticios**, sin servidor y sin base de datos: corre entera en tu navegador y no
sale nada de tu equipo. Ningún buque, persona ni posición de pesca de esa pantalla es real.

---

## Lo primero que hay que saber

**El parte de pesca y la bitácora de a bordo no son el mismo documento.**
El parte —que es una **declaración jurada** ante la autoridad— agrega la captura
**por cuadrícula**. La bitácora la registra **por lance**.

La pregunta de la que nace el proyecto es *"qué se pescó, dónde y **en qué lance**"*.
Solo la bitácora la responde. Si las 20 fotos de la prueba son de partes, el proyecto
puede contestar "en qué cuadrícula" y no más.

Las tres decisiones que sostienen todo lo demás:

- **El veredicto es por campo.** Que el modelo lea bien la fecha y mal los kilos no
  es "80 % de acierto": es un campo que se automatiza y otro que no.
- **Vacío es mejor que inventado.** El parte lo firma el patrón bajo juramento y no
  admite rectificatorias del armador. Un campo vacío obliga a mirar; uno autocompletado
  pasa inadvertido.
- **"Dudoso" lo deciden reglas verificables**, nunca la confianza que reporta el modelo.

---

## Qué hace la versión 1

Es la herramienta para ejecutar la prueba de 2 semanas:

| Pantalla | Para qué |
|---|---|
| **Fotos** | La ficha de cada una de las 20 fotos. El archivo nunca entra aquí |
| **Transcribir** | La transcripción humana de referencia y la lectura del modelo, por separado |
| **Comparación** | Campo a campo, con filtro para ver solo lo que hay que revisar |
| **Veredicto** | Qué campos se automatizan y cuáles no. Por campo, nunca un número global |

Lo que **no** hace todavía: leer las fotos. El proveedor de lectura viene en modo
`stub` y falla a propósito, explicando qué decisión falta. No es un hueco de
implementación: las fotos no salen del proyecto sin aprobación del responsable.

---

## Arrancar

### Con Docker

```bash
cp .env.example .env
docker compose up --build
# aplicación en http://localhost:8080 · API en http://localhost:8000/docs
```

### A mano

```bash
# Backend (Python 3.11+)
cd backend
python -m venv .venv && . .venv/Scripts/activate   # en Linux/Mac: . .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload                       # http://localhost:8000/docs

# Frontend (Node 22+), en otra terminal
cd frontend
npm install
npm run dev                                         # http://localhost:5173
```

Sin configurar nada, el backend usa SQLite y no hace falta levantar una base.

### Comprobar

```bash
cd backend && pytest -q && ruff check app tests
cd frontend && npm run typecheck && npm run build
```

### La demostración en local

```bash
cd frontend
VITE_DEMO=1 npm run build && VITE_DEMO=1 npm run preview
# http://localhost:4173/bitacora-pesquera/
```

`VITE_DEMO=1` cambia el cliente de la API por uno que vive en el navegador
(`src/demo/cliente.ts`) y sirve una instantánea de datos ficticios. Esa instantánea la
generó el **backend real**: las clasificaciones ok/error/vacío/ilegible salen de
`app/evaluacion.py`, no están escritas a mano.

---

## Estructura

```
AGENTS.md         Las reglas de trabajo. Si eres un agente de IA, empieza aquí
docs/             Ficha de la idea, marco normativo, normalización y protocolo
esquema/          campos.json — el modelo de datos, única fuente de la verdad
backend/          FastAPI + SQLAlchemy
  app/esquema.py    Carga campos.json: el backend NO redefine los campos
  app/reglas.py     Las 12 reglas de "lo dudoso"
  app/lectura.py    El contrato de extracción y el prompt, versionados
  app/evaluacion.py Comparación y veredicto por campo
frontend/         React + Vite + TypeScript
evaluacion/       Plantilla CSV y resumen por campo, sin dependencias
fotos/            Las 20 fotos y su transcripción manual. NO se versionan
```

**`esquema/campos.json` es la única fuente del modelo de datos.** El backend lo lee al
arrancar y el frontend construye los formularios desde `/api/esquema`. Añadir un campo
es tocar un fichero, no cuatro.

---

## Documentación

| | |
|---|---|
| [AGENTS.md](AGENTS.md) | Reglas de trabajo, modelo de datos, las 12 reglas, preguntas abiertas |
| [docs/03-CHUBUT-CAMPOS-MINIMOS.md](docs/03-CHUBUT-CAMPOS-MINIMOS.md) | **Qué exige la norma**, con fuentes y nivel de verificación de cada dato |
| [docs/02-PROTOCOLO-PILOTO.md](docs/02-PROTOCOLO-PILOTO.md) | La prueba de 2 semanas, día a día |
| [docs/01-ESQUEMA-CAMPOS.md](docs/01-ESQUEMA-CAMPOS.md) | Normalización: el paso posterior a la lectura |
| [docs/00-FICHA-IDEA.md](docs/00-FICHA-IDEA.md) | La ficha original de la idea |

---

## Datos sensibles — este repositorio es público

Las fotos de partes llevan **nombre de buque, patrón, zonas y volúmenes de pesca**:
información comercial sensible y datos personales. No entran en git, no se guardan en
la base de datos de la aplicación y no se envían a ningún servicio sin aprobación del
responsable.

El `.gitignore` y un trabajo de CI lo comprueban en cada push. Los ejemplos y las
pruebas usan buques y personas **ficticios**, a propósito.

---

## Puntos abiertos que bloquean

1. **¿Las fotos son de partes o de bitácoras?** → decide qué puede responder el producto.
2. **¿Permiso nacional, provincial o ambos?** → decide el plazo legal y si el indicador está bien planteado.
3. **¿Con qué herramienta se procesan las fotos y bajo qué contrato?** → bloquea la lectura.

La lista completa, con responsable, está en [AGENTS.md §13](AGENTS.md).

---

## Licencia

[MIT](LICENSE).
