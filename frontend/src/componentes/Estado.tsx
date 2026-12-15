import type { Resultado } from "../api";

/** El color nunca va solo: cada estado lleva icono y etiqueta.
 *  Es la regla de la guia de visualizacion para la paleta de estado, y
 *  ademas aqui hace falta de verdad: `error` y `vacio` tienen consecuencias
 *  muy distintas y confundirlos de un vistazo seria caro. */
export const ESTADOS: Record<Resultado, { icono: string; etiqueta: string; color: string }> = {
  ok:       { icono: "✓", etiqueta: "Correcto",  color: "var(--ok)" },
  vacio:    { icono: "○", etiqueta: "Vacío",     color: "var(--vacio)" },
  error:    { icono: "✕", etiqueta: "Error",     color: "var(--error)" },
  ilegible: { icono: "—", etiqueta: "Ilegible",  color: "var(--ilegible)" },
};

export const ORDEN: Resultado[] = ["ok", "vacio", "error", "ilegible"];

export function Etiqueta({ estado }: { estado: Resultado }) {
  const e = ESTADOS[estado];
  return (
    <span className="etiqueta" style={{ color: e.color }}>
      <span className="icono" aria-hidden="true">{e.icono}</span>
      {e.etiqueta}
    </span>
  );
}

export function Leyenda() {
  return (
    <div className="leyenda">
      {ORDEN.map((r) => (
        <span key={r}>
          <span className="punto" style={{ background: ESTADOS[r].color }} aria-hidden="true" />
          <span className="icono" aria-hidden="true">{ESTADOS[r].icono}</span>
          {ESTADOS[r].etiqueta}
          {r === "ilegible" && " (no cuenta)"}
        </span>
      ))}
    </div>
  );
}
