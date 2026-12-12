import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const frontendRoot = fileURLToPath(new URL(".", import.meta.url));

export default defineConfig({
  root: resolve(frontendRoot, "login-component"),
  base: "./",
  publicDir: false,
  plugins: [react()],
  resolve: {
    alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) },
    dedupe: ["react", "react-dom"],
  },
  build: {
    outDir: resolve(frontendRoot, "../components/login_welcome/frontend"),
    emptyOutDir: true,
    rollupOptions: { input: resolve(frontendRoot, "login-component/index.html") },
  },
});
