import { useEffect, useMemo, useState } from "react";
import { api, type Campo, type Esquema, type Foto, type ValorEntrada } from "../api";

type Fila = Record<string, string>;
type Bloque = { campos: Fila; capturas: Fila[] };

const vacio = (): Bloque => ({ campos: {}, capturas: [{}] });

/** Transcripción de una foto, en dos papeles distintos:
 *  - referencia: lo que lee una persona. Es el patrón de medida.
 *  - lectura: lo que sacó el modelo.
 *  Nunca se pisan: compararlas es todo el propósito de la prueba. */
export function Transcripcion({ fotoInicial }: { fotoInicial: string | null }) {
  const [esquema, setEsquema] = useState<Esquema | null>(null);
  const [fotos, setFotos] = useState<Foto[]>([]);
  const [fotoId, setFotoId] = useState(fotoInicial ?? "");
  const [origen, setOrigen] = useState<"referencia" | "lectura">("referencia");
  const [version, setVersion] = useState("");
  const [marea, setMarea] = useState<Fila>({});
  const [ilegibles, setIlegibles] = useState<Record<string, boolean>>({});
  const [cuadriculas, setCuadriculas] = useState<Bloque[]>([vacio()]);
  const [lances, setLances] = useState<Bloque[]>([vacio()]);
  const [mensaje, setMensaje] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.esquema().then(setEsquema).catch((e) => setError(e.message));
    api.fotos().then((f) => { setFotos(f); if (!fotoId && f[0]) setFotoId(f[0].id); })
      .catch((e) => setError(e.message));
  }, []);

  const foto = fotos.find((f) => f.id === fotoId);
  const esBitacora = foto?.tipo_doc === "bitacora";

  const porNivel = useMemo(() => {
    const m: Record<string, Campo[]> = {};
    for (const c of esquema?.campos ?? []) {
      if (!c.leido) continue;          // los derivados y los de control no se transcriben
      (m[c.nivel] ??= []).push(c);
    }
    return m;
  }, [esquema]);

  async function cargar(id: string) {
    setFotoId(id); setMensaje(null); setError(null);
    setMarea({}); setIlegibles({}); setCuadriculas([vacio()]); setLances([vacio()]);
    try {
      const ts = await api.transcripciones(id);
      const t = ts.find((x) => x.origen === origen);
      if (!t) return;
      const nuevaMarea: Fila = {}; const nuevosIlegibles: Record<string, boolean> = {};
      const cuads: Bloque[] = []; const lncs: Bloque[] = [];
      for (const v of t.valores) {
        const ruta = v.ruta ?? "marea";
        const m = ruta.match(/^(cuadricula|lance)\[(\d+)\](?:\.captura\[(\d+)\])?$/);
        if (!m) { nuevaMarea[v.campo] = v.valor ?? ""; if (v.ilegible) nuevosIlegibles[v.campo] = true; continue; }
        const destino = m[1] === "cuadricula" ? cuads : lncs;
        const i = Number(m[2]);
        destino[i] ??= vacio();
        if (m[3] === undefined) destino[i].campos[v.campo] = v.valor ?? "";
        else {
          const j = Number(m[3]);
          destino[i].capturas[j] ??= {};
          destino[i].capturas[j][v.campo] = v.valor ?? "";
        }
      }
      setMarea(nuevaMarea); setIlegibles(nuevosIlegibles);
      if (cuads.length) setCuadriculas(cuads.map((c) => c ?? vacio()));
      if (lncs.length) setLances(lncs.map((l) => l ?? vacio()));
      setVersion(t.version_lectura ?? "");
    } catch (e) { setError((e as Error).message); }
  }

  useEffect(() => { if (fotoId) cargar(fotoId); }, [origen]);

  function aplanar(): ValorEntrada[] {
    const salida: ValorEntrada[] = [];
    const nivelDe = (campo: string) =>
      esquema?.campos.find((c) => c.nombre === campo)?.nivel ?? "marea";

    const añadir = (campo: string, valor: string, ruta: string) => {
      const limpio = valor?.trim() ?? "";
      const marcadoIlegible = ruta === "marea" && !!ilegibles[campo];
      // Un campo vacío y sin marcar no se guarda: no transcribirlo y
      // transcribirlo como vacío no son lo mismo.
      if (!limpio && !marcadoIlegible) return;
      salida.push({
        nivel: nivelDe(campo), campo, ruta,
        valor: limpio || null,
        confianza: origen === "lectura" ? "alta" : "alta",
        ilegible: marcadoIlegible,
      });
    };

    for (const [campo, valor] of Object.entries(marea)) añadir(campo, valor, "marea");
    const bloques = esBitacora
      ? ([["lance", lances]] as const)
      : ([["cuadricula", cuadriculas]] as const);
    for (const [nombre, lista] of bloques) {
      lista.forEach((b, i) => {
        for (const [campo, valor] of Object.entries(b.campos))
          añadir(campo, valor, `${nombre}[${i}]`);
        b.capturas.forEach((cap, j) => {
          for (const [campo, valor] of Object.entries(cap))
            añadir(campo, valor, `${nombre}[${i}].captura[${j}]`);
        });
      });
    }
    return salida;
  }

  async function guardar(ev: React.FormEvent) {
    ev.preventDefault();
    setError(null); setMensaje(null);
    try {
      const valores = aplanar();
      await api.guardarTranscripcion(fotoId, origen, version, valores);
      setMensaje(`Guardados ${valores.length} campos como ${origen}.`);
    } catch (e) { setError((e as Error).message); }
  }

  if (!esquema) return <div className="panel">Cargando el esquema…</div>;

  const bloques = esBitacora ? lances : cuadriculas;
  const fijarBloques = esBitacora ? setLances : setCuadriculas;
  const nombreBloque = esBitacora ? "Lance" : "Cuadrícula";
  const camposBloque = porNivel[esBitacora ? "lance" : "cuadricula"] ?? [];

  return (
    <form onSubmit={guardar}>
      <section className="panel">
        <h2>Transcribir una foto</h2>
        <p className="nota">
          Se transcribe <strong>literalmente</strong> lo que hay en el papel. Nada de
          convertir unidades ni de completar lo que falta: un campo que no está es un
          campo vacío, y eso es información.
        </p>
        <div className="fila">
          <div style={{ minWidth: 180 }}>
            <label htmlFor="foto">Foto</label>
            <select id="foto" value={fotoId} onChange={(e) => cargar(e.target.value)}>
              {fotos.map((f) => (
                <option key={f.id} value={f.id}>{f.id} · {f.tipo_doc}</option>
              ))}
            </select>
          </div>
          <div style={{ minWidth: 200 }}>
            <label htmlFor="origen">Qué se está cargando</label>
            <select id="origen" value={origen}
                    onChange={(e) => setOrigen(e.target.value as "referencia" | "lectura")}>
              <option value="referencia">Referencia: la transcribe una persona</option>
              <option value="lectura">Lectura: la sacó el modelo</option>
            </select>
          </div>
          {origen === "lectura" && (
            <div style={{ minWidth: 220 }}>
              <label htmlFor="version">Versión de lectura</label>
              <input id="version" value={version} placeholder="modelo / prompt-v1"
                     onChange={(e) => setVersion(e.target.value)} />
            </div>
          )}
        </div>
        {error && <div className="error-caja" style={{ marginTop: 14 }}>{error}</div>}
        {mensaje && <div className="aviso" style={{ marginTop: 14 }}>{mensaje}</div>}
      </section>

      <section className="panel">
        <h2>Marea</h2>
        <div className="rejilla">
          {(porNivel["marea"] ?? []).map((c) => (
            <CampoTexto key={c.nombre} campo={c} valor={marea[c.nombre] ?? ""}
              alCambiar={(v) => setMarea({ ...marea, [c.nombre]: v })}
              ilegible={!!ilegibles[c.nombre]}
              alMarcarIlegible={origen === "referencia"
                ? (v) => setIlegibles({ ...ilegibles, [c.nombre]: v })
                : undefined} />
          ))}
        </div>
      </section>

      {bloques.map((bloque, i) => (
        <section className="panel" key={i}>
          <h2>{nombreBloque} {i + 1}</h2>
          <div className="rejilla">
            {camposBloque.map((c) => (
              <CampoTexto key={c.nombre} campo={c} valor={bloque.campos[c.nombre] ?? ""}
                alCambiar={(v) => {
                  const copia = [...bloques];
                  copia[i] = { ...bloque, campos: { ...bloque.campos, [c.nombre]: v } };
                  fijarBloques(copia);
                }} />
            ))}
          </div>

          <h3 style={{ fontSize: 13, marginTop: 18, marginBottom: 8 }}>
            Capturas (un renglón por especie)
          </h3>
          {bloque.capturas.map((cap, j) => (
            <div className="rejilla" key={j} style={{ marginBottom: 10 }}>
              {(porNivel["captura"] ?? []).map((c) => (
                <CampoTexto key={c.nombre} campo={c} valor={cap[c.nombre] ?? ""}
                  alCambiar={(v) => {
                    const copia = [...bloques];
                    const capturas = [...bloque.capturas];
                    capturas[j] = { ...cap, [c.nombre]: v };
                    copia[i] = { ...bloque, capturas };
                    fijarBloques(copia);
                  }} />
              ))}
            </div>
          ))}
          <button type="button" className="menor" onClick={() => {
            const copia = [...bloques];
            copia[i] = { ...bloque, capturas: [...bloque.capturas, {}] };
            fijarBloques(copia);
          }}>+ Especie</button>
        </section>
      ))}

      <div className="fila" style={{ marginBottom: 24 }}>
        <button type="button" className="menor"
                onClick={() => fijarBloques([...bloques, vacio()])}>
          + {nombreBloque}
        </button>
        <button className="accion" type="submit" disabled={!fotoId}>
          Guardar transcripción
        </button>
      </div>
    </form>
  );
}

function CampoTexto({ campo, valor, alCambiar, ilegible, alMarcarIlegible }: {
  campo: Campo; valor: string; alCambiar: (v: string) => void;
  ilegible?: boolean; alMarcarIlegible?: (v: boolean) => void;
}) {
  return (
    <div>
      <label htmlFor={campo.nombre} className={campo.obligatorio ? "obligatorio" : ""}>
        {campo.nombre}
        {campo.literal && " (literal)"}
        {campo.supuesto && <span className="supuesto"> · supuesto</span>}
      </label>
      <input id={campo.nombre} value={valor} disabled={ilegible}
             placeholder={campo.tipo === "fecha" ? "AAAA-MM-DD"
                        : campo.tipo === "hora" ? "HH:MM" : ""}
             onChange={(e) => alCambiar(e.target.value)} />
      {alMarcarIlegible && (
        <label style={{ marginTop: 4, display: "flex", gap: 6, alignItems: "center" }}>
          <input type="checkbox" checked={!!ilegible} style={{ width: "auto" }}
                 onChange={(e) => alMarcarIlegible(e.target.checked)} />
          No se puede leer en la foto
        </label>
      )}
    </div>
  );
}
