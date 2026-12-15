/** Cliente de demostración: la aplicación entera dentro del navegador.
 *
 *  No hay servidor, no hay base de datos y no sale ni un byte de la máquina de
 *  quien la abre. Los datos son ficticios: ninguna flota, persona ni posición
 *  de pesca real (AGENTS.md §9).
 *
 *  La instantánea de `datos.json` la produjo el backend REAL: las
 *  clasificaciones ok/error/vacío/ilegible salieron de `app/evaluacion.py`, no
 *  están escritas a mano. Lo único que se recalcula aquí es la agregación por
 *  campo, para que corregir un resultado mueva el veredicto en pantalla.
 */
import type {
  ClienteApi, Comparacion, CorreccionEntrada, Cuenta, Esquema,
  Foto, Resumen, Transcripcion, ValorEntrada,
} from "../tipos";

export const ES_DEMO = import.meta.env.VITE_DEMO === "1";

// Mismos umbrales que `backend/app/evaluacion.py`. Si cambian allí, cambian
// aquí: el backend es la fuente, esto es un espejo para la demostración.
const UMBRAL_OK = 0.95;
const UMBRAL_ERROR = 0.02;
const NIVELES = ["marea", "cuadricula", "captura", "lance", "veda", "control"];

type Instantanea = {
  esquema: Esquema;
  fotos: Foto[];
  comparacion: Comparacion[];
  resumen: Resumen;
  transcripciones: Record<string, Transcripcion[]>;
};

let estado: Instantanea | null = null;

/** Carga perezosa: en la compilación normal este fichero nunca se descarga.
 *  Va como estático y no empaquetado, para no inflar el bundle ni la
 *  comprobación de tipos con una instantánea de 200 kB. */
async function datos(): Promise<Instantanea> {
  if (!estado) {
    const r = await fetch(`${import.meta.env.BASE_URL}demo/datos.json`);
    if (!r.ok) throw new Error("No se pudieron cargar los datos de la demostración");
    estado = (await r.json()) as Instantanea;
  }
  return estado;
}

function veredicto(c: Omit<Cuenta, "veredicto" | "evaluables" | "porcentaje_ok">): string {
  const evaluables = c.ok + c.error + c.vacio;   // `ilegible` no cuenta
  if (evaluables === 0) return "sin datos";
  if (c.error / evaluables > UMBRAL_ERROR) return "NO automatizable (error alto)";
  if (c.ok / evaluables >= UMBRAL_OK) return "automatizable";
  if (c.vacio > 0) return "automatizable con revisión";
  return "revisar caso a caso";
}

function recalcular(e: Instantanea): Resumen {
  const nivelDe = new Map(e.esquema.campos.map((c) => [c.nombre, c.nivel]));
  const cuentas = new Map<string, Cuenta>();

  for (const fila of e.comparacion) {
    let c = cuentas.get(fila.campo);
    if (!c) {
      c = { campo: fila.campo, nivel: nivelDe.get(fila.campo) ?? fila.nivel,
            ok: 0, error: 0, vacio: 0, ilegible: 0,
            evaluables: 0, porcentaje_ok: null, veredicto: "sin datos" };
      cuentas.set(fila.campo, c);
    }
    c[fila.resultado] += 1;
  }

  const porCampo = [...cuentas.values()].map((c) => {
    const evaluables = c.ok + c.error + c.vacio;
    return {
      ...c, evaluables,
      porcentaje_ok: evaluables ? c.ok / evaluables : null,
      veredicto: veredicto(c),
    };
  }).sort((a, b) =>
    (NIVELES.indexOf(a.nivel) - NIVELES.indexOf(b.nivel)) || a.campo.localeCompare(b.campo));

  const fotos = new Set(e.comparacion.map((c) => c.foto_id)).size;
  const errores = porCampo.reduce((n, c) => n + c.error, 0);

  return {
    fotos, campos: porCampo.length, total_errores: errores,
    muestra_pequena: fotos < 50,
    aviso: fotos < 50
      ? `Muestra de ${fotos} fotos: un solo error ya supera cualquier umbral fino. ` +
        "El veredicto es una señal de cribado para decidir qué mirar, no una tasa " +
        "de acierto publicable."
      : null,
    por_campo: porCampo,
  };
}

export const clienteDemo: ClienteApi = {
  async esquema(): Promise<Esquema> {
    return (await datos()).esquema;
  },

  async fotos(): Promise<Foto[]> {
    return (await datos()).fotos;
  },

  async crearFoto(f: Partial<Foto>): Promise<Foto> {
    const e = await datos();
    if (e.fotos.some((x) => x.id === f.id)) {
      throw new Error(`Ya existe una foto con id '${f.id}'`);
    }
    const nueva: Foto = {
      id: f.id!, tipo_doc: f.tipo_doc ?? "parte", perfil: f.perfil ?? "buenas",
      nombre_archivo: f.nombre_archivo ?? null, notas: f.notas ?? null,
      creada: new Date().toISOString(), tiene_referencia: false, tiene_lectura: false,
    };
    e.fotos.push(nueva);
    return nueva;
  },

  async guardarTranscripcion(fotoId: string, origen: string, version: string,
                             valores: ValorEntrada[]): Promise<unknown> {
    const e = await datos();
    const lista = (e.transcripciones[fotoId] ??= []);
    const i = lista.findIndex((t) => t.origen === origen);
    const t: Transcripcion = { origen, version_lectura: version, valores };
    if (i >= 0) lista[i] = t; else lista.push(t);

    const foto = e.fotos.find((f) => f.id === fotoId);
    if (foto) {
      if (origen === "referencia") foto.tiene_referencia = true;
      else foto.tiene_lectura = true;
    }
    // La demostración no vuelve a clasificar: eso lo hace el backend real.
    // Lo que se guarda aquí se ve en la transcripción, no en la comparación.
    return t;
  },

  async transcripciones(fotoId: string): Promise<Transcripcion[]> {
    return (await datos()).transcripciones[fotoId] ?? [];
  },

  async lanzarLectura(): Promise<unknown> {
    // Mismo mensaje que devuelve el backend real, a propósito.
    throw new Error(
      "No hay proveedor de lectura configurado. Antes de activarlo hay que " +
      "resolver con qué herramienta se procesan las fotos, bajo qué contrato " +
      "y dónde se procesa el dato (AGENTS.md §9 y §13, pregunta 3). " +
      "Las fotos de partes llevan zonas y volúmenes de pesca: no salen del " +
      "proyecto sin aprobación del responsable.",
    );
  },

  async comparacion(fotoId?: string): Promise<Comparacion[]> {
    const e = await datos();
    return fotoId ? e.comparacion.filter((c) => c.foto_id === fotoId) : e.comparacion;
  },

  async corregir(c: CorreccionEntrada): Promise<void> {
    const e = await datos();
    const fila = e.comparacion.find(
      (x) => x.foto_id === c.foto_id && x.ruta === c.ruta && x.campo === c.campo);
    if (fila) {
      fila.resultado = c.resultado;
      fila.corregido_a_mano = true;
    }
  },

  async resumen(): Promise<Resumen> {
    return recalcular(await datos());
  },
};
