/** Cliente de la API.
 *
 *  En la compilación de demostración (VITE_DEMO=1) se sustituye por un cliente
 *  que vive entero en el navegador, con datos ficticios: no hay servidor, no
 *  hay base de datos y no sale nada de la máquina de quien la abre.
 */
import { clienteDemo, ES_DEMO } from "./demo/cliente";
import type { ClienteApi, Comparacion, CorreccionEntrada, Esquema, Foto,
              Resumen, Transcripcion, ValorEntrada } from "./tipos";

export * from "./tipos";

async function pedir<T>(ruta: string, opciones?: RequestInit): Promise<T> {
  const r = await fetch(`/api${ruta}`, {
    headers: { "Content-Type": "application/json" },
    ...opciones,
  });
  if (!r.ok) {
    let detalle = `${r.status} ${r.statusText}`;
    try {
      const cuerpo = await r.json();
      if (cuerpo?.detail) detalle = typeof cuerpo.detail === "string"
        ? cuerpo.detail : JSON.stringify(cuerpo.detail);
    } catch { /* la respuesta no era JSON; nos quedamos con el estado */ }
    throw new Error(detalle);
  }
  return r.status === 204 ? (undefined as T) : r.json();
}

const clienteReal: ClienteApi = {
  esquema: () => pedir<Esquema>("/esquema"),
  fotos: () => pedir<Foto[]>("/fotos"),
  crearFoto: (f: Partial<Foto>) =>
    pedir<Foto>("/fotos", { method: "POST", body: JSON.stringify(f) }),
  guardarTranscripcion: (fotoId, origen, version, valores: ValorEntrada[]) =>
    pedir<unknown>(`/fotos/${fotoId}/transcripcion`, {
      method: "PUT",
      body: JSON.stringify({ origen, version_lectura: version, valores }),
    }),
  transcripciones: (fotoId) => pedir<Transcripcion[]>(`/fotos/${fotoId}/transcripciones`),
  lanzarLectura: (fotoId) =>
    pedir<unknown>(`/fotos/${fotoId}/lectura`, { method: "POST" }),
  comparacion: (fotoId?: string) =>
    pedir<Comparacion[]>(`/evaluacion/comparacion${fotoId ? `?foto_id=${fotoId}` : ""}`),
  corregir: (c: CorreccionEntrada) =>
    pedir<void>("/evaluacion/correccion", { method: "POST", body: JSON.stringify(c) }),
  resumen: () => pedir<Resumen>("/evaluacion/resumen"),
};

export const api: ClienteApi = ES_DEMO ? clienteDemo : clienteReal;
export { ES_DEMO };
