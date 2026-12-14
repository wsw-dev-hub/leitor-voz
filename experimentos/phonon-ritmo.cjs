// duration_delta do Phonon (condição do modelo, fixada ao carregar): duração e qualidade por valor.
const { chromium } = require("playwright");
const fs = require("fs");
const DIR = process.env.PASTA || "/tmp/phonon-isadora";
const SAIDA = process.env.SAIDA || "/home/claude/ritmo";
fs.mkdirSync(SAIDA, { recursive: true });
const FRASES = fs.readFileSync(process.env.FRASES, "utf8").split("\n").filter(Boolean);
const DELTAS = (process.env.DELTAS || "-0.2,-0.1,0,0.1,0.2,0.3").split(",").map(Number);
(async () => {
  const b = await chromium.launch();
  const p = await (await b.newContext()).newPage();
  await p.route(/\/phonon-teste\//, (r) => {
    const nome = r.request().url().split("/").pop();
    const body = fs.readFileSync(`${DIR}/${nome}`);
    r.fulfill({ status: 200, body, headers: { "Content-Length": String(body.length), "Cross-Origin-Resource-Policy": "same-origin" } });
  });
  await p.route(/fonts\.|jsdelivr|huggingface/, (r) => r.fulfill({ status: 404, body: "" }));
  await p.goto("http://localhost:8787/laboratorio");
  const out = await p.evaluate(async ({ FRASES, DELTAS }) => {
    const { PhononTTS } = await import("/vendor/phonon-tts-0.7.1/index.js");
    const model = { weights: { q8: "/phonon-teste/model.q8.gguf" }, tokenizer: "/phonon-teste/tokenizer.json", config: "/phonon-teste/config.json", voices: { v: "/phonon-teste/NuUr_x5V90hSHzCJ.safetensors" }, defaultVoice: "v" };
    const r = [];
    for (const d of DELTAS) {
      const tts = await PhononTTS.load({ lang: "pt", model, cache: false, conditions: { duration_delta: d } });
      for (const [i, f] of FRASES.entries()) {
        const pcm = await tts.synth(f, { voice: "v" });
        r.push({ d, i, pcm: Array.from(pcm), threads: tts.threads });
      }
      tts.dispose();
    }
    return r;
  }, { FRASES, DELTAS });
  for (const o of out) {
    const buf = Buffer.alloc(o.pcm.length * 4);
    o.pcm.forEach((v, k) => buf.writeFloatLE(v, k * 4));
    fs.writeFileSync(`${SAIDA}/f${o.i + 1}_d${o.d}.f32`, buf);
  }
  console.log(JSON.stringify({ n: out.length, threads: out[0]?.threads }));
  await b.close();
})();
