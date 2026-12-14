// "Baixar do Hugging Face" do laboratório contra um Hub simulado: API com a lista de arquivos,
// arquivos fechados que exigem o token e redirecionam (302) para o servidor de arquivos, vozes
// públicas. Confere CORS (pré-verificação), que o token vai só ao huggingface.co, e os erros.
const { chromium } = require("playwright");
const fs = require("fs");
const TOKEN = "hf_simulado0123456789abcdef";
const SHA = "abc123def456";
const ARQ = {
  "config.json": fs.readFileSync("/tmp/xn/repo/ptts/tests/fixtures/config.json"),
  "tokenizer.json": Buffer.from("{}"),
  "model.q8.gguf": Buffer.alloc(3_000_000, 7),
  "default-voice.safetensors": Buffer.alloc(256_000, 1),
};
const http = require("http");
const CDN = "http://localhost:8788";
const cdnLog = [];
const cdn = http.createServer((req, res) => {
  const nome = decodeURIComponent(new URL(req.url, CDN).pathname.split("/").pop());
  cdnLog.push(`${req.method} CDN ${nome} auth=${req.headers.authorization ? "SIM" : "não"}`);
  const h = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization", "Cross-Origin-Resource-Policy": "cross-origin" };
  if (req.method === "OPTIONS") { res.writeHead(204, h); return res.end(); }
  if (req.headers.authorization) { res.writeHead(400, h); return res.end("Only one auth mechanism allowed"); } // como um endereço assinado
  res.writeHead(200, { ...h, "Content-Length": String(ARQ[nome].length) });
  res.end(ARQ[nome]);
}).listen(8788);
(async () => {
  const b = await chromium.launch();
  const p = await (await b.newContext({ viewport: { width: 1360, height: 1100 } })).newPage();
  const log = [];
  const cons = [];
  p.on("console", (m) => cons.push(m.text()));
  p.on("requestfailed", (q) => cons.push(`FALHOU ${q.url()} ${q.failure()?.errorText}`));
  let modo = "ok"; // ok | 401 | 403
  const cors = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization", "Access-Control-Allow-Methods": "GET", "Access-Control-Expose-Headers": "content-length" };
  await p.route(/fonts\.|cdn\.jsdelivr/, (r) => r.fulfill({ status: 404, body: "" }));
  await p.route(/cas-bridge\.xethub\.hf\.co/, (r) => {
    const req = r.request();
    log.push(`${req.method()} CDN ${new URL(req.url()).pathname} auth=${req.headers().authorization ? "SIM" : "não"}`);
    if (req.method() === "OPTIONS") return r.fulfill({ status: 204, headers: cors });
    const nome = new URL(req.url()).pathname.split("/").pop();
    return r.fulfill({ status: 200, headers: { ...cors, "Content-Length": String(ARQ[nome].length) }, body: ARQ[nome] });
  });
  await p.route(/huggingface\.co/, (r) => {
    const req = r.request();
    const u = new URL(req.url());
    const auth = req.headers().authorization;
    log.push(`${req.method()} HF ${u.pathname}${u.search} auth=${auth ? "SIM" : "não"}`);
    if (req.method() === "OPTIONS") return r.fulfill({ status: 204, headers: cors });
    if (u.pathname.startsWith("/api/models/gradium/phonon-40m-pt/revision/main")) {
      if (auth !== `Bearer ${TOKEN}` || modo === "401") return r.fulfill({ status: 401, headers: cors, body: "{}" });
      return r.fulfill({ status: 200, headers: { ...cors, "Content-Type": "application/json" }, body: JSON.stringify({ sha: SHA, gated: "auto", siblings: [".gitattributes", "README.md", ...Object.keys(ARQ)].map((f) => ({ rfilename: f, size: ARQ[f]?.length })) }) });
    }
    let m = u.pathname.match(/^\/gradium\/phonon-40m-pt\/resolve\/([^/]+)\/(.+)$/);
    if (m) {
      if (auth !== `Bearer ${TOKEN}`) return r.fulfill({ status: 401, headers: cors, body: "" });
      if (modo === "403") return r.fulfill({ status: 403, headers: cors, body: "" });
      return r.fulfill({ status: 302, headers: { ...cors, Location: `${CDN}/xet/${m[2]}?X-Amz-Signature=s` }, body: "" });
    }
    m = u.pathname.match(/^\/gradium\/phonon-voices\/resolve\/main\/voices\/(.+)$/);
    if (m) return r.fulfill({ status: 200, headers: { ...cors, "Content-Length": "256000" }, body: Buffer.alloc(256_000, 2) });
    return r.fulfill({ status: 404, headers: cors, body: "" });
  });
  await p.goto("http://localhost:8787/laboratorio");
  await p.evaluate(async () => { localStorage.clear(); await caches.delete("phonon-tts-v1"); });
  await p.reload();
  await p.waitForFunction(() => document.getElementById("estado").dataset.ok === "1");
  await p.selectOption("#tomada-b select.voz", "phonon-marcelo");
  const baixar = async (token) => {
    await p.fill("#phonon-token", token);
    await p.click("#phonon-baixar");
    await p.waitForFunction(() => document.getElementById("phonon-baixar").textContent === "Baixar do Hugging Face", null, { timeout: 60000 });
    return p.textContent("#phonon-situacao");
  };
  const r = {};
  r.tokenMalformado = await baixar("abc");
  r.tokenErrado = await baixar("hf_outroTokenQualquer123");
  modo = "403";
  r.semTermos = await baixar(TOKEN);
  modo = "ok";
  log.length = 0;
  r.ok = await baixar(TOKEN);
  r.pedidos = [...log, ...cdnLog];
  r.campoLimpo = (await p.inputValue("#phonon-token")) === "";
  r.lista = await p.evaluate(() => [...document.querySelectorAll("#phonon-lista li")].map((li) => li.textContent.trim()));
  r.guardados = await p.evaluate(async () => (await (await caches.open("phonon-tts-v1")).keys()).map((k) => new URL(k.url).pathname));
  r.tokenGuardado = await p.evaluate(() => JSON.stringify({ ...localStorage }).includes("hf_") || JSON.stringify({ ...sessionStorage }).includes("hf_"));
  await p.locator("#phonon-arquivos").screenshot({ path: "/tmp/lab-phonon-hub.png" });
  r.console = cons.filter((c) => !/fonts|jsdelivr/.test(c)).slice(-8);
  console.log(JSON.stringify(r, null, 1));
  await b.close();
  cdn.close();
})();
