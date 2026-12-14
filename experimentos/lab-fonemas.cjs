// Gera no laboratório (mesmo motor do app) e devolve os fonemas que cada trecho mandou para a voz.
const { chromium } = require("playwright");
const fs = require("fs");
const LAB = "/tmp/tts-lab/node_modules";
const TEXTO = fs.readFileSync(process.env.TEXTO, "utf8");
const AJUSTES = JSON.parse(process.argv[2] || "{}");
(async () => {
  const b = await chromium.launch();
  const p = await (await b.newContext({ viewport: { width: 1360, height: 1000 } })).newPage();
  const erros = []; p.on("pageerror", (e) => erros.push(e.message));
  await p.route(/cdn\.jsdelivr\.net|huggingface\.co|fonts\./, (route) => {
    const u = route.request().url(); let arq = null, m;
    if ((m = u.match(/kokoro-q8\.part(\d)\.bin$/))) arq = `${LAB}/kokoro-q8-shards/kokoro-q8.part${m[1]}.bin`;
    else if ((m = u.match(/voices\/(\w+)\.bin$/))) arq = `${LAB}/kokoro-js/voices/${m[1]}.bin`;
    if (!arq) return route.fulfill({ status: 404, body: "", headers: { "Access-Control-Allow-Origin": "*" } });
    const body = fs.readFileSync(arq);
    return route.fulfill({ status: 200, body, headers: { "Access-Control-Allow-Origin": "*", "Content-Length": String(body.length) } });
  });
  await p.goto("http://localhost:8787/laboratorio");
  await p.evaluate(() => localStorage.clear()); await p.reload();
  await p.waitForFunction(() => document.getElementById("estado").dataset.ok === "1");
  await p.fill("#texto", TEXTO);
  await p.selectOption("#tomada-a select.predef", process.env.PREDEF || "referencia");
  for (const [campo, v] of Object.entries(AJUSTES)) {
    await p.evaluate(([c, val]) => { const i = document.getElementById(`a-${c}`) || document.querySelector(`#tomada-a select.${c}`); i.value = String(val); i.dispatchEvent(new Event("input")); i.dispatchEvent(new Event("change")); }, [campo, v]);
  }
  const voz = await p.evaluate(() => { const s = document.querySelector("#tomada-a select.voz") || document.getElementById("a-voz"); return s ? s.value : "?"; });
  await p.click("#tomada-a .gerar");
  await p.waitForFunction(() => document.querySelector("#tomada-a .gerar").textContent === "Gerar A" && !document.querySelector("#tomada-a .resultado").hidden, null, { timeout: 600000 });
  const trechos = await p.evaluate(() => [...document.querySelectorAll("#trechos-a li")].map((li) => ({ fon: li.querySelector(".t-fon")?.textContent ?? "", meta: li.querySelector(".t-meta")?.textContent ?? "" })));
  console.log(JSON.stringify({ voz, trechos, erros }));
  await b.close();
})();
