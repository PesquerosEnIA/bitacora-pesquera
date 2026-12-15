# fotos/

Aquí van las 20 fotos del piloto. **No se versionan en git** (ver `.gitignore`).

Motivo: una foto de un parte lleva nombre de buque, patrón, fechas y posiciones de pesca.
Es dato sensible de negocio y contiene datos personales. No entra en un repositorio
ni se sube a ningún servicio antes de resolver el punto abierto en
`docs/02-PROTOCOLO-PILOTO.md` (proveedor, contrato, soberanía del dato).

## Nombrado

`foto_NN_<perfil>.jpg`, con `<perfil>` ∈ `buenas`, `letra`, `calidad`, `tachones`, `lances`.

Ejemplo: `foto_07_letra.jpg`

El `foto_id` del CSV de evaluación es `foto_NN`.

## Referencia manual

La transcripción humana de cada foto va en `referencia/foto_NN.json`, con el esquema de
`esquema/campos.json`. Esa carpeta tampoco se versiona.
