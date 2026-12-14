// Gravação A/B no laboratório: cada frase com a Santa (predefinição "Referência aprovada") e com
// vozes do Phonon (mesma predefinição, só a voz trocada). Arquivos do Phonon escolhidos de PASTA.
// Uso: PASTA=/tmp/phonon-arq SAIDA=/home/claude/ab FRASES=frases.txt VOZES=phonon-davi,phonon-otavio node lab-ab.cjs
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");
const LAB = "/tmp/tts-lab/node_modules";
const PASTA = process.env.PASTA, SAIDA = process.env.SAIDA;
const FRASES = fs.readFileSync(process.env.FRASES, "utf8").split("\n").map((s) => s.trim()).filter(Boolean);
const VOZES = (process.env.VOZES || "phonon-davi").split(",");
const SANTA = process.env.SANTA !== "0";
const AJUSTES_B = JSON.parse(process.env.AJUSTES_B || "{}");
fs.mkdirSync(SAIDA, { recursive: true });
(async () => {
  const b = await chromium.launch();
  const p = await (await b.newContext({ viewport: { width: 1360, height: 1000 } })).newPage();
  const erros = [];
  p.on("pageerror", (e) => erros.push(e.message));
  await p.route(/cdn\.jsdelivr\.net|huggingface\.co|fonts\./, (route) => {
    const u = route.request().url(); let arq = null, m;
    if ((m = u.match(/kokoro-q8\.part(\d)\.bin$/))) arq = `${LAB}/kokoro-q8-shards/kokoro-q8.part${m[1]}.bin`;
    else if ((m = u.match(/voices\/(\w+)\.bin$/))) arq = `${LAB}/kokoro-js/voices/${m[1]}.bin`;
    if (!arq) return route.fulfill({ status: 404, body: "", headers: { "Access-Control-Allow-Origin": "*" } });
    const body = fs.readFileSync(arq);
    return route.fulfill({ status: 200, body, headers: { "Access-Control-Allow-Origin": "*", "Content-Length": String(body.length) } });
  });
  await p.goto("http://localhost:8787/laboratorio");
  await p.evaluate(async () => { localStorage.clear(); await caches.delete("phonon-tts-v1"); });
  await p.reload();
  await p.waitForFunction(() => document.getElementById("estado").dataset.ok === "1");
  // arquivos do Phonon
  if (VOZES.some((v) => v.startsWith("phonon"))) await p.selectOption("#tomada-b select.voz", VOZES[0]);
  if (VOZES.some((v) => v.startsWith("phonon"))) await p.setInputFiles("#phonon-escolher", fs.readdirSync(PASTA).map((f) => path.join(PASTA, f)));
  if (VOZES.some((v) => v.startsWith("phonon"))) await p.waitForFunction(() => /Pronto|Falta/.test(document.getElementById("phonon-situacao").textContent));
  const ajustar = async (lado, voz, extra = {}) => {
    await p.selectOption(`#tomada-${lado} select.predef`, "referencia");
    await p.selectOption(`#tomada-${lado} select.voz`, voz);
    for (const [campo, v] of Object.entries(extra)) {
      await p.evaluate(([l, c, val]) => { const i = document.getElementById(`${l}-${c}`); i.value = String(val); i.dispatchEvent(new Event("input")); }, [lado, campo, v]);
    }
  };
  const gerar = async (lado, arquivo) => {
    await p.click(`#tomada-${lado} .gerar`);
    await p.waitForFunction((l) => document.querySelector(`#tomada-${l} .gerar`).textContent === `Gerar ${l.toUpperCase()}`, lado, { timeout: 600000 });
    const etapa = await p.textContent(`#tomada-${lado} .etapa`);
    if (!/^Pronto/.test(etapa)) throw new Error(`${arquivo}: ${etapa}`);
    const bytes = await p.evaluate(async (l) => [...new Uint8Array(await (await fetch(document.getElementById(`player-${l}`).src)).arrayBuffer())], lado);
    fs.writeFileSync(path.join(SAIDA, arquivo), Buffer.from(bytes));
    return etapa;
  };
  const log = [];
  for (const [i, f] of FRASES.entries()) {
    await p.fill("#texto", f);
    await p.dispatchEvent("#texto", "input");
    if (SANTA) {
      await ajustar("a", "kokoro-santa");
      log.push(`f${i + 1}-santa: ${await gerar("a", `f${i + 1}-santa.wav`)}`);
    }
    for (const v of VOZES) {
      await ajustar("b", v, AJUSTES_B);
      log.push(`f${i + 1}-${v}: ${await gerar("b", `f${i + 1}-${v.replace("phonon-", "")}.wav`)}`);
    }
  }
  fs.writeFileSync(path.join(SAIDA, "frases.txt"), FRASES.join("\n") + "\n");
  console.log(JSON.stringify({ log, erros }, null, 1));
  await b.close();
})();
