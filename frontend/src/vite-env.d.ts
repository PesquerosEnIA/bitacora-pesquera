/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** "1" en la compilación de demostración para GitHub Pages. */
  readonly VITE_DEMO?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
