// Laboratório com a voz Phonon: tela, arquivos escolhidos e carregamento do pacote (worker + wasm).
// Uso: node lab-phonon.cjs [pasta com config.json, tokenizer.json, model.q8.gguf e vozes]
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");
const PASTA = process.argv[2];
(async () => {
  const b = await chromium.launch();
  const p = await (await b.newContext({ viewport: { width: 1360, height: 1000 } })).newPage();
  const erros = [], console_ = [], pedidos404 = [];
  p.on("pageerror", (e) => erros.push(e.message));
  p.on("console", (m) => console_.push(`${m.type()}: ${m.text()}`));
  p.on("response", (r) => { if (r.status() >= 400) pedidos404.push(`${r.status()} ${r.url()}`); });
  await p.route(/cdn\.jsdelivr\.net|huggingface\.co|fonts\./, (route) => route.fulfill({ status: 404, body: "", headers: { "Access-Control-Allow-Origin": "*" } }));
  await p.goto("http://localhost:8787/laboratorio");
  await p.evaluate(async () => { localStorage.clear(); await caches.delete("phonon-tts-v1"); });
  await p.reload();
  await p.waitForFunction(() => document.getElementById("estado").dataset.ok === "1");
  const r = {};
  r.vozes = await p.evaluate(() => [...document.querySelectorAll('#tomada-a select.voz optgroup')].map((g) => `${g.label}: ${[...g.children].map((o) => o.textContent).join(", ")}`));
  r.painelAntes = await p.evaluate(() => document.getElementById("phonon-arquivos").hidden);
  await p.selectOption("#tomada-a select.voz", "phonon-davi");
  r.painelDepois = await p.evaluate(() => document.getElementById("phonon-arquivos").hidden);
  r.visiveis = await p.evaluate(() => [...document.querySelectorAll("#tomada-a .controle, #tomada-a .campo")].filter((e) => e.offsetParent !== null).map((e) => (e.querySelector("label, span")?.textContent ?? "").trim()));
  r.situacao0 = await p.textContent("#phonon-situacao");
  await p.fill("#texto", "É preciso fixar o olhar. Você está sozinho?");
  await p.click("#tomada-a .gerar");
  await p.waitForFunction(() => document.querySelector("#tomada-a .gerar").textContent === "Gerar A", null, { timeout: 120000 });
  r.semArquivos = await p.textContent("#tomada-a .etapa");
  const arquivos = PASTA
    ? fs.readdirSync(PASTA).map((f) => path.join(PASTA, f))
    : (() => {
        const d = fs.mkdtempSync("/tmp/phonon-falso-");
        fs.copyFileSync("/tmp/xn/repo/ptts/tests/fixtures/config.json", path.join(d, "config.json"));
        fs.writeFileSync(path.join(d, "tokenizer.json"), "{}");
        fs.writeFileSync(path.join(d, "model.q8 (1).gguf"), Buffer.alloc(4096, 7));
        fs.writeFileSync(path.join(d, "leia-me.txt"), "x");
        return fs.readdirSync(d).map((f) => path.join(d, f));
      })();
  await p.setInputFiles("#phonon-escolher", arquivos);
  await p.waitForFunction(() => !/Guardando/.test(document.getElementById("phonon-situacao").textContent));
  r.situacao1 = await p.textContent("#phonon-situacao");
  r.lista = await p.evaluate(() => [...document.querySelectorAll("#phonon-lista li")].map((li) => li.textContent.trim()));
  const t0 = Date.now();
  await p.click("#tomada-a .gerar");
  await p.waitForFunction(() => document.querySelector("#tomada-a .gerar").textContent === "Gerar A", null, { timeout: 900000 });
  r.segundos = (Date.now() - t0) / 1000;
  r.comArquivos = await p.textContent("#tomada-a .etapa");
  r.trechos = await p.evaluate(() => [...document.querySelectorAll("#trechos-a li")].map((li) => li.textContent));
  if (process.env.SAIDA && !(await p.evaluate(() => document.querySelector("#tomada-a .resultado").hidden))) {
    const bytes = await p.evaluate(async () => [...new Uint8Array(await (await fetch(document.getElementById("player-a").src)).arrayBuffer())]);
    fs.writeFileSync(process.env.SAIDA, Buffer.from(bytes));
  }
  await p.click("#phonon-apagar");
  await p.waitForFunction(() => /apagados/.test(document.getElementById("phonon-situacao").textContent));
  r.depoisDeApagar = await p.evaluate(() => [...document.querySelectorAll("#phonon-lista li")].map((li) => li.textContent.trim()).slice(0, 3));
  await p.screenshot({ path: "/tmp/lab-phonon.png", fullPage: false });
  r.erros = erros; r.http = pedidos404.filter((u) => !/huggingface|jsdelivr|fonts/.test(u)); r.console = console_.filter((c) => /error|warn/i.test(c)).slice(0, 12);
  console.log(JSON.stringify(r, null, 1));
  await b.close();
})();
