import { useEffect, useState } from "react";
import { api, type Resumen } from "../api";
import { BarraProporcion } from "../componentes/BarraProporcion";
import { Leyenda } from "../componentes/Estado";

const COLOR_VEREDICTO: Record<string, string> = {
  "automatizable": "var(--ok)",
  "automatizable con revisión": "var(--vacio)",
  "NO automatizable (error alto)": "var(--error)",
  "sin datos": "var(--tinta-2)",
  "revisar caso a caso": "var(--tinta-2)",
};

const ICONO_VEREDICTO: Record<string, string> = {
  "automatizable": "✓",
  "automatizable con revisión": "○",
  "NO automatizable (error alto)": "✕",
  "sin datos": "—",
  "revisar caso a caso": "?",
};

/** El resultado de la prueba: qué campos se automatizan y cuáles no.
 *  A propósito no hay un número global. Que el modelo lea bien la fecha y mal
 *  los kilos no es "80 % de acierto": son dos campos con destinos distintos. */
export function Veredicto() {
  const [resumen, setResumen] = useState<Resumen | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => { api.resumen().then(setResumen).catch((e) => setError(e.message)); }, []);

  if (error) return <div className="error-caja">{error}</div>;
  if (!resumen) return <div className="panel">Calculando…</div>;

  return (
    <section className="panel">
      <h2>Veredicto por campo</h2>
      <p className="nota">
        {resumen.fotos} fotos · {resumen.campos} campos evaluados ·{" "}
        {resumen.total_errores} lecturas erróneas en total.
      </p>

      {resumen.aviso && (
        <div className="aviso">
          <strong>Señal de cribado, no una tasa publicable.</strong> {resumen.aviso}
        </div>
      )}

      <Leyenda />

      <table>
        <thead>
          <tr>
            <th>Nivel</th><th>Campo</th><th>Reparto</th>
            <th className="num">Correcto</th><th className="num">Vacío</th>
            <th className="num">Error</th><th className="num">Ilegible</th>
            <th className="num">% correcto</th><th>Veredicto</th>
          </tr>
        </thead>
        <tbody>
          {resumen.por_campo.map((c) => (
            <tr key={c.campo}>
              <td className="nivel">{c.nivel}</td>
              <td className="campo">{c.campo}</td>
              <td><BarraProporcion cuenta={c} /></td>
              <td className="num">{c.ok}</td>
              <td className="num">{c.vacio}</td>
              <td className="num" style={{ fontWeight: c.error > 0 ? 700 : 400 }}>{c.error}</td>
              <td className="num">{c.ilegible}</td>
              <td className="num">
                {c.porcentaje_ok === null ? "—" : `${(c.porcentaje_ok * 100).toFixed(0)} %`}
              </td>
              <td>
                <span className="etiqueta" style={{ color: COLOR_VEREDICTO[c.veredicto] }}>
                  <span className="icono" aria-hidden="true">
                    {ICONO_VEREDICTO[c.veredicto] ?? "?"}
                  </span>
                  {c.veredicto}
                </span>
              </td>
            </tr>
          ))}
          {resumen.por_campo.length === 0 && (
            <tr><td colSpan={9} className="vacio-texto">
              Todavía no hay campos evaluados.
            </td></tr>
          )}
        </tbody>
      </table>

      <p className="nota" style={{ marginTop: 18, marginBottom: 0 }}>
        El criterio es el del protocolo: ≥ 95 % correcto y casi sin errores →
        automatizable; mucho vacío y poco error → automatizable con revisión;
        más de un 2 % de error → no automatizable todavía. <code>Ilegible</code> no
        cuenta en el denominador: si una persona tampoco lo pudo leer, no es fallo
        del modelo.
      </p>
    </section>
  );
}
