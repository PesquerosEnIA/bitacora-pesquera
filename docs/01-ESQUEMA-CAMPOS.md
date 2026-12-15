# Normalización y lectura

> **El modelo de datos canónico está en [AGENTS.md §5](../AGENTS.md) y en
> [esquema/campos.json](../esquema/campos.json). Este documento no lo repite:** explica el paso que
> va *después* de la lectura, que es donde se pierde o se conserva la trazabilidad.
> Dos listas de campos acaban siempre en dos listas distintas.

## Por qué la normalización va separada de la lectura

La lectura produce lo que hay en el papel. La normalización lo convierte en algo consultable:
`"MERL"` → `merluza`, `43°12'N` → `43.2`, `8 cajones` → `160 kg`.

Si las dos cosas pasan en el mismo paso, un error de lectura y un error de conversión se vuelven
indistinguibles. El renglón dice `160 kg` y nadie puede saber si en el papel ponía 8 cajones
y el peso por cajón estaba mal, o si ponía 9 cajones y el modelo leyó 8.

Por eso cada campo normalizado conserva su origen literal al lado (`especie` / `especie_norm`,
`latitud_inicio` / `lat_inicio_dec`). Ocupa el doble y vale el doble.

## Las cuatro conversiones

### 1. Especie → lista cerrada
Entrada: lo escrito en el papel, incluyendo abreviaturas y nombres locales.
Tabla de sinónimos definida por el jefe de flota. `[SUPUESTO — verificar]` no existe todavía
(pregunta abierta 8).

Lo que **no** se hace: pedirle al modelo que adivine la especie. Si `especie` no está en la tabla,
el renglón se marca con la regla 5 y lo resuelve una persona. Cada resolución humana es una entrada
nueva para la tabla de sinónimos: la lista se construye con la prueba, no antes.

### 2. Posición → decimal
Entrada: grados y minutos tal como están en la hoja. Conversión aritmética, determinista, sin modelo.
Si el literal no es interpretable, el decimal queda vacío y el literal se conserva igual: un
`43°1?'N` ilegible sigue siendo información útil para quien revise.

### 3. Posición → cuadrícula
Solo si la cuadrícula **no** viene escrita en la hoja. Es aritmética sobre la grilla de rectángulos
estadísticos, no una lectura. `[SUPUESTO — verificar]` las dimensiones del rectángulo y la numeración
de los cuatro cuartos (pregunta abierta 6).

Si la cuadrícula **sí** viene escrita, se lee literal y el cálculo sirve para **contrastarla**:
discrepancia entre lo escrito y lo calculado = regla 11. Nunca se pisa el valor del papel con el calculado.

### 4. Cajones → kilos
Solo si la flota anota cajones (pregunta abierta 7). Peso estándar por especie, definido por el
jefe de flota. **Nunca sustituye a `kilos`**: se usa para la regla 7, que compara ambos. Si cajones
y kilos no cuadran, el renglón es dudoso; no se elige un ganador automáticamente.

## Campos derivados: la regla

Un campo derivado (`leido: false` en el esquema) **nunca** lo rellena el modelo de visión.
Si aparece un valor en un campo derivado que no salió de su cálculo, es un fallo del pipeline,
no un dato.

Esto incluye `total_lance`, que **no** es derivado aunque lo parezca: es el total escrito en la hoja.
Calcularlo destruiría la regla 6, que existe precisamente para comparar lo escrito con la suma.
Lo mismo vale para `cuadricula`: lo escrito en la hoja y lo calculado desde la posición se guardan
por separado (`cuadricula` y `cuadricula_calculada`), porque compararlos es una regla.

## Qué se guarda de cada campo

| | |
|---|---|
| `valor_leido` | Lo que sacó el modelo. No se toca nunca más |
| `valor_final` | Lo que quedó tras la revisión. Igual al leído si nadie lo cambió |
| `confianza_modelo` | Se guarda. **No decide nada** (AGENTS.md §6) |
| `version_lectura` | Modelo + versión de prompt. Sin esto no se puede comparar entre versiones |

El par leído/final es lo que hace medible el indicador 2 de AGENTS.md §7. Si solo se guarda el final,
los datos parecen perfectos y el proyecto no puede demostrar nada.

## Supuestos pendientes en el modelo

| Campo | Qué falta | Pregunta abierta |
|---|---|---|
| `arte_pesca` | La lista cerrada | 7 |
| `cajones` | Si la flota los anota, y el kg por cajón | 7 |
| `especie_norm` | La tabla de sinónimos | 8 |
| `descarte` | Si es kg, un sí/no o un renglón aparte | 14 |
| `cuadricula` | La numeración de los 4 cuartos del rectángulo | 6 |

Mientras un supuesto siga abierto, el campo se lee literal y no se normaliza. Leer sin normalizar
es útil; normalizar con una tabla inventada no lo es.
