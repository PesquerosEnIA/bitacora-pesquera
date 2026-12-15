/** Cliente de la API. Un solo sitio donde se habla con el backend. */

export type Campo = {
  nombre: string; nivel: string; tipo: string;
  obligatorio: boolean; leido: boolean; supuesto: boolean;
  literal: boolean; critico: boolean; nota: string | null;
};

export type Regla = {
  id: number; texto: string; parametro: string | null;
  activa: boolean; parcial: boolean; requiere: string | null;
  motivo_inactiva: string | null;
};

export type Esquema = {
  version: string; niveles: string[]; campos: Campo[];
  reglas: Regla[]; contrato_lectura: string[];
};

export type Foto = {
  id: string; tipo_doc: string; perfil: string;
  nombre_archivo: string | null; notas: string | null;
  creada: string; tiene_referencia: boolean; tiene_lectura: boolean;
};

export type ValorEntrada = {
  nivel: string; campo: string; ruta?: string;
  valor: string | null; confianza?: string; ilegible?: boolean;
};

export type Comparacion = {
  foto_id: string; ruta: string; nivel: string; campo: string;
  valor_referencia: string | null; valor_leido: string | null;
  confianza_modelo: string | null; resultado: Resultado;
  corregido_a_mano: boolean;
};

export type Resultado = "ok" | "error" | "vacio" | "ilegible";

export type Cuenta = {
  campo: string; nivel: string;
  ok: number; error: number; vacio: number; ilegible: number;
  evaluables: number; porcentaje_ok: number | null; veredicto: string;
};

export type Resumen = {
  fotos: number; campos: number; total_errores: number;
  muestra_pequena: boolean; aviso: string | null; por_campo: Cuenta[];
};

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

export const api = {
  esquema: () => pedir<Esquema>("/esquema"),
  fotos: () => pedir<Foto[]>("/fotos"),
  crearFoto: (f: Partial<Foto>) =>
    pedir<Foto>("/fotos", { method: "POST", body: JSON.stringify(f) }),
  guardarTranscripcion: (fotoId: string, origen: string,
                         version: string, valores: ValorEntrada[]) =>
    pedir<unknown>(`/fotos/${fotoId}/transcripcion`, {
      method: "PUT",
      body: JSON.stringify({ origen, version_lectura: version, valores }),
    }),
  transcripciones: (fotoId: string) =>
    pedir<{ origen: string; version_lectura: string; valores: ValorEntrada[] }[]>(
      `/fotos/${fotoId}/transcripciones`),
  lanzarLectura: (fotoId: string) =>
    pedir<unknown>(`/fotos/${fotoId}/lectura`, { method: "POST" }),
  comparacion: (fotoId?: string) =>
    pedir<Comparacion[]>(`/evaluacion/comparacion${fotoId ? `?foto_id=${fotoId}` : ""}`),
  corregir: (c: { foto_id: string; ruta: string; campo: string;
                  resultado: Resultado; motivo?: string; revisado_por?: string }) =>
    pedir<void>("/evaluacion/correccion", { method: "POST", body: JSON.stringify(c) }),
  resumen: () => pedir<Resumen>("/evaluacion/resumen"),
};
