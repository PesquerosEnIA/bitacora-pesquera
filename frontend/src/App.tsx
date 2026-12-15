import { useEffect, useState } from "react";
import { Comparacion } from "./paginas/Comparacion";
import { Fotos } from "./paginas/Fotos";
import { Transcripcion } from "./paginas/Transcripcion";
import { Veredicto } from "./paginas/Veredicto";

type Pagina = "fotos" | "transcripcion" | "comparacion" | "veredicto";

const PAGINAS: [Pagina, string][] = [
  ["fotos", "Fotos"],
  ["transcripcion", "Transcribir"],
  ["comparacion", "Comparación"],
  ["veredicto", "Veredicto"],
];

export function App() {
  const [pagina, setPagina] = useState<Pagina>(
    () => (location.hash.slice(1) as Pagina) || "fotos");
  const [fotoElegida, setFotoElegida] = useState<string | null>(null);

  useEffect(() => { location.hash = pagina; }, [pagina]);

  return (
    <>
      <header className="cabecera">
        <div>
          <h1>Bitácora pesquera</h1>
          <div className="sub">
            Prueba de lectura · 2 semanas · jurisdicción Chubut
          </div>
        </div>
        <nav>
          {PAGINAS.map(([id, texto]) => (
            <button key={id} onClick={() => setPagina(id)}
                    aria-current={pagina === id ? "page" : undefined}>
              {texto}
            </button>
          ))}
        </nav>
      </header>
      <main>
        {pagina === "fotos" && (
          <Fotos alElegir={(id) => { setFotoElegida(id); setPagina("transcripcion"); }} />
        )}
        {pagina === "transcripcion" && <Transcripcion fotoInicial={fotoElegida} />}
        {pagina === "comparacion" && <Comparacion />}
        {pagina === "veredicto" && <Veredicto />}
      </main>
    </>
  );
}
