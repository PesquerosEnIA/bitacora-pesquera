#!/usr/bin/env python3
"""Resumen por campo de la evaluacion de la prueba (20 fotos).

Ver AGENTS.md §7 (indicadores) y §10 (nunca reportar una precision global).

Uso:  python evaluacion/resumen.py [ruta_csv]

Lee el CSV de evaluacion (una fila por foto+campo) y dice, campo a campo,
si se puede automatizar. El veredicto es por campo, nunca global: lo util
es saber que columnas del parte dejan de teclearse, no una nota media.
"""
import csv
import sys
from collections import defaultdict

RUTA_POR_DEFECTO = "evaluacion/plantilla-evaluacion.csv"
RESULTADOS = ("ok", "error", "vacio", "ilegible")


def veredicto(ok, error, vacio, evaluables):
    """Criterio del protocolo (docs/02-PROTOCOLO-PILOTO.md, dia 10)."""
    if evaluables == 0:
        return "sin datos"
    p_ok = ok / evaluables
    p_err = error / evaluables
    if p_err > 0.02:
        return "NO automatizable (error alto)"
    if p_ok >= 0.95:
        return "automatizable"
    if vacio > 0:
        return "automatizable con revision"
    return "revisar caso a caso"


def main(ruta):
    try:
        with open(ruta, newline="", encoding="utf-8-sig") as f:
            filas = list(csv.DictReader(f, delimiter=";"))
    except FileNotFoundError:
        sys.exit(f"No existe el fichero: {ruta}")

    cuentas = defaultdict(lambda: defaultdict(int))
    niveles = {}
    fotos = set()
    sin_clasificar = 0

    for fila in filas:
        campo = (fila.get("campo") or "").strip()
        if not campo:
            continue
        res = (fila.get("resultado") or "").strip().lower()
        if not res:
            continue  # fila aun sin rellenar
        if res not in RESULTADOS:
            sin_clasificar += 1
            continue
        niveles[campo] = (fila.get("nivel") or "").strip()
        cuentas[campo][res] += 1
        fotos.add((fila.get("foto_id") or "").strip())

    if not cuentas:
        sys.exit("CSV sin filas evaluadas todavia: rellena la columna 'resultado' "
                 f"con uno de {', '.join(RESULTADOS)}.")

    print(f"\nFotos con datos: {len(fotos)}   Campos evaluados: {len(cuentas)}")
    if sin_clasificar:
        print(f"AVISO: {sin_clasificar} filas con 'resultado' no reconocido (ignoradas).")
    print()
    ancho = max(18, max(len(c) for c in cuentas))
    cab = f"{'nivel':11} {'campo':{ancho}} {'ok':>4} {'err':>4} {'vac':>4} {'ileg':>5} {'%ok':>6}  veredicto"
    print(cab)
    print("-" * len(cab))

    orden = {"marea": 0, "cuadricula": 1, "captura": 2, "lance": 3, "veda": 4, "control": 5}
    for campo in sorted(cuentas, key=lambda c: (orden.get(niveles.get(c, ""), 9), c)):
        c = cuentas[campo]
        ok, err, vac, ileg = c["ok"], c["error"], c["vacio"], c["ilegible"]
        evaluables = ok + err + vac  # ilegible no cuenta contra el modelo
        p_ok = f"{100 * ok / evaluables:5.1f}%" if evaluables else "    -"
        print(f"{niveles.get(campo,''):11} {campo:{ancho}} {ok:4} {err:4} {vac:4} {ileg:5} {p_ok:>6}  "
              f"{veredicto(ok, err, vac, evaluables)}")

    total_err = sum(c["error"] for c in cuentas.values())
    print(f"\nLecturas erroneas en total: {total_err}. "
          "Cada una es un dato malo que entra sin que nadie lo vea: revisalas una a una.")
    print("Con ~20 fotos, un solo error ya supera el 2%: el veredicto es una senal de cribado,\n"
          "no una tasa de acierto estadisticamente solida. Sirve para decidir que mirar, no para\n"
          "publicar un porcentaje.\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else RUTA_POR_DEFECTO)
