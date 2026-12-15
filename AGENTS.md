# AGENTS.md — Bitácora pesquera (Chubut)

Instrucciones para agentes de IA (Claude Code, Codex, Cursor, Copilot…) que trabajen en este proyecto.
Formato: [AGENTS.md](https://agents.md). Última actualización: 2026-12-15.

> **Si solo vas a leer cuatro cosas:** el modelo no inventa, y aquí eso es una firma bajo declaración
> jurada (§4) · "dudoso" lo deciden reglas, no la confianza del modelo (§6) · parte y bitácora **no son
> el mismo documento** (§5) · las fotos no salen del proyecto (§9).

---

## 1. Resumen del proyecto

Bitácora digital para el sector pesquero. La primera idea en prueba es **"Bitácora sin tipeo"**:
el capitán fotografía el parte o la bitácora, un modelo lo lee y completa la tabla, y el jefe de flota
revisa solo lo dudoso.

| | |
|---|---|
| **Pregunta que responde** | Qué se pescó, dónde y en qué lance, sin cargarlo a mano al volver |
| **Jurisdicción** | **Provincia del Chubut, Argentina** — y, si la flota tiene permiso nacional, también el régimen nacional |
| **Responsable de negocio** | Jefe de flota |
| **Estado** | Fase de prueba (2 semanas). La aplicación existe y funciona; el producto, todavía no |
| **Marco normativo** | [docs/03-CHUBUT-CAMPOS-MINIMOS.md](docs/03-CHUBUT-CAMPOS-MINIMOS.md) — **leer antes de tocar el modelo de datos** |
| **Diseño de la prueba** | [docs/02-PROTOCOLO-PILOTO.md](docs/02-PROTOCOLO-PILOTO.md) |
| **Qué decide la prueba** | Qué campos se automatizan y cuáles se siguen tecleando. No decide si "funciona" |

**Esto no es un formato interno.** El parte de pesca es una **declaración jurada** ante la autoridad.
Lo que el proyecto quita es el segundo tecleo, no el documento. El papel sigue siendo el original:
ante discrepancia entre la carga digital y la hoja, manda la hoja.

---

## 2. Idioma y estilo

- Todo el contenido —documentos, interfaz, mensajes, nombres de campo y comentarios de código— va en **español**.
- Usar los términos del sector tal como aparecen en el parte (§3), no traducciones ni sinónimos "técnicos".
  Es `lance`, no `set`; es `marea`, no `viaje`; es `cuadrícula`, no `cuadrante` ni `celda`.
- Nombres de campo: minúsculas, sin tildes ni espacios, con `_`. La lista canónica está en §5 y en
  [esquema/campos.json](esquema/campos.json). **Ningún fichero inventa su propio nombre para un campo.**
- Unidades: kilos (`kg`), profundidad en metros, posiciones en grados y minutos **tal como están en el papel**,
  guardando además el decimal calculado en un campo aparte.
- Fechas `AAAA-MM-DD`; horas `HH:MM` (24 h). Una hora de fin menor que la de inicio es un cruce de medianoche
  o un error: lo resuelve la regla 8, no el modelo.

---

## 3. Glosario

| Término | Significado |
|---|---|
| Parte de pesca | Declaración jurada ante la autoridad. **Agrega la captura por cuadrícula, no por lance** |
| Bitácora de a bordo | Registro operativo del buque, **lance a lance**. Es el único que responde "en qué lance" |
| Marea | Un viaje completo del buque, desde que zarpa hasta la descarga |
| Lance | Cada vez que se cala y se vira la red dentro de una marea |
| Rectángulo estadístico | Área de declaración. Se identifica por la latitud de su límite **Norte** y la longitud de su límite **Este** |
| Cuadrícula | **Un cuarto** de un rectángulo estadístico. Es el "cuadrante" del que habla la gente |
| Descarga | Desembarco de la captura en puerto |
| Acta de descarga | Lo que constata la inspección al descargar. Se compara con el parte (regla 10) |
| Descarte | Captura que se devuelve al mar. En el parte **no tiene casillero**: va en observaciones |
| Cajón | Unidad de envase; se convierte a kg con un peso estándar por especie |
| Flota amarilla | Fresqueros costeros / de rada o ría, de 21 m de eslora o menos |
| Jefe de flota | Quien revisa y aprueba los partes antes de cerrar la marea |
| Renglón | Una fila de la tabla: una especie dentro de una cuadrícula (parte) o de un lance (bitácora) |
| Valor leído / valor final | Lo que sacó el modelo / lo que quedó tras la revisión humana |

---

## 4. Cómo lee el modelo (el contrato de extracción)

Tres reglas, en este orden de prioridad:

1. **Literal antes que interpretado.** El modelo transcribe lo que ve. Convertir especie a lista cerrada,
   posición a decimal, cajones a kilos o posición a cuadrícula es un **paso posterior**, con tablas del
   jefe de flota y resultado auditable. Mezclar lectura y normalización convierte un error de lectura
   en un dato sin rastro.
2. **Vacío antes que plausible.** Campo ilegible → `null`. Nunca una suposición, nunca "lo más probable".
3. **Nada fuera del papel.** El modelo no completa totales sumando, no deduce la fecha del lance siguiente,
   no corrige un número de lance salteado, no calcula la cuadrícula. Esos huecos son información:
   los detectan las reglas de §6.

> **Por qué esto pesa más que cualquier otra regla del proyecto.**
> El parte lo firma el patrón de pesca bajo juramento. Declarar volúmenes distintos a los reales o
> falsear especies está expresamente prohibido y se sanciona con multa, suspensión del permiso y decomiso
> (ver §14). **Un valor inventado por el modelo y firmado por el patrón es una declaración jurada falsa.**
> Además, no se admiten rectificatorias del armador: el error no se arregla después.
>
> Técnicamente, las reglas de §6 atrapan incoherencias estructurales, pero un valor inventado **coherente**
> —una especie verosímil, un peso dentro de rango— las pasa todas. El único control contra eso es el
> contrato de arriba, más el parte completo revisado al azar (§7).

El modelo puede reportar su confianza, y se guarda. **No decide nada** (ver §6).

---

## 5. Modelo de datos

**Dos documentos distintos, con granularidad distinta.** Confundirlos es el error más caro del proyecto.
Detalle y fundamento normativo en [docs/03-CHUBUT-CAMPOS-MINIMOS.md](docs/03-CHUBUT-CAMPOS-MINIMOS.md).

```
MAREA ─┬─ CUADRICULA ── CAPTURA      ← lo que exige el parte (DDJJ)
       └─ LANCE ─────── CAPTURA      ← lo que registra la bitácora de a bordo
```

El parte declara **cuántos lances** hubo en cada cuadrícula y **cuántos kilos por especie**, pero no
qué pasó en cada lance. Solo la bitácora responde "en qué lance".

Campos **obligatorios por norma** en negrita. `[SUPUESTO — verificar]` marca lo no confirmado.

### Marea
| Campo | Tipo | Notas |
|---|---|---|
| **`embarcacion_nombre`** | texto | Como figura en el permiso de pesca |
| **`embarcacion_matricula`** | texto | |
| **`armador`** | texto | Razón social |
| `embarcacion_pareja_nombre`, `embarcacion_pareja_matricula` | texto | Si opera a la pareja. **Cada buque declara su propia captura** |
| **`viaje_anual_nro`** | entero | Correlativo dentro del año calendario |
| `tripulantes` | entero | |
| **`puerto_zarpada`**, **`fecha_zarpada`**, **`hora_zarpada`** | texto/fecha/hora | |
| **`puerto_desembarque`**, **`fecha_desembarque`**, **`hora_desembarque`** | texto/fecha/hora | `fecha_desembarque` es el origen del indicador de §7 |
| `combustible_litros`, `millas_recorridas` | número | |
| **`arte_pesca`** | texto | Lista cerrada `[SUPUESTO — verificar]` |
| `disp_selectividad_nombre`, `_tamano`, `_tipo_malla`, `_luz_malla` | texto | |
| `observaciones` | texto | Fallas, roturas, accidentes, **descartes**, cambios de arte |
| **`firma_patron`** | texto | Firma y aclaración del patrón de pesca |

### Cuadrícula (declaración de capturas — una por área de pesca)
| Campo | Tipo | Notas |
|---|---|---|
| **`rect_latitud`** | texto | Latitud del límite **Norte** del rectángulo estadístico |
| **`rect_longitud`** | texto | Longitud del límite **Este** del rectángulo |
| **`cuadricula`** | texto | Cuál de los 4 cuartos. Numeración `[SUPUESTO — verificar]` |
| **`cantidad_lances`** | entero | Lances realizados en esa cuadrícula |
| `tiempo_pesca` | número | Horas efectivas de pesca en la cuadrícula |
| `cuadricula_calculada` | texto | **Derivado** de la posición de los lances. Si difiere de `cuadricula` → regla 11 |

### Captura (dentro de cuadrícula o de lance)
| Campo | Tipo | Notas |
|---|---|---|
| **`especie`** | texto | Literal del papel |
| `especie_norm` | texto | **Derivado**: mapeo a lista cerrada. Si no mapea → regla 5 |
| **`kilos`** | número | Campo crítico |
| `captura_total_kg` | número | Total declarado en la hoja. **No se calcula**: la regla 6 lo compara con la suma |
| `cajones` | número | El parte admite declarar el total en kg y en número de cajones o cajas |
| `descarte` | número | `[SUPUESTO — verificar]` si es kg, sí/no o renglón aparte. En el parte va en observaciones |

### Lance (solo bitácora de a bordo; el parte nacional **no** lo exige)
| Campo | Tipo | Notas |
|---|---|---|
| `n_lance` | entero | Correlativo dentro de la marea |
| `fecha_lance`, `hora_inicio`, `hora_fin` | fecha/hora | |
| `lat_inicio`, `lon_inicio`, `lat_fin`, `lon_fin` | texto | Literal del papel (grados y minutos) |
| `lat_inicio_dec`, `lon_inicio_dec`, `lat_fin_dec`, `lon_fin_dec` | número | **Derivados** |
| `profundidad_m` | número | |

### Veda (Chubut)
| Campo | Tipo | Notas |
|---|---|---|
| `bodega_ingreso_veda_kg`, `fecha_hora_ingreso_veda` | número/fecha | Captura en bodega al entrar en zona de veda |
| `bodega_egreso_veda_kg`, `fecha_hora_egreso_veda` | número/fecha | Y al salir. Se comunica a Prefectura Naval Argentina |

### Control (no sale de la foto)
`foto_id` · `estado` (`leido` → `dudoso` → `corregido` → `aprobado`) · `aprobado_por` ·
`reglas_disparadas` · `version_lectura` (modelo + versión de prompt)

**Guardar siempre el valor leído y el valor final de cada campo.** Sin ese par no hay forma de medir
la calidad: solo se vería el dato ya corregido, que siempre parece perfecto.

### Estados
```
leido ──(ninguna regla)──────────────────► aprobado
  │
  └──(alguna regla)──► dudoso ──(humano)──► corregido ──► aprobado
```
`aprobado` lo pone una persona, nunca el sistema. Si el humano confirma el valor leído sin cambiarlo,
va directo a `aprobado` y **no** cuenta como corrección en §7.

---

## 6. Reglas de "lo dudoso"

Un renglón es **dudoso** cuando rompe una regla fija.
**No usar la confianza que reporta el modelo como criterio.** Se guarda, no decide.

| # | Regla | Parámetro | ¿Hoy? |
|---|---|---|---|
| 1 | Campo obligatorio vacío | — | **Sí** |
| 2 | Kilos fuera del rango por especie y buque | Rangos por especie/buque | No |
| 3 | Posición fuera de la jurisdicción | **42°00'S–46°00'S** (filtro grueso, ya disponible) + 12 mn y bocas de golfos (fino) | **Sí, parcial** |
| 4 | Salto de posición imposible entre lances seguidos | Velocidad máxima por buque | No |
| 5 | Especie que no mapea a la lista cerrada | Lista de especies y sinónimos | No |
| 6 | Suma de kilos por especie ≠ total declarado | Tolerancia `[SUPUESTO — verificar]` | **Sí** |
| 7 | Cajones × kg por cajón muy distinto de los kilos | kg por cajón por especie | No |
| 8 | Fecha u hora fuera de la marea, o fin antes que inicio | — | **Sí** |
| 9 | Número de lance repetido o salteado | — | **Sí** |
| 10 | **Parte vs. acta de descarga fuera de tolerancia** | **10 % peces / 6 % crustáceos** (Ley IX N° 157, art. 20 r) | **Sí**, si hay acta |
| 11 | **Cuadrícula declarada ≠ cuadrícula calculada desde la posición** | Grilla de rectángulos | No |
| 12 | **Suma de kilos de los lances de una cuadrícula ≠ kilos declarados en ella** | Tolerancia | **Sí**, si hay bitácora y parte |

**Reglas activas en la prueba: 1, 3 (grueso), 6, 8, 9, 10, 12.** Las demás necesitan datos de la flota
(§13). Un agente que proponga "activar las reglas" sin esos parámetros está proponiendo código que no
se puede ejecutar: implementar las activas y dejar las demás **declaradas e inactivas**, con el parámetro
marcado `[SUPUESTO — verificar]`.

**Severidad.** Las reglas no son iguales: 1, 6, 7, 10 y 12 tocan kilos (dato de negocio y de la DDJJ);
3, 4 y 11 tocan posición (dónde se pescó, que es lo que fiscaliza la autoridad); 8 y 9 tocan la
integridad de la marea. `[SUPUESTO — verificar]` si el jefe de flota quiere bloquear el cierre de marea
con todas o solo con las de kilos.

> **Regla 10, aviso:** la tolerancia sale de la norma, pero el texto oficial dice *"cinco por ciento (6%)"*
> —letra y número no coinciden—. Resolverlo en el Boletín Oficial antes de programarla.
> Hasta entonces, usar el valor más estricto y marcarlo.

---

## 7. Indicadores

Nunca reportar un promedio general solo. Siempre por campo.

**1. Rapidez — partes cargados a tiempo**
`partes cargados dentro del plazo ÷ partes de esa descarga`. Umbral: 9 de cada 10.
Por debajo → el jefe de flota revisa los pendientes antes de cerrar la marea.

> ⚠️ **Este indicador está en revisión.** "El mismo día de la descarga" asume que la carga va después
> de descargar. Si la flota tiene permiso nacional, el parte electrónico debe estar registrado y
> confirmado **antes** de autorizar la descarga, con un plazo que se habría reducido de 72 h a 24 h.
> Si se confirma, el indicador correcto no es "cargado el mismo día" sino "cargado y confirmado sin
> demorar la descarga". Ver §13, pregunta 2.

**2. Calidad — campos corregidos ÷ campos leídos, por campo**
Denominador: campos que el modelo leyó con valor. Numerador: campos cuyo valor final difiere del leído.
Se calcula y se publica **por campo**. La rapidez no garantiza dato correcto.

**3. Reglas — aciertos y falsas alarmas** (solo durante la prueba)
De los renglones marcados `dudoso`, cuántos tenían error real y cuántos no.
Una regla con muchas falsas alarmas se desactiva: entrena a la gente a aprobar sin mirar.

**4. Control de fondo — un parte completo al azar por marea, revisado entero**
Es el **único** indicador que detecta un valor inventado coherente, porque no depende de que ninguna
regla se dispare. Si se recorta algo por falta de tiempo, que no sea esto.

---

## 8. Alcance

**Dentro:** leer la foto, llenar la tabla, marcar lo dudoso, medir.

**Fuera por ahora:** integración con SIFIPA o con cualquier sistema oficial, presentación de la
declaración ante la autoridad, app para el barco, desarrollo propio de modelos, cambios en la operación
de los buques. La prueba se hace con 20 fotos **existentes**.

> **Límite que no se cruza sin decisión expresa:** el proyecto **prepara** datos para una declaración
> jurada; no la presenta ni la firma. El patrón de pesca firma, y firma lo que ha revisado.

---

## 9. Privacidad y seguridad

- Las fotos de partes contienen datos comerciales sensibles —**zonas y volúmenes de pesca son la
  información más valiosa de una flota**— y datos personales (patrón, tripulantes).
  **No subirlas a servicios externos sin aprobación del responsable.** Incluye pegarlas en un chat,
  adjuntarlas a una incidencia o pasarlas por una API.
- No incluir nombres de tripulantes ni datos personales en ejemplos, pruebas ni documentación.
  Los ejemplos usan buques y personas ficticios.
- Las fotos y sus transcripciones **no se versionan**. Ver [.gitignore](.gitignore) y [fotos/README.md](fotos/README.md).
- No enviar nada fuera del proyecto sin confirmación explícita.
- Antes de procesar las 20 fotos: resolver **con qué herramienta, bajo qué contrato y dónde se procesa el dato**.
  Es la pregunta abierta que bloquea la semana 2.

---

## 10. Cómo trabajar en este proyecto

**Antes de proponer código o herramientas**, leer §13 (preguntas abiertas) y el marco normativo.
Buena parte de lo que parece una decisión técnica aquí es un dato de la flota o de la norma que
todavía no tenemos.

- **Marcar los supuestos, no esconderlos.** Marcador exacto: `[SUPUESTO — verificar]`, en la misma línea
  del dato supuesto. Preguntar lo que no se sabe en vez de inventarlo.
- **No inventar datos del sector ni citar normativa sin verificarla en fuente oficial.** Ni especies,
  ni rangos, ni zonas, ni artículos de ley, ni formatos de parte. Si hace falta un valor de ejemplo,
  que sea obviamente ficticio.
- **Distinguir fuente oficial de fuente secundaria.** `argentina.gob.ar`, `sistemas.chubut.gov.ar` y el
  Boletín Oficial son oficiales; un sitio jurídico privado o una nota de prensa, no. El documento
  [03](docs/03-CHUBUT-CAMPOS-MINIMOS.md) marca el nivel de cada dato: mantener esa marca al citarlo.
- **Una decisión nueva se anota en §14** con fecha.
- **Si cambias un nombre de campo**, cámbialo en los cuatro sitios a la vez: §5, `esquema/campos.json`,
  la plantilla de evaluación y `evaluacion/resumen.py`. Un nombre desalineado rompe la medición en silencio.
- **No reportar una precisión global.** Si alguien pregunta "¿qué tal funciona?", la respuesta es la tabla
  por campo. Con 20 fotos, un solo error ya supera cualquier umbral fino: los números de la prueba son
  **señal de cribado**, no una tasa publicable.

### Estructura del repositorio
```
AGENTS.md                      Este fichero. La fuente de las reglas de trabajo
README.md                      Puerta de entrada para personas
docs/00-FICHA-IDEA.md          La ficha original de la idea
docs/01-ESQUEMA-CAMPOS.md      Normalización: el paso posterior a la lectura
docs/02-PROTOCOLO-PILOTO.md    La prueba de 2 semanas, día a día
docs/03-CHUBUT-CAMPOS-MINIMOS.md  Marco normativo y campos mínimos, con fuentes
docs/IDEA PRINCIPAL/           Material de origen (PDF). Histórico, no se edita
esquema/campos.json            El modelo de §5 legible por máquina. ÚNICA FUENTE
backend/app/esquema.py         Carga campos.json. El backend NO redefine campos
backend/app/dominio.py         Documento, Cuadrícula, Lance, Captura, Valor
backend/app/reglas.py          Las 12 reglas de §6
backend/app/lectura.py         El contrato de §4 y el prompt, versionados
backend/app/evaluacion.py      Comparación y veredicto por campo
backend/app/main.py            La API
frontend/src/paginas/          Fotos, Transcribir, Comparación, Veredicto
evaluacion/                    Plantilla CSV + resumen, sin dependencias
fotos/                         Las 20 fotos y su transcripción manual. No se versiona
```

### Dónde tocar según qué cambies

| Si cambias… | Toca |
|---|---|
| Un campo del modelo | `esquema/campos.json` **y nada más**: backend y frontend lo leen de ahí |
| Una regla | `backend/app/reglas.py` + su entrada en `campos.json` + §6 de este fichero |
| El prompt de extracción | `backend/app/lectura.py`, y sube la `version_lectura` |
| El criterio del veredicto | `backend/app/evaluacion.py` + `evaluacion/resumen.py` + §7 |

---

## 11. Comandos

```bash
# --- Todo junto ---
cp .env.example .env && docker compose up --build   # app :8080 · API :8000/docs

# --- Backend (Python 3.11+) ---
cd backend
pip install -r requirements-dev.txt
uvicorn app.main:app --reload     # sin configurar nada usa SQLite; no hace falta base
pytest -q                         # las pruebas
ruff check app tests              # el estilo que exige CI

# --- Frontend (Node 22+) ---
cd frontend
npm install
npm run dev                       # http://localhost:5173, con proxy a :8000
npm run typecheck && npm run build

# --- Sin levantar nada ---
python evaluacion/resumen.py      # veredicto por campo desde el CSV
python -c "import json;json.load(open('esquema/campos.json',encoding='utf-8'));print('ok')"
```

**Antes de subir nada:** `pytest -q`, `ruff check app tests` y `npm run typecheck`.
Es lo mismo que corre CI, más una comprobación de que no se ha colado ninguna foto,
base de datos ni `.env` en el repositorio.

---

## 12. Marco normativo — resumen

Detalle, citas y nivel de verificación de cada punto: [docs/03-CHUBUT-CAMPOS-MINIMOS.md](docs/03-CHUBUT-CAMPOS-MINIMOS.md).

| Norma | Qué aporta |
|---|---|
| **Ley IX N° 157** (Chubut, 2023) | Ámbito 42°–46° S y 12 mn (art. 5) · DDJJ de capturas, esfuerzo y posición (art. 19) · tolerancia 10 %/6 % parte vs acta de descarga (art. 20 r) · declaración de bodega en zonas de veda (art. 22) |
| **Ley N° 5.639** (Chubut, 2007) | DDJJ de capturas, esfuerzo, posición y artes (art. 12) · categorías de flota (art. 3) · prohibición de declarar volúmenes falsos (art. 41.14) y sanciones (art. 42) |
| **Res. 167/2009** (nacional) | Formulario e instructivo del Parte de Pesca Final: campos, rectángulo y cuadrícula · sin rectificatorias (art. 16). **Formulario sustituido en 2019** |
| **Res. 48/2019 + SIFIPA** (nacional) | Parte de Pesca Electrónico, el formulario vigente. **No se ha podido leer todavía** |

⚠️ **Sin resolver:** cuál de las dos leyes provinciales rige (la IX N° 157 es posterior, pero su texto
legible no menciona a la 5.639). No fijar el modelo de datos como definitivo hasta aclararlo.

---

## 13. Preguntas abiertas

Ordenadas por lo que bloquean. `Resp.` = quién puede contestarla.

| # | Pregunta | Resp. | Bloquea |
|---|---|---|---|
| 1 | **¿Las 20 fotos son de partes o de bitácoras?** | Jefe de flota | Si son partes, el proyecto **no puede** responder "en qué lance". Decide la pregunta misma del proyecto |
| 2 | ¿La flota tiene permiso nacional, provincial o ambos? ¿El plazo es 24 h y bloquea la descarga? | Jefe de flota | El indicador 1 de §7 y todo el encuadre del valor |
| 3 | ¿Las fotos pueden procesarse, con qué herramienta y bajo qué contrato? | Responsable / seguridad | **Toda la semana 2** |
| 4 | Formulario **vigente** del Parte de Pesca Electrónico y su instructivo | Secretaría de Pesca / SIFIPA | La lista definitiva de campos |
| 5 | ¿Rige la Ley 5.639 o la Ley IX N° 157? ¿Hay decreto reglamentario con formulario provincial? | Secretaría de Pesca, Rawson | Los campos mínimos provinciales |
| 6 | Dimensiones del rectángulo estadístico y numeración de las 4 cuadrículas | Secretaría de Pesca / SIFIPA | Reglas 3 (fino) y 11 |
| 7 | ¿El parte anota kilos, cajones o ambos? kg por cajón por especie | Jefe de flota | `cajones` y la regla 7 |
| 8 | Lista de especies y nombres/abreviaturas tal como aparecen en el parte | Jefe de flota | `especie_norm` y la regla 5 |
| 9 | Rangos normales de kilos por lance y especie | Jefe de flota | Regla 2 |
| 10 | Velocidad máxima por buque | Jefe de flota | Regla 4 |
| 11 | ¿Quién carga hoy los partes y cuánto tarda? | Jefe de flota | **La línea de base**: sin esto no se puede afirmar que el proyecto mejoró nada |
| 12 | La errata *"cinco por ciento (6%)"* del art. 20 inc. r | Boletín Oficial de Chubut | Regla 10 |
| 13 | Eslora de la categoría artesanal: 9,90 m o 10,50 m | Secretaría de Pesca | La categoría del buque y su régimen |
| 14 | ¿`descarte` es kg, un sí/no o un renglón aparte? | Jefe de flota | El modelo de datos |

La 1 y la 11 son las que más se olvidan y las que más deciden: la 1 porque cambia qué puede responder
el producto, y la 11 porque sin saber cuánto se tarda hoy, "cargado a tiempo" es un número sin referencia.

---

## 14. Decisiones tomadas

| Fecha | Decisión |
|---|---|
| 2026-12-15 | Medir calidad **por campo** además de rapidez |
| 2026-12-15 | "Dudoso" se define con reglas verificables, no con la confianza del modelo |
| 2026-12-15 | La prueba se hace con 20 fotos existentes, sin tocar la operación de los barcos |
| 2026-12-15 | El modelo transcribe literal; toda normalización es un paso posterior y auditable |
| 2026-12-15 | Campo ilegible → `null`, nunca un valor plausible |
| 2026-12-15 | Se guardan siempre valor leído y valor final; sin el par no hay medición |
| 2026-12-15 | Jurisdicción del proyecto: **Chubut**. El modelo de datos se ancla a la norma, no a un formato interno |
| 2026-12-15 | El modelo de datos separa **parte (por cuadrícula)** de **bitácora (por lance)**: son documentos distintos |
| 2026-12-15 | La tolerancia **10 % peces / 6 % crustáceos** sustituye al 1 % propuesto, que era un número inventado |
| 2026-12-15 | La regla 3 (posición) pasa a activa en su filtro grueso: 42°–46° S sale de la ley, no del jefe de flota |
| 2026-12-15 | El proyecto **prepara** la declaración jurada; no la presenta ni la firma |
| 2026-12-16 | Stack: FastAPI + React + Postgres en monorepo. Python lleva lectura, reglas y normalización; React, la cola de revisión |
| 2026-12-16 | `esquema/campos.json` es la **única fuente** del modelo: el backend lo carga y el frontend lo pide por API. Nadie duplica la lista de campos |
| 2026-12-16 | La v1 es la **herramienta de la prueba**, no el producto: da resultado en 2 semanas y no depende de las preguntas abiertas |
| 2026-12-16 | El proveedor de lectura por defecto es `stub` y **falla a propósito**, explicando qué decisión falta |
| 2026-12-16 | El despliegue queda abierto (Docker Compose, sin proveedor atado) hasta saber dónde puede vivir el dato |
| 2026-12-16 | Repositorio **público** en `PesquerosEnIA`: el `.gitignore` y un trabajo de CI impiden que entren fotos, bases de datos o `.env` |
