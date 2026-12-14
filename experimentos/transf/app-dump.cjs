const { chromium } = require("playwright");
const fs = require("fs");
const LAB = "/tmp/tts-lab/node_modules";
(async () => {
  const b = await chromium.launch({ args: ["--autoplay-policy=no-user-gesture-required"] });
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 } });
  await ctx.addInitScript(() => {
    window.__partes = [];
    const orig = AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start = function (t, ...r) {
      window.__partes.push({ quando: performance.now(), dur: this.buffer ? this.buffer.duration : 0 });
      return orig.call(this, t, ...r);
    };
  });
  const p = await ctx.newPage();
  const erros = [];
  p.on("pageerror", (e) => erros.push(e.message));
  p.on("console", (m) => { const t = m.text(); if (t.startsWith("DUMPTRANSF")) { fs.appendFileSync("/home/claude/transf/app/dump.jsonl", t.slice(10) + "\n"); return; } if (m.type() === "error") erros.push(t); });
  await p.route(/cdn\.jsdelivr\.net|huggingface\.co|fonts\./, (route) => {
    const u = route.request().url(); let arq = null, m;
    if ((m = u.match(/kokoro-q8\.part(\d)\.bin$/))) arq = `${LAB}/kokoro-q8-shards/kokoro-q8.part${m[1]}.bin`;
    else if ((m = u.match(/voices\/(\w+)\.bin$/))) arq = `${LAB}/kokoro-js/voices/${m[1]}.bin`;
    if (!arq) return route.fulfill({ status: 404, body: "", headers: { "Access-Control-Allow-Origin": "*" } });
    const body = fs.readFileSync(arq);
    return route.fulfill({ status: 200, body, headers: { "Access-Control-Allow-Origin": "*", "Content-Length": String(body.length) } });
  });
  // servidor publicado sem nenhuma chave de serviço externo
  await p.route("**/api/engines", (r) => r.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify({ openai: false, elevenlabs: false, gemini: false, analise: null, accessCodeRequired: false, models: { openai: "", elevenlabs: "", gemini: "" } }) }));
  await p.goto("http://localhost:8787/");
  await p.evaluate(() => localStorage.clear());
  await p.reload();
  await p.waitForTimeout(1500);
  const info = await p.evaluate(() => ({
    motor: document.getElementById("motor").value,
    opcoes: [...document.getElementById("motor").options].map((o) => o.textContent),
    voz: document.getElementById("voz").value,
    previa: document.getElementById("previa").textContent,
    isolado: crossOriginIsolated,
  }));
  console.log(JSON.stringify(info, null, 1));
  if (process.env.PERSONA) await p.selectOption("#lista-personas", process.env.PERSONA);
  await p.fill("#texto", process.env.TEXTO || "[calmo] Boa noite. Hoje vamos falar sobre o tempo. Ele passa, em silêncio, enquanto adiamos aquilo que importa. [animado] E é justamente aí que mora o perigo!");
  const t0 = Date.now();
  await p.click("#gerar");
  await p.waitForFunction(() => { const s = document.getElementById("status"); return s.dataset.tipo === "erro" || s.dataset.tipo === "ok"; }, null, { timeout: 600000 });
  const tPronto = (Date.now() - t0) / 1000;
  const r = await p.evaluate(async () => {
    const pl = document.getElementById("player");
    const buf = pl.src ? await (await fetch(pl.src)).arrayBuffer() : new ArrayBuffer(0);
    return { status: document.getElementById("status").textContent, botao: document.getElementById("gerar").textContent, partes: window.__partes, bytes: [...new Uint8Array(buf)], historico: document.querySelectorAll("#historico li").length };
  });
  fs.writeFileSync(process.env.SAIDA || "/tmp/app-local.wav", Buffer.from(r.bytes));
  const p0 = r.partes.length ? r.partes[0].quando : 0;
  const tClique = await p.evaluate(() => window.__t0 || 0);
  console.log(JSON.stringify({ tPronto, status: r.status, botao: r.botao, historico: r.historico, wavBytes: r.bytes.length, partes: r.partes.map((x) => `${((x.quando - p0) / 1000).toFixed(1)}s (+${x.dur.toFixed(2)}s)`), erros }, null, 1));
  // parar no meio de uma segunda leitura
  if (process.env.TESTAR_PARADA) {
    await p.waitForFunction(() => document.getElementById("gerar").textContent === "Gerar voz", null, { timeout: 120000 });
    await p.click("#gerar");
    await p.waitForFunction(() => /frase 2/.test(document.getElementById("status").textContent), null, { timeout: 120000 });
    await p.click("#gerar");
    await p.waitForTimeout(2500);
    console.log("depois de parar:", await p.evaluate(() => ({ status: document.getElementById("status").textContent, botao: document.getElementById("gerar").textContent })));
  }
  await b.close();
})();
