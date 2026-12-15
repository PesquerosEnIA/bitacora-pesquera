import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");
  const esDemo = env.VITE_DEMO === "1";

  return {
    plugins: [react()],
    // En GitHub Pages la aplicación cuelga de /<repositorio>/, no de la raíz.
    base: esDemo ? "/bitacora-pesquera/" : "/",
    server: {
      port: 5173,
      // El backend vive aparte; en desarrollo se habla con él por proxy para
      // no tener que configurar CORS en cada máquina.
      proxy: { "/api": { target: "http://localhost:8000", changeOrigin: true } },
    },
  };
});
