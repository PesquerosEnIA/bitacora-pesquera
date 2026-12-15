import { useEffect, useState } from "react";
import { api, type Comparacion as Fila, type Foto, type Resultado } from "../api";
import { Etiqueta, Leyenda, ORDEN } from "../componentes/Estado";

/** Lo que leyó la persona frente a lo que leyó el modelo, campo a campo.
 *  La clasificación es automática, pero quien revisa puede corregirla: dos
 *  formas de escribir la misma especie pueden ser la misma lectura buena. */
export function Comparacion() {
  const [fotos, setFotos] = useState<Foto[]>([]);
  const [fotoId, setFotoId] = useState("");
  const [filas, setFilas] = useState<Fila[]>([]);
  const [soloDudoso, setSoloDudoso] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => { api.fotos().then(setFotos).catch((e) => setError(e.message)); }, []);
  useEffect(() => {
    api.comparacion(fotoId || undefined).then(setFilas).catch((e) => setError(e.message));
  }, [fotoId]);

  async function corregir(f: Fila, resultado: Resultado) {
    try {
      await api.corregir({ foto_id: f.foto_id, ruta: f.ruta, campo: f.campo, resultado });
      setFilas(await api.comparacion(fotoId || undefined));
    } catch (e) { setError((e as Error).message); }
  }

  // Por defecto se ocultan los campos correctos: lo que necesita revisión son
  // los errores y los vacíos, y hacerlos buscar entre aciertos entrena a
  // aprobar sin mirar.
  const visibles = soloDudoso
    ? filas.filter((f) => f.resultado === "error" || f.resultado === "vacio")
    : filas;

  return (
    <section className="panel">
      <h2>Comparación campo a campo</h2>
      <p className="nota">
        La columna que importa es <strong>Error</strong>: un campo vacío obliga a mirar,
        uno mal leído entra en los datos sin que nadie lo vea.
      </p>

      <div className="fila" style={{ marginBottom: 16 }}>
        <div style={{ minWidth: 220 }}>
          <label htmlFor="filtro">Foto</label>
          <select id="filtro" value={fotoId} onChange={(e) => setFotoId(e.target.value)}>
            <option value="">Todas</option>
            {fotos.map((f) => <option key={f.id} value={f.id}>{f.id}</option>)}
          </select>
        </div>
        <button type="button" className="menor" aria-pressed={soloDudoso}
                onClick={() => setSoloDudoso(!soloDudoso)}>
          Solo lo que hay que mirar
        </button>
        <span className="nivel" style={{ paddingBottom: 6 }}>
          {visibles.length} de {filas.length} campos
        </span>
      </div>

      <Leyenda />
      {error && <div className="error-caja">{error}</div>}

      <table>
        <thead>
          <tr>
            <th>Foto</th><th>Campo</th><th>Referencia</th>
            <th>Leído por el modelo</th><th>Confianza</th>
            <th>Resultado</th><th>Corregir a</th>
          </tr>
        </thead>
        <tbody>
          {visibles.map((f) => (
            <tr key={`${f.foto_id}|${f.ruta}|${f.campo}`}>
              <td className="campo">{f.foto_id}</td>
              <td>
                <div className="campo">{f.campo}</div>
                <div className="nivel">{f.ruta}</div>
              </td>
              <td>{f.valor_referencia ?? <span className="vacio-texto">—</span>}</td>
              <td>{f.valor_leido ?? <span className="vacio-texto">sin leer</span>}</td>
              <td className="nivel">{f.confianza_modelo ?? "—"}</td>
              <td>
                <Etiqueta estado={f.resultado} />
                {f.corregido_a_mano && <div className="nivel">corregido a mano</div>}
              </td>
              <td>
                <div style={{ display: "flex", gap: 4 }}>
                  {ORDEN.map((r) => (
                    <button key={r} className="menor" type="button"
                            aria-pressed={f.resultado === r}
                            title={`Marcar como ${r}`}
                            onClick={() => corregir(f, r)}>
                      {r === "ok" ? "✓" : r === "vacio" ? "○" : r === "error" ? "✕" : "—"}
                    </button>
                  ))}
                </div>
              </td>
            </tr>
          ))}
          {visibles.length === 0 && (
            <tr><td colSpan={7} className="vacio-texto">
              {filas.length === 0
                ? "No hay nada que comparar todavía: hace falta una transcripción de referencia y una lectura del modelo para la misma foto."
                : "Ningún campo quedó marcado para revisar. Quita el filtro para ver los correctos."}
            </td></tr>
          )}
        </tbody>
      </table>
    </section>
  );
}
