// Capturas do app e do laboratório nos temas claro e noturno (desktop e celular) + checagem básica.
const { chromium } = require("playwright");
(async () => {
  const b = await chromium.launch();
  const out = {};
  for (const [nome, vp] of [["desktop", { width: 1366, height: 900 }], ["celular", { width: 390, height: 844 }]]) {
    for (const tema of ["claro", "noturno"]) {
      const ctx = await b.newContext({ viewport: vp, deviceScaleFactor: 1, colorScheme: "light" });
      const p = await ctx.newPage(); const erros = [];
      p.on("pageerror", (e) => erros.push(String(e)));
      await p.goto("http://localhost:8787/"); await p.evaluate((t) => localStorage.setItem("leitor-voz:tema", t), tema); await p.reload(); await p.waitForTimeout(1500);
      await p.screenshot({ path: `/tmp/tema-app-${nome}-${tema}.png`, fullPage: nome === "desktop" ? false : false });
      if (nome === "celular") { await p.click('button.aba[data-aba="voz"]'); await p.waitForTimeout(300); await p.screenshot({ path: `/tmp/tema-app-celular-voz-${tema}.png` }); }
      const info = await p.evaluate(() => ({ tema: document.documentElement.dataset.tema, fundo: getComputedStyle(document.body).backgroundColor, botao: document.getElementById("tema")?.textContent.trim(), meta: document.querySelector('meta[name="theme-color"]').content, transbordo: document.documentElement.scrollWidth - document.documentElement.clientWidth }));
      await p.goto("http://localhost:8787/laboratorio"); await p.waitForTimeout(1500);
      await p.screenshot({ path: `/tmp/tema-lab-${nome}-${tema}.png` });
      info.lab = await p.evaluate(() => ({ tema: document.documentElement.dataset.tema, fundo: getComputedStyle(document.body).backgroundColor, transbordo: document.documentElement.scrollWidth - document.documentElement.clientWidth }));
      info.erros = erros; out[`${nome}-${tema}`] = info; await ctx.close();
    }
  }
  // alternar pelo botão e conferir que fica salvo
  const ctx = await b.newContext({ viewport: { width: 1366, height: 900 }, colorScheme: "dark" }); const p = await ctx.newPage();
  await p.goto("http://localhost:8787/"); await p.evaluate(() => localStorage.clear()); await p.reload(); await p.waitForTimeout(800);
  const sistema = await p.evaluate(() => document.documentElement.dataset.tema);
  await p.click("#tema"); const depois = await p.evaluate(() => [document.documentElement.dataset.tema, localStorage.getItem("leitor-voz:tema"), document.getElementById("tema").getAttribute("aria-pressed")]);
  await p.reload(); await p.waitForTimeout(500); const recarregado = await p.evaluate(() => document.documentElement.dataset.tema);
  out.botao = { sistemaEscuro: sistema, aposClique: depois, aposRecarregar: recarregado };
  console.log(JSON.stringify(out, null, 1)); await b.close();
})();
