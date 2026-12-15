import { useEffect, useState } from "react";
import { api, type Foto } from "../api";

const PERFILES = [
  ["buenas", "Buenas condiciones"],
  ["letra", "Letra difícil"],
  ["calidad", "Torcida, sombra o reflejo"],
  ["tachones", "Tachones o correcciones"],
  ["lances", "Muchos lances / página llena"],
] as const;

export function Fotos({ alElegir }: { alElegir: (id: string) => void }) {
  const [fotos, setFotos] = useState<Foto[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [nueva, setNueva] = useState({
    id: "", tipo_doc: "parte", perfil: "buenas", nombre_archivo: "", notas: "",
  });

  const recargar = () => api.fotos().then(setFotos).catch((e) => setError(e.message));
  useEffect(() => { recargar(); }, []);

  async function crear(ev: React.FormEvent) {
    ev.preventDefault();
    setError(null);
    try {
      await api.crearFoto({ ...nueva, nombre_archivo: nueva.nombre_archivo || null,
                            notas: nueva.notas || null });
      setNueva({ ...nueva, id: "", nombre_archivo: "", notas: "" });
      recargar();
    } catch (e) { setError((e as Error).message); }
  }

  return (
    <>
      <div className="aviso">
        <strong>Aquí solo va la ficha de cada foto, nunca el archivo.</strong> Las fotos
        de partes llevan nombre de buque, patrón, zonas y volúmenes de pesca: se quedan
        en <code>fotos/</code>, fuera de git y fuera de esta base de datos.
      </div>

      <section className="panel">
        <h2>Las 20 fotos de la prueba</h2>
        <p className="nota">
          {fotos.length} de 20 registradas. El reparto por perfil está en el protocolo:
          6 en buenas condiciones, 5 de letra difícil, 5 de mala calidad, 2 con tachones
          y 2 con muchos lances.
        </p>
        {error && <div className="error-caja">{error}</div>}
        <table>
          <thead>
            <tr>
              <th>Foto</th><th>Documento</th><th>Perfil</th>
              <th>Referencia</th><th>Lectura</th><th></th>
            </tr>
          </thead>
          <tbody>
            {fotos.map((f) => (
              <tr key={f.id}>
                <td className="campo">{f.id}</td>
                <td>{f.tipo_doc === "parte" ? "Parte de pesca" : "Bitácora de a bordo"}</td>
                <td className="nivel">{f.perfil}</td>
                <td>{f.tiene_referencia ? "✓ cargada" : <span className="vacio-texto">falta</span>}</td>
                <td>{f.tiene_lectura ? "✓ cargada" : <span className="vacio-texto">falta</span>}</td>
                <td><button className="menor" onClick={() => alElegir(f.id)}>Transcribir</button></td>
              </tr>
            ))}
            {fotos.length === 0 && (
              <tr><td colSpan={6} className="vacio-texto">
                Todavía no hay fotos registradas.
              </td></tr>
            )}
          </tbody>
        </table>
      </section>

      <section className="panel">
        <h2>Registrar una foto</h2>
        <p className="nota">
          El identificador es el que se usa en el nombre del archivo:
          <code> foto_07_letra.jpg</code> → <code>foto_07</code>.
        </p>
        <form onSubmit={crear}>
          <div className="rejilla">
            <div>
              <label htmlFor="id">Identificador</label>
              <input id="id" required value={nueva.id} placeholder="foto_01"
                     onChange={(e) => setNueva({ ...nueva, id: e.target.value })} />
            </div>
            <div>
              <label htmlFor="tipo">Documento</label>
              <select id="tipo" value={nueva.tipo_doc}
                      onChange={(e) => setNueva({ ...nueva, tipo_doc: e.target.value })}>
                <option value="parte">Parte de pesca (por cuadrícula)</option>
                <option value="bitacora">Bitácora de a bordo (por lance)</option>
              </select>
            </div>
            <div>
              <label htmlFor="perfil">Perfil de la foto</label>
              <select id="perfil" value={nueva.perfil}
                      onChange={(e) => setNueva({ ...nueva, perfil: e.target.value })}>
                {PERFILES.map(([v, t]) => <option key={v} value={v}>{t}</option>)}
              </select>
            </div>
            <div>
              <label htmlFor="archivo">Nombre del archivo (opcional)</label>
              <input id="archivo" value={nueva.nombre_archivo}
                     onChange={(e) => setNueva({ ...nueva, nombre_archivo: e.target.value })} />
            </div>
          </div>
          <div style={{ marginTop: 14 }}>
            <button className="accion" type="submit">Registrar</button>
          </div>
        </form>
      </section>
    </>
  );
}
