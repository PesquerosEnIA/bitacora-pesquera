# Protocolo del primer paso (2 semanas)

Objetivo de la ficha: *"Juntar 20 fotos de partes y probar con un asistente qué campos lee bien y cuáles no."*

El entregable de estas 2 semanas **no es un sistema**. Es una respuesta a una pregunta:
*¿qué campos se pueden automatizar hoy y cuáles necesitan a una persona sí o sí?*
Con eso se decide si el proyecto sigue, y con qué alcance.

## Semana 1 — Reunir y etiquetar

### Día 1 · Decidir qué documento se fotografía
**Esta decisión va antes que ninguna otra.** El parte de pesca y la bitácora de a bordo no tienen la
misma granularidad: el parte agrega la captura **por cuadrícula**, la bitácora la registra **por lance**
(ver [03-CHUBUT-CAMPOS-MINIMOS.md](03-CHUBUT-CAMPOS-MINIMOS.md) §1).

Si las 20 fotos son de partes, el proyecto **no puede** responder "en qué lance" —la pregunta de la
ficha—, solo "en qué cuadrícula". Conviene que entren fotos de los dos documentos, para saber qué se
puede leer de cada uno.

### Día 1-2 · Validar el esquema
Revisar el modelo de [AGENTS.md §5](../AGENTS.md) con el jefe de flota sobre un parte y una bitácora
en blanco. Quitar lo que no existe, añadir lo que falta, resolver los `[SUPUESTO — verificar]`.
Sin esto cerrado, las 20 fotos se etiquetan dos veces.

Confirmar también si la flota tiene **permiso nacional, provincial o ambos**: decide qué plazo legal
aplica y, con él, si el indicador de rapidez está bien planteado.

### Día 2-4 · Juntar las 20 fotos
No 20 fotos bonitas. **20 fotos representativas**, repartidas así:

| Perfil | Nº | Por qué |
|---|---|---|
| Buenas condiciones (plano, con luz, letra clara) | 6 | Línea base: si falla aquí, no sigue |
| Letra difícil o distinta (2-3 patrones distintos) | 5 | La variable que más pesa |
| Foto torcida, con sombra, con reflejo o arrugada | 5 | Es la foto real de a bordo |
| Parte con tachones, correcciones o añadidos al margen | 2 | Lo que rompe cualquier lectura automática |
| Parte con muchos lances (página llena o continuada) | 2 | Prueba la estructura, no solo el texto |

Y repartidas también entre **parte de pesca** y **bitácora de a bordo**, según lo decidido el día 1.

De al menos **3 buques distintos** y **2 patrones distintos** `[SUPUESTO — verificar]` que la flota tenga esa variedad.

### Día 4-5 · Verdad de referencia
Alguien que sepa leer un parte transcribe **a mano** las 20 fotos al esquema.
Esto es el patrón de medida; sin él no hay piloto, solo impresiones.
Se anota también qué campos ese humano **no pudo leer**: si una persona no lo lee,
no es un fallo del modelo, es un fallo de la foto o del papel.

## Semana 2 — Probar y medir

### Día 6-8 · Pasar las 20 fotos
Mismo prompt para todas, una pasada, sin retocar entre fotos.
Si se cambia el prompt, se vuelven a pasar **las 20** y se anota como versión nueva.
Comparar manzanas con manzanas es la mitad del valor de este piloto.

### Día 8-9 · Rellenar la evaluación
Volcar en `evaluacion/plantilla-evaluacion.csv`: una fila por (foto, campo).
Clasificar cada campo como:

| Resultado | Significado |
|---|---|
| `ok` | Coincide con la referencia |
| `error` | Leyó algo distinto — **el caso caro**: entra mal y nadie lo ve |
| `vacio` | No leyó y lo marcó como dudoso — coste bajo, es el comportamiento deseado |
| `ilegible` | El humano tampoco pudo leerlo — no cuenta contra el modelo |

### Día 10 · Decidir
Ejecutar `python evaluacion/resumen.py` y llevar la tabla por campo al jefe de flota.

**Criterio de decisión por campo**, no global:

- **≥ 95 % `ok` y casi sin `error`** → campo automatizable, carga directa.
- **Mucho `vacio`, poco `error`** → automatizable con revisión; el coste es tiempo, no riesgo.
- **`error` por encima de ~2 %** → campo **no** automatizable todavía. Se teclea a mano o se rediseña el parte en papel.

Es perfectamente válido que el resultado sea *"fecha, buque y lances sí; kilos por especie no"*.
Eso ya elimina la mayor parte del tecleo y es un piloto exitoso.

## Qué queda fuera de estas 2 semanas

Integración con el sistema de gestión, app de a bordo, carga automática, usuarios, permisos.
Nada de eso se toca hasta que la tabla por campo esté sobre la mesa.

## Punto a resolver antes de subir fotos a ningún servicio

Las fotos del parte llevan nombre de buque, patrón y posiciones de pesca. Es información sensible
de negocio y hay datos personales (patrón, tripulación). Antes de pasar las 20 fotos por un modelo
hay que fijar: **con qué proveedor, bajo qué contrato, y si los datos salen de la UE**.
Si la flota es cliente del sector público o entra en el perímetro del SGSI corporativo,
esta decisión se valida contra el alcance ENS antes del día 6. `[SUPUESTO — verificar]` si aplica a este caso.

A esto se suma que el parte es una **declaración jurada**: declarar volúmenes distintos a los reales
o falsear especies está prohibido y sancionado (AGENTS.md §12). Procesar estas fotos no es solo un tema
de confidencialidad; el dato que sale alimenta un documento con firma y responsabilidad legal detrás.

## Advertencia sobre el tamaño de la muestra

Con 20 fotos, un solo error en un campo ya supera el 2 %. El veredicto por campo es una **señal de
cribado** —dice qué mirar—, no una tasa de acierto defendible. No se publica como porcentaje
ni se lleva a un comité como "precisión del X %". Si una decisión de inversión depende del número
exacto, hacen falta bastantes más partes.
