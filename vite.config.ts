import { cpSync, existsSync, readFileSync, statSync } from "node:fs";
import { extname, resolve } from "node:path";
import { defineConfig, type Plugin } from "vite";

// Isolamento entre origens: necessário para o motor de voz local usar várias threads (SharedArrayBuffer).
const ISOLAMENTO = {
  "Cross-Origin-Opener-Policy": "same-origin",
  "Cross-Origin-Embedder-Policy": "require-corp",
};

// Pacote phonon-tts (voz Phonon do laboratório) copiado inteiro para uma pasta do site, sem empacotar:
// o Vite 8 não grava o worker do pacote quando ele é aberto de dentro de outro worker. O nome da pasta
// leva a versão, para o navegador não usar arquivos de uma versão antiga.
const PHONON_DIR = resolve(import.meta.dirname, "node_modules/phonon-tts");
const PHONON_VERSAO = existsSync(PHONON_DIR) ? JSON.parse(readFileSync(resolve(PHONON_DIR, "package.json"), "utf8")).version : "0";
const PHONON_PASTA = `vendor/phonon-tts-${PHONON_VERSAO}`;
const TIPOS: Record<string, string> = { ".js": "text/javascript", ".wasm": "application/wasm", ".json": "application/json", ".md": "text/markdown" };
const phononEstatico = (): Plugin[] => {
  let saida = "dist";
  return [
    {
      name: "phonon-estatico-build",
      apply: "build",
      configResolved(c) {
        saida = resolve(c.root, c.build.outDir);
      },
      closeBundle() {
        cpSync(PHONON_DIR, resolve(saida, PHONON_PASTA), { recursive: true });
      },
    },
    {
      name: "phonon-estatico-dev",
      apply: "serve",
      configureServer(server) {
        server.middlewares.use(`/${PHONON_PASTA}`, (req, res, next) => {
          const arq = resolve(PHONON_DIR, `.${decodeURIComponent((req.url ?? "/").split("?")[0])}`);
          if (!arq.startsWith(PHONON_DIR) || !existsSync(arq) || !statSync(arq).isFile()) return next();
          res.setHeader("Content-Type", TIPOS[extname(arq)] ?? "application/octet-stream");
          for (const [k, v] of Object.entries(ISOLAMENTO)) res.setHeader(k, v);
          res.setHeader("Cross-Origin-Resource-Policy", "same-origin");
          res.end(readFileSync(arq));
        });
      },
    },
  ];
};

export default defineConfig({
  plugins: [phononEstatico()],
  define: { __PHONON_PACOTE__: JSON.stringify(PHONON_PASTA) },
  server: {
    port: 5173,
    headers: ISOLAMENTO,
    // Em desenvolvimento, o Vite repassa /api para o Worker rodando no wrangler dev
    proxy: { "/api": "http://127.0.0.1:8787" },
  },
  preview: { headers: ISOLAMENTO },
  build: {
    outDir: "dist",
    emptyOutDir: true,
    rollupOptions: {
      input: {
        main: resolve(import.meta.dirname, "index.html"),
        laboratorio: resolve(import.meta.dirname, "laboratorio.html"),
      },
    },
  },
  worker: { format: "es" },
  // phonon-tts abre o próprio worker e os .wasm por new URL(..., import.meta.url): fica fora do pré-empacotamento
  optimizeDeps: { exclude: ["onnxruntime-web", "phonon-tts"] },
  test: { include: ["shared/**/*.test.ts", "worker/**/*.test.ts", "src/**/*.test.ts"] },
} as any);
