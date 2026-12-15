import { ESTADOS, ORDEN } from "./Estado";
import type { Cuenta } from "../api";

/** Barra apilada de proporcion por campo.
 *  No sustituye a los numeros: la tabla los lleva al lado, que es la "vista de
 *  tabla" que exige la regla de relieve cuando un color de estado no llega a
 *  3:1 de contraste. */
export function BarraProporcion({ cuenta }: { cuenta: Cuenta }) {
  const total = cuenta.ok + cuenta.error + cuenta.vacio + cuenta.ilegible;
  if (total === 0) return <div className="barra vacia" title="Sin datos" />;

  const valores: Record<string, number> = {
    ok: cuenta.ok, vacio: cuenta.vacio, error: cuenta.error, ilegible: cuenta.ilegible,
  };

  return (
    <div className="barra" role="img"
         aria-label={ORDEN.filter((r) => valores[r] > 0)
           .map((r) => `${ESTADOS[r].etiqueta}: ${valores[r]}`).join(", ")}>
      {ORDEN.filter((r) => valores[r] > 0).map((r) => (
        <span
          key={r}
          style={{ background: ESTADOS[r].color, flexGrow: valores[r] }}
          title={`${ESTADOS[r].etiqueta}: ${valores[r]} de ${total}`}
        />
      ))}
    </div>
  );
}
