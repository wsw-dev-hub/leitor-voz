// Uso: com o app rodando em http://localhost:8787 (npx wrangler dev), rode: node testes/auditoria-responsiva.cjs
// Requer o Playwright instalado (npm i -D playwright && npx playwright install chromium).
// Auditoria de responsividade: app e laboratório em várias larguras e estados.
const { chromium } = require("playwright");

const TELAS = [
  [320, 640, "celular pequeno"], [360, 740, "Android"], [375, 667, "iPhone SE"], [390, 844, "iPhone 14"],
  [414, 896, "celular grande"], [768, 1024, "tablet retrato"], [844, 390, "celular deitado"],
  [919, 900, "logo abaixo de 920"], [921, 900, "logo acima de 920"], [1024, 768, "tablet deitado"],
  [1280, 800, "notebook"], [1920, 1080, "monitor"],
];

// Roda dentro da página
function medir(opts) {
  // largura real da tela: no modo celular, innerWidth cresce junto com o conteúdo que transborda
  const W = document.documentElement.clientWidth, H = innerHeight;
  const visivel = (el) => {
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && cs.visibility !== "hidden" && cs.display !== "none" && !el.closest("[hidden]");
  };
  const rolavel = (el) => {
    for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      const o = getComputedStyle(p).overflowX;
      if (o === "auto" || o === "scroll" || o === "hidden" || o === "clip") return true;
    }
    return false;
  };
  const nome = (el) => el.id ? `#${el.id}` : `${el.tagName.toLowerCase()}.${[...el.classList].slice(0, 2).join(".")}`;
  const todos = [...document.querySelectorAll("body *")].filter(visivel);
  const fora = todos.filter((el) => { const r = el.getBoundingClientRect(); return (r.right > W + 1 || r.left < -1) && !rolavel(el) && !el.closest("dialog:not([open])"); });
  const cortados = todos.filter((el) => /^(BUTTON|LABEL|H1|H2|H3|A|SPAN|STRONG|SMALL|LEGEND|SUMMARY|DT|DD|TD|TH)$/.test(el.tagName)
    && el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).textOverflow !== "ellipsis" && el.clientWidth > 0 && !rolavel(el));
  const interativos = todos.filter((el) => el.matches("button, a[href], select, summary, input[type=range], input[type=checkbox], textarea, input:not([type=radio])") || el.matches(".opcao, .segmentado label"));
  const toques = interativos.map((el) => { const alvo = el.matches("input[type=checkbox]") && el.closest("label") ? el.closest("label") : el; const r = alvo.getBoundingClientRect(); return { n: nome(el), h: Math.round(r.height), w: Math.round(r.width) }; });
  const campos = todos.filter((el) => el.matches("input:not([type=range]):not([type=checkbox]):not([type=radio]), select, textarea"))
    .map((el) => ({ n: nome(el), px: parseFloat(getComputedStyle(el).fontSize) })).filter((c) => c.px < 16);
  const fontes = todos.filter((el) => [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()))
    .map((el) => parseFloat(getComputedStyle(el).fontSize));
  const res = {
    transbordo: Math.max(document.documentElement.scrollWidth, innerWidth) - W,
    fora: [...new Set(fora.map(nome))].slice(0, 6),
    cortados: [...new Set(cortados.map(nome))].slice(0, 6),
    toqueMenor24: [...new Set(toques.filter((t) => Math.min(t.h, t.w) < 24).map((t) => `${t.n} ${t.w}×${t.h}`))].slice(0, 6),
    toqueMenor44: toques.filter((t) => t.h < 44).length + "/" + toques.length,
    exemplos44: [...new Set(toques.filter((t) => t.h < 44).map((t) => `${t.n.split(".")[0]}.${t.n.split(".")[1] ?? ""} ${t.h}px`))].slice(0, 5),
    camposAbaixo16: [...new Set(campos.map((c) => `${c.n} ${c.px}px`))].slice(0, 6),
    fonteMinima: fontes.length ? Math.min(...fontes) : 0,
  };
  if (opts.app) {
    const con = document.querySelector(".console").getBoundingClientRect();
    const pad = parseFloat(getComputedStyle(document.body).paddingBottom);
    res.console = { altura: Math.round(con.height), espacoReservado: Math.round(pad), cobre: Math.round(con.height) > pad - 4 };
    const t = document.getElementById("toast");
    if (!t.hidden) res.avisoSobrePoeConsole = t.getBoundingClientRect().bottom > con.top + 1;
    const d = document.getElementById("sugestao");
    if (d.open) { const r = d.getBoundingClientRect(); res.dialogo = { cabe: r.top >= -1 && r.bottom <= H + 1 && r.left >= -1 && r.right <= W + 1, alt: Math.round(r.height), H }; }
  }
  return res;
}

async function estadoAppGerado(p) {
  await p.evaluate(() => {
    const pl = document.getElementById("player"); pl.hidden = false;
    document.getElementById("baixar").hidden = false;
    const s = document.getElementById("status"); s.textContent = "Pronto. Este áudio veio do cache, sem novo custo."; s.dataset.tipo = "ok";
    document.getElementById("historico-wrap").hidden = false;
    document.getElementById("historico").innerHTML = '<li><button type="button">Ouvir</button><span><strong>Professor de dança</strong> OpenAI, 1.234 caracteres, 21:30 (do cache, sem custo)</span><a href="#">Baixar</a></li>';
    const t = document.getElementById("toast"); document.getElementById("toast-msg").textContent = "Voz: Homem adulto, didática, ritmo ágil. Marcações aplicadas no texto."; document.getElementById("toast-acao").hidden = false; t.hidden = false;
  });
}

async function estadoLabResultado(p) {
  await p.evaluate(() => {
    for (const l of ["a", "b"]) {
      const el = document.getElementById(`tomada-${l}`);
      const pr = el.querySelector(".progresso"); pr.hidden = false; pr.querySelector(".etapa").textContent = "Pronto: 15.8 s de fala gerados em 23.9 s, mais 17 s para carregar a voz.";
      el.querySelector(".resultado").hidden = false;
      el.querySelector(".metricas").innerHTML = [["Duração", "15.8 s"], ["Tom médio", "128 Hz"], ["Variação do tom", "8.9 st"], ["Pausas", "9, média de 367 ms"], ["Faixa de volume", "15.0 dB"], ["Tempo para gerar", "23.9 s"]].map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join("");
      document.getElementById(`trechos-${l}`).innerHTML = '<li><p class="t-texto">Hoje vamos revisar a sequência do segundo bloco, com atenção à transferência de peso.</p><p class="t-meta">base, velocidade 105%, volume +0.0 dB, tom 1.00, expressividade 0.40</p><p class="t-fon">ˈoʒy vˌɐ̃mʊz xˌevizˈaɾ a sˌekwˈAŋsjæ dʊ sˌeɡˈũŋdʊ blˈɔkʊ, kˌoŋ ˌateɪŋsˈɐ̃ʊ̃ ˈa tɾˌɐ̃ŋsfeɾˈeɪŋsjæ dʒy pˈezʊ.</p></li>';
    }
    document.getElementById("comparacao").hidden = false;
    document.getElementById("comp-corpo").innerHTML = '<tr><th scope="row">Variação do tom</th><td>0.0 st</td><td>8.9 st</td><td>—</td></tr><tr><th scope="row">Tempo para gerar</th><td>0.3 s</td><td>23.9 s</td><td>+6963%</td></tr>';
    document.querySelector("details.detalhes").open = true;
  });
}

(async () => {
  const b = await chromium.launch();
  const rel = [];
  const prints = process.argv[2] === "prints";
  for (const [w, h, rotulo] of TELAS) {
    const ctx = await b.newContext({ viewport: { width: w, height: h }, hasTouch: w <= 920, isMobile: w <= 920 && w < h });
    const p = await ctx.newPage();
    await p.route(/fonts\.(googleapis|gstatic)\.com|cdn\.jsdelivr|huggingface/, (r) => r.abort());
    // App
    await p.goto("http://localhost:8787/"); await p.waitForTimeout(700);
    const linha = { tela: `${w}×${h} ${rotulo}` };
    linha.app = await p.evaluate(medir, { app: true });
    if (w <= 920) { await p.click('.aba[data-aba="voz"]'); await p.waitForTimeout(150); linha.appVoz = await p.evaluate(medir, { app: true }); await p.click('.aba[data-aba="texto"]'); }
    await estadoAppGerado(p); await p.waitForTimeout(150);
    linha.appGerado = await p.evaluate(medir, { app: true });
    if (prints && [320, 390, 844, 1280].includes(w)) await p.screenshot({ path: `/tmp/resp-app-${w}.png`, fullPage: false });
    await p.evaluate(() => (document.getElementById("toast").hidden = true));
    await p.click("#sugerir"); await p.waitForSelector("dialog[open]");
    linha.dialogo = await p.evaluate(medir, { app: true });
    // Laboratório
    await p.goto("http://localhost:8787/laboratorio"); await p.waitForTimeout(700);
    linha.lab = await p.evaluate(medir, {});
    await estadoLabResultado(p); await p.waitForTimeout(150);
    linha.labResultado = await p.evaluate(medir, {});
    if (prints && [320, 844].includes(w)) await p.screenshot({ path: `/tmp/resp-lab-${w}.png`, fullPage: true });
    rel.push(linha);
    await ctx.close();
  }
  console.log(JSON.stringify(rel, null, 0));
  await b.close();
})();
