const { chromium } = require("playwright");
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext(); const p = await ctx.newPage();
  const falhas = []; p.on("response", (r) => { if (r.status() >= 400) falhas.push(`${r.status()} ${r.url()}`); });
  const erros = []; p.on("console", (m) => { if (m.type() === "error") erros.push(m.text()); });
  await p.route("**/api/engines", (r) => r.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify({ openai: false, elevenlabs: false, gemini: false, analise: null, accessCodeRequired: false, models: { openai: "", elevenlabs: "", gemini: "" } }) }));
  const res = {};
  for (const url of ["/", "/laboratorio"]) {
    await p.goto("http://localhost:8787" + url); await p.waitForTimeout(1200);
    const links = await p.evaluate(() => [...document.querySelectorAll('link[rel~="icon"], link[rel="apple-touch-icon"]')].map((l) => [l.rel, l.getAttribute("href")]));
    res[url] = [];
    for (const [rel, href] of links) {
      const r = await p.request.get("http://localhost:8787" + href);
      res[url].push(`${rel} ${href} → ${r.status()} ${r.headers()["content-type"]} ${(await r.body()).length}B`);
    }
  }
  console.log(JSON.stringify({ res, falhas, erros }, null, 1));
  await b.close();
})();
