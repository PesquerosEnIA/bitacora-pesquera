# Campos mínimos — jurisdicción Chubut

Qué campos tiene que tener sí o sí la bitácora, según la norma, y de dónde sale cada uno.
Última revisión: 2026-12-15.

## Nivel de verificación

Cada dato de este documento lleva una marca. **No todas las fuentes valen igual.**

| Marca | Significa |
|---|---|
| ✅ **Oficial** | Leído en sitio oficial (argentina.gob.ar, sistemas.chubut.gov.ar) |
| ⚠️ **No oficial** | Leído en un sitio jurídico privado. Hay que contrastarlo con el Boletín Oficial |
| 🔴 **No verificado** | No se pudo leer la fuente. `[SUPUESTO — verificar]` |

---

## 1. Hallazgo que cambia el proyecto: son DOS documentos distintos

La ficha de la idea habla de "el parte de pesca **o** la bitácora de cada lance". No son lo mismo,
y la diferencia decide el modelo de datos:

| | **Bitácora de a bordo** | **Parte de pesca (DDJJ)** |
|---|---|---|
| Granularidad | **Por lance** | **Por cuadrícula**, agregado |
| Qué registra | Cada calado y virado, con su posición y hora | Kilos por especie en cada cuadrícula, y cuántos lances hubo ahí |
| Quién lo exige | La operación / la empresa | La autoridad (declaración jurada) |
| Responde "¿en qué lance?" | **Sí** | **No** — solo "en qué cuadrícula" |

**El parte oficial argentino NO desagrega por lance.** ✅ Oficial — el instructivo de la
[Res. 167/2009](https://www.argentina.gob.ar/normativa/nacional/resoluci%C3%B3n-167-2009-151249/actualizacion)
declara `CANTIDAD DE LANCES` y `TIEMPO DE PESCA` **por cuadrícula**, junto con los kilos por especie
en esa cuadrícula. No hay casillero de fecha, hora, posición ni captura por lance individual.

> **Consecuencia:** la pregunta de la ficha —"qué se pescó, dónde y **en qué lance**"— solo se puede
> responder leyendo la **bitácora**, no el parte. Si las 20 fotos son de partes, el proyecto puede
> contestar "en qué cuadrícula" y no más. Esto hay que decidirlo antes de juntar las fotos.

---

## 2. El cuadrante: qué es exactamente

✅ Oficial (instructivo Res. 167/2009). Lo que el usuario llama "cuadrante" es la **cuadrícula**,
y se identifica con tres datos, no con uno:

| Campo | Qué se anota |
|---|---|
| `rect_latitud` | Latitud en grados del **límite Norte** del rectángulo estadístico donde se capturó |
| `rect_longitud` | Longitud en grados del **límite Este** del rectángulo |
| `cuadricula` | Cuál de los **cuatro cuartos** del rectángulo. "Corresponde a un cuarto del rectángulo indicado" |

🔴 **No verificado:** las dimensiones del rectángulo en grados y cómo se numeran las cuatro cuadrículas.
El esquema está en una imagen del anexo que no es legible en el texto publicado. `[SUPUESTO — verificar]`
en la Secretaría de Pesca o en el manual de SIFIPA.

**Para el modelo de lectura importa esto:** el cuadrante **no es un texto suelto que el modelo copia**.
O bien está escrito en la hoja (y se transcribe literal), o bien se **deriva** de la posición del lance
por aritmética. Son dos diseños distintos y hay que elegir:

- Si está escrito → se lee literal y se **verifica** contra la posición. Discrepancia = renglón dudoso.
- Si no está escrito → se calcula desde lat/lon, y entonces la posición pasa a ser el campo crítico.

---

## 3. Campos mínimos del parte nacional

✅ Oficial — instructivo (Anexo I-b) de la Res. 167/2009. Nombres **literales** de la norma, en mayúsculas.

⚠️ **Atención a la vigencia:** este formulario fue **sustituido** por el *Parte de Pesca Electrónico*
(Res. 48/2019). Los nombres de abajo son del formulario anterior y son la mejor referencia disponible,
pero **no son el formulario vigente**. El vigente está en SIFIPA y no se pudo leer. `[SUPUESTO — verificar]`

### Encabezado de la marea
`HOJA Nº ___/DE ____ HOJAS` · `VIAJE ANUAL Nº` (correlativo por año calendario) ·
**`NOMBRE DE LA EMBARCACION Y MATRICULA`** · `NOMBRE DE LA EMBARCACION PAREJA Y MATRICULA` ·
`ARMADOR` (razón social) · `TRIPULANTES` · `PUERTO DE ZARPADA` (localidad, fecha y hora de inicio) ·
`PUERTO DE DESEMBARQUE` (localidad, fecha y hora de fin) · `COMBUSTIBLE` (litros) · `MILLAS RECORRIDAS`

### Artes
`ARTES Y UTILES DE PESCA` (casilleros con X, cantidad cuando corresponda, casillero `OTRAS`) ·
`DISPOSITIVO DE SELECTIVIDAD`: `Nombre`, `Tamaño`, `Tipo de malla`, `Luz de malla`

### Declaración de capturas — una columna por área
**`LATITUD`** · **`LONGITUD`** · **`CUADRICULA`** · **`CANTIDAD DE LANCES`** · `TIEMPO DE PESCA` ·
**`ESPECIES`** · **`CAPTURA EN KILOS POR CUADRICULA`** · `CAPTURA TOTAL` (en kilos y en número de cajones o cajas)

### Cierre
`OBSERVACIONES` (fallas, roturas, accidentes, **descartes**, cambios de arte) ·
**`FIRMA Y ACLARACION DEL PATRON DE PESCA`**

**El descarte no tiene casillero propio**: va en observaciones. ✅ Oficial.
Si el proyecto quiere medir descarte, lo tendrá que sacar de texto libre, que es el caso más difícil de leer.

---

## 4. Lo que exige Chubut (provincial)

### Qué hay que declarar
✅ Oficial — **Ley IX N° 157** (Chubut, registro 16/01/2023), art. 19: obligación de los permisionarios
de suministrar *"bajo declaración jurada, información estadística de las capturas obtenidas, esfuerzo
de pesca y posición de sus buques"*.

⚠️ No oficial — **Ley N° 5.639** (2007), art. 12, en el mismo sentido y algo más amplio:
*"información estadística detallada de las capturas obtenidas en aguas de jurisdicción provincial"*,
*"esfuerzo de pesca aplicado, posición de sus buques, artes de pesca utilizados"*.

> 🔴 **Pregunta abierta seria:** las dos leyes conviven en las fuentes y no se pudo establecer cuál deroga
> a cuál. La IX N° 157 es de 2023 y la 5.639 de 2007, pero el texto legible de la IX 157 no menciona a la
> 5.639. **Antes de fijar el modelo hay que confirmar cuál rige.** `[SUPUESTO — verificar]`

### Ámbito de jurisdicción provincial — y por qué es una regla ejecutable
✅ Oficial — Ley IX N° 157, art. 5: *"los espacios marinos delimitados por los paralelos 42° 00 Sur y
46° 00 Sur y dentro de las doce (12) millas marinas, medidas desde la línea de base"*, con excepción de
*"Golfo San José, Golfo Nuevo y Golfo San Jorge, la que se medirá desde la línea imaginaria que une los
cabos que forman su boca"*.

**Esto convierte la regla 3 ("posición fuera de zona") en computable hoy**, sin esperar al jefe de flota:
una posición fuera de 42°–46° S ya es, como mínimo, fuera de jurisdicción provincial. El recorte fino
(12 millas, línea de base, bocas de los golfos) necesita cartografía, pero el filtro grueso es inmediato.

### Tolerancia parte vs. descarga
✅ Oficial — Ley IX N° 157, art. 20 inc. r: la diferencia de volúmenes entre el parte de pesca y lo
constatado en el acta de descarga *"tendrá una tolerancia de diez por ciento (10%) para los peces y de
cinco por ciento (6%) para crustáceos"*, *"tanto para un intervalo positivo como para uno negativo"*.

> ⚠️ **El texto oficial tiene una errata**: dice *"cinco por ciento (6%)"*. Letra y número no coinciden.
> Hay que resolverlo en el Boletín Oficial antes de programar la regla. `[SUPUESTO — verificar]`

Esta tolerancia **sustituye al 1 % propuesto** en la versión anterior del proyecto: aquel era un número
inventado; este sale de la norma y además distingue peces de crustáceos — lo que importa en Chubut,
donde el langostino es crustáceo.

### Captura en bodega en zonas de veda
✅ Oficial — Ley IX N° 157, art. 22: obligación de declarar la captura en bodega al **ingresar y egresar**
de zonas de veda del Chubut, comunicándolo a Prefectura Naval Argentina. Son dos declaraciones más,
con fecha y hora, que la bitácora debería registrar.

### Categoría de flota — y una discrepancia a resolver
| Fuente | Artesanal | Costero / rada o ría ("flota amarilla") | Altura |
|---|---|---|---|
| Ley 5.639, art. 3 ⚠️ | < **9,90 m** de eslora | ≤ 21 m | > 21 m |
| Ley IX N° 157, art. 34 ✅ | < **10,50 m** de eslora de arqueo | ≤ 21 m | — |

🔴 Las dos cifras no coinciden y tampoco la base de medida ("eslora" vs "eslora de arqueo").
La categoría determina qué régimen aplica, así que es una pregunta para la Secretaría de Pesca.

### Falsear la declaración
⚠️ No oficial — Ley 5.639, art. 41 inc. 14: está prohibido *"declarar volúmenes de captura distintos a
los reales, así como falsear la declaración de las especies"*. Sanciones del art. 42: apercibimiento,
multa (1.000 a 2.000.000 de módulos), suspensión del permiso de 1 día a 1 año, decomiso de artes y de captura.

**Esto es lo que convierte "el modelo no inventa" en algo más que una preferencia de diseño.**
Un valor inventado por el modelo, firmado por el patrón, es una declaración jurada falsa.

---

## 5. Plazos: el indicador del proyecto llega tarde

| Dato | Fuente | Nivel |
|---|---|---|
| El parte se presenta "al finalizar cada marea" | Considerandos Res. 167/2009 | ✅ Oficial |
| Parte de Pesca Electrónico: se completa al final de la marea en SIFIPA, con Clave Fiscal del armador, y **el patrón debe confirmarlo electrónicamente** | [Noticia oficial SAGyP](https://www.argentina.gob.ar/noticias/implementan-el-sistema-de-parte-de-pesca-electronico) | ✅ Oficial |
| Plazo inicial de 72 h tras el fin de la marea | Régimen del parte electrónico | ✅ Oficial |
| Plazo **reducido de 72 h a 24 h**, y **no se autoriza la descarga** hasta que el parte esté registrado y confirmado | [Revista Puerto, 2021](https://revistapuerto.com.ar/2021/09/acortan-plazo-para-presentar-el-parte-de-pesca-electronico/) | ⚠️ Prensa — contrastar con la resolución |
| **No se admiten declaraciones rectificatorias** del parte por parte del armador; las enmiendas las dispone de oficio la Dirección Nacional de Coordinación Pesquera | Res. 167/2009, art. 16 | ✅ Oficial |

### Las dos consecuencias que más pesan

**1. El indicador de la ficha mide el momento equivocado.**
"Partes cargados el mismo día de la descarga" asume que la carga va después. Si para buques con permiso
nacional **no se puede descargar sin el parte cargado y confirmado**, entonces el momento crítico es
*antes* de la descarga, no el mismo día. El indicador hay que replantearlo: no es "cargado el mismo día",
es "cargado y confirmado sin demorar la descarga". ⚠️ Confirmar primero si la flota tiene permiso
nacional, provincial o ambos.

**2. No hay segunda oportunidad.**
Sin rectificatorias, un error que pasa la revisión queda. Esto sube muchísimo el valor del paso humano
y cambia dónde se pone el esfuerzo: **más vale un campo vacío que obligue a mirar, que un campo
autocompletado que pase inadvertido.** Es exactamente el contrato de lectura de AGENTS.md §4,
pero ahora con una consecuencia legal detrás, no solo de calidad de dato.

---

## 6. Modelo mínimo resultante

Tres niveles. Los campos **en negrita** son los que la norma exige; el resto son de la bitácora operativa.

```
MAREA
  **embarcacion_nombre**, **embarcacion_matricula**, **armador**
  embarcacion_pareja_nombre, embarcacion_pareja_matricula
  **viaje_anual_nro**, tripulantes
  **puerto_zarpada**, **fecha_zarpada**, **hora_zarpada**
  **puerto_desembarque**, **fecha_desembarque**, **hora_desembarque**
  combustible_litros, millas_recorridas
  **arte_pesca**, dispositivo_selectividad_{nombre,tamano,tipo_malla,luz_malla}
  **firma_patron**, observaciones
  └── CUADRICULA (declaración de capturas: una por área de pesca)
        **rect_latitud** (límite Norte), **rect_longitud** (límite Este), **cuadricula**
        **cantidad_lances**, tiempo_pesca
        └── CAPTURA
              **especie**, **captura_kg_cuadricula**, captura_total_kg, cajones
  └── LANCE (solo bitácora de a bordo; NO lo exige el parte nacional)
        n_lance, fecha, hora_inicio, hora_fin
        lat_inicio, lon_inicio, lat_fin, lon_fin, profundidad_m
        especie, kilos, descarte
```

**La relación entre LANCE y CUADRICULA es el corazón del sistema**, y es donde está el valor real:
si se leen los lances de la bitácora, la cuadrícula del parte **se calcula**, y entonces el parte deja
de tipearse del todo en lugar de solo leerse. Además da una regla de control gratis: la suma de los
kilos de los lances que caen en una cuadrícula tiene que coincidir con los kilos declarados en ella.

---

## 7. Qué falta por verificar (en orden de urgencia)

| # | Qué | Dónde |
|---|---|---|
| 1 | **¿Las 20 fotos son de partes o de bitácoras?** Decide si el proyecto puede responder "en qué lance" | Jefe de flota |
| 2 | ¿La flota tiene permiso nacional, provincial o ambos? Determina qué régimen y qué plazo aplica | Jefe de flota |
| 3 | Formulario **vigente** del Parte de Pesca Electrónico y su instructivo | [sifipa.magyp.gob.ar](https://sifipa.magyp.gob.ar) / Res. 48/2019 |
| 4 | ¿Rige la Ley 5.639 o la Ley IX N° 157? ¿Hay decreto reglamentario con el formulario provincial? | Secretaría de Pesca, Rawson |
| 5 | Dimensiones del rectángulo estadístico y numeración de las 4 cuadrículas | SIFIPA / Secretaría de Pesca |
| 6 | La errata "cinco por ciento (6%)" del art. 20 inc. r | Boletín Oficial de Chubut |
| 7 | ¿El plazo es 24 h y bloquea la descarga? | Resolución que modificó el plazo |
| 8 | Eslora de la categoría artesanal: 9,90 m o 10,50 m | Secretaría de Pesca |

---

## Fuentes

- [Resolución 167/2009, texto actualizado — argentina.gob.ar](https://www.argentina.gob.ar/normativa/nacional/resoluci%C3%B3n-167-2009-151249/actualizacion) ✅ Oficial. Formulario e instructivo del Parte de Pesca Final (sustituido en 2019)
- [Ley IX N° 157, digesto de Chubut](https://sistemas.chubut.gov.ar/digesto/sistema/consulta.php?idile1=82707) ✅ Oficial. **El texto se leyó truncado en el art. 39**: el capítulo de infracciones no se pudo verificar
- [Ley N° 5.639 de Chubut](https://www.ecofield.net/Legales/Chubut/ley5639_CHU.htm) ⚠️ No oficial. Contrastar con el Boletín Oficial provincial
- [Implementan el Sistema de Parte de Pesca Electrónico — argentina.gob.ar](https://www.argentina.gob.ar/noticias/implementan-el-sistema-de-parte-de-pesca-electronico) ✅ Oficial
- [Disposición 26/2022, módulo SIFIPA](https://www.argentina.gob.ar/normativa/nacional/norma-373625/actualizacion) ✅ Oficial
- [Acortan plazo para presentar el parte de pesca electrónico — Revista Puerto](https://revistapuerto.com.ar/2021/09/acortan-plazo-para-presentar-el-parte-de-pesca-electronico/) ⚠️ Prensa
- [Digesto Chubut IX-157 (PDF)](https://www.dgrchubut.gov.ar/wp-content/uploads/IX%20157.pdf) 🔴 Redirige a `arech.gob.ar`; no se pudo leer
