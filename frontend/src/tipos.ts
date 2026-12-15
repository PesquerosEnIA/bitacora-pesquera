/** Tipos compartidos por el cliente real y el de demostración.
 *  Viven aparte para que ambos cumplan exactamente la misma superficie. */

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

export type Resultado = "ok" | "error" | "vacio" | "ilegible";

export type Comparacion = {
  foto_id: string; ruta: string; nivel: string; campo: string;
  valor_referencia: string | null; valor_leido: string | null;
  confianza_modelo: string | null; resultado: Resultado;
  corregido_a_mano: boolean;
};

export type Cuenta = {
  campo: string; nivel: string;
  ok: number; error: number; vacio: number; ilegible: number;
  evaluables: number; porcentaje_ok: number | null; veredicto: string;
};

export type Resumen = {
  fotos: number; campos: number; total_errores: number;
  muestra_pequena: boolean; aviso: string | null; por_campo: Cuenta[];
};

export type Transcripcion = {
  origen: string; version_lectura: string; valores: ValorEntrada[];
};

export type CorreccionEntrada = {
  foto_id: string; ruta: string; campo: string;
  resultado: Resultado; motivo?: string; revisado_por?: string;
};

/** Lo que el resto de la aplicación necesita de un cliente, sea el real o el
 *  de demostración. */
export type ClienteApi = {
  esquema(): Promise<Esquema>;
  fotos(): Promise<Foto[]>;
  crearFoto(f: Partial<Foto>): Promise<Foto>;
  guardarTranscripcion(fotoId: string, origen: string, version: string,
                       valores: ValorEntrada[]): Promise<unknown>;
  transcripciones(fotoId: string): Promise<Transcripcion[]>;
  lanzarLectura(fotoId: string): Promise<unknown>;
  comparacion(fotoId?: string): Promise<Comparacion[]>;
  corregir(c: CorreccionEntrada): Promise<void>;
  resumen(): Promise<Resumen>;
};
