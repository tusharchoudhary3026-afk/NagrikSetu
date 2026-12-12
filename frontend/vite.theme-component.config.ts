import { resolve } from "node:path";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import { fileURLToPath } from "node:url";

const frontendRoot = fileURLToPath(new URL(".", import.meta.url));

export default defineConfig({
  root: resolve(frontendRoot, "theme-component"),
  base: "./",
  publicDir: false,
  plugins: [react()],
  resolve: {
    alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) },
    // Streamlit's component library declares React 16 internally; use the app's
    // React 19 runtime consistently to avoid legacy-element render failures.
    dedupe: ["react", "react-dom"],
  },
  build: {
    outDir: resolve(frontendRoot, "../components/theme_toggle/frontend"),
    emptyOutDir: true,
    rollupOptions: {
      input: resolve(frontendRoot, "theme-component/index.html"),
    },
  },
});
