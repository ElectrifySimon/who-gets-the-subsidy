import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwind from "@tailwindcss/vite";
import { resolve } from "node:path";

// Two entries: story islands mounted into the Python-built pages, and the
// dashboard app. Fixed file names so build.py can reference them directly.
export default defineConfig({
  plugins: [react(), tailwind()],
  build: {
    outDir: "../assets/app",
    emptyOutDir: true,
    cssCodeSplit: true,
    rollupOptions: {
      input: {
        story: resolve(__dirname, "src/story/main.tsx"),
        dashboard: resolve(__dirname, "src/dashboard/main.tsx"),
      },
      output: {
        entryFileNames: "[name].js",
        chunkFileNames: "chunks/[name]-[hash].js",
        assetFileNames: (info) => {
          const n = info.names?.[0] ?? info.name ?? "asset";
          return n.endsWith(".css") ? "[name][extname]" : "assets/[name]-[hash][extname]";
        },
      },
    },
  },
});
