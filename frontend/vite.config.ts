import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // El backend vive aparte; en desarrollo se habla con el por proxy para
    // no tener que configurar CORS en cada maquina.
    proxy: { "/api": { target: "http://localhost:8000", changeOrigin: true } },
  },
});
