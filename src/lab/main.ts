import { montarTema } from "../tema";
import { aplicarPredefinicao, PADRAO, PREDEFINICOES, TEXTOS_EXEMPLO, type Ajustes } from "./ajustes";
import { wav, type Metricas } from "./audio";
import { DOADORES, PHONON_MODELO_HF, PHONON_VOZES_HF, VOZES, vozPorId } from "./catalogo";
import { apagarArquivos, baixarDoHub, estadoArquivos, faltando, guardarArquivos } from "./phonon";
import { limparCache } from "./download";
import type { Pedido, Resposta } from "./motor.worker";
import MotorWorker from "./motor.worker?worker";

type Lado = "a" | "b";
const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const CHAVE = "lab-voz:v1";

// ------------------------------------------------------------------ estado
interface Resultado {
  url: string;
  metricas: Metricas;
  tempoMs: number;
  trechos: { texto: string; estilo: string; fonemas: string; vel: number; ganhoDb: number; detalhe: string }[];
  voz: string;
}
const salvo = ler();
// vozes que saíram do catálogo voltam para a padrão
for (const l of ["a", "b"] as const) if (salvo?.[l]?.voz && !VOZES.some((v) => v.id === salvo[l]!.voz)) delete salvo[l]!.voz;
const estado: { a: Ajustes; b: Ajustes; texto: string; resultado: Partial<Record<Lado, Resultado>> } = {
  a: { ...PADRAO, ...salvo?.a },
  b: { ...PADRAO, voz: "piper-faber", ...salvo?.b },
  texto: salvo?.texto ?? TEXTOS_EXEMPLO[0].texto,
  resultado: {},
};

function ler(): { a?: Partial<Ajustes>; b?: Partial<Ajustes>; texto?: string } | null {
  try {
    return JSON.parse(localStorage.getItem(CHAVE) ?? "null");
  } catch {
    return null;
  }
}
function salvar() {
  try {
    localStorage.setItem(CHAVE, JSON.stringify({ a: estado.a, b: estado.b, texto: estado.texto }));
  } catch {
    /* sem armazenamento: segue em memória */
  }
}

// ------------------------------------------------------------------ worker
const worker: Worker = new MotorWorker();
const esperando = new Map<string, Lado>();
worker.onmessage = (ev: MessageEvent<Resposta>) => {
  const r = ev.data;
  if (r.tipo === "info") {
    $("estado").textContent = r.isolado
      ? `Motor local pronto, ${r.threads} ${r.threads === 1 ? "thread" : "threads"}`
      : "Motor local pronto, 1 thread (sem isolamento do navegador)";
    $("estado").dataset.ok = "1";
    return;
  }
  const lado = esperando.get(r.id);
  if (!lado) return;
  if (r.tipo === "etapa") return mostrarEtapa(lado, r.texto, r.fracao);
  if (r.tipo === "parte") return; // o laboratório espera o arquivo inteiro
  esperando.delete(r.id);
  ocupado(lado, false);
  if (r.tipo === "erro") return mostrarEtapa(lado, r.mensagem, undefined, true);
  const antigo = estado.resultado[lado];
  if (antigo) URL.revokeObjectURL(antigo.url);
  const url = URL.createObjectURL(wav(r.audio, r.sampleRate));
  estado.resultado[lado] = { url, metricas: r.metricas, tempoMs: r.tempoMs, trechos: r.trechos as Resultado["trechos"], voz: vozPorId(estado[lado].voz).nome };
  const seg = r.metricas.duracaoS;
  mostrarEtapa(lado, `Pronto: ${seg.toFixed(1)} s de fala gerados em ${(r.tempoMs / 1000).toFixed(1)} s${r.carregarMs > 1500 ? `, mais ${(r.carregarMs / 1000).toFixed(0)} s para carregar a voz` : ""}.`);
  mostrarResultado(lado);
  void ($(`player-${lado}`) as HTMLAudioElement).play().catch(() => {});
};
worker.postMessage({ tipo: "info" } satisfies Pedido);

let contador = 0;
function gerar(lado: Lado) {
  if (!estado.texto.trim()) return mostrarEtapa(lado, "Digite um texto para gerar a fala.", undefined, true);
  const id = `${lado}-${++contador}`;
  esperando.set(id, lado);
  ocupado(lado, true);
  mostrarEtapa(lado, "Na fila…");
  worker.postMessage({ tipo: "gerar", id, texto: estado.texto, ajustes: { ...estado[lado] } } satisfies Pedido);
}

// ------------------------------------------------------------------ cartões das tomadas
interface Controle {
  campo: keyof Ajustes;
  rotulo: string;
  min: number;
  max: number;
  passo: number;
  /** todas · kokoro · piper · phonon · fonemas (Kokoro e Piper, que leem fonemas do espeak) */
  grupo: "todas" | "kokoro" | "piper" | "phonon" | "fonemas";
  formato: (v: number) => string;
  dica: string;
}
const pct = (v: number) => `${Math.round(v * 100)}%`;
const VOGAIS_ROTULO: Record<string, string> = {
  "-2": "á é ó, forte", "-1": "á é ó, leve", "0": "padrão", "1": "â ê ô, leve", "2": "â ê ô, forte",
};
const CONTROLES: Controle[] = [
  { campo: "velocidade", rotulo: "Velocidade", min: 0.6, max: 1.4, passo: 0.01, grupo: "todas", formato: pct, dica: "100% é a velocidade original da voz." },
  { campo: "pausas", rotulo: "Pausas entre frases", min: 0.4, max: 2.5, passo: 0.05, grupo: "todas", formato: pct, dica: "Alonga ou encurta os silêncios depois de ponto, pergunta e exclamação." },
  { campo: "vogais", rotulo: "Vogais átonas", min: -2, max: 2, passo: 1, grupo: "fonemas", formato: (v) => VOGAIS_ROTULO[String(v)], dica: "Som fechado (á é ó) ou aberto (â ê ô), nos termos do projeto. A sílaba tônica não muda. Atenção: no lado â ê ô as vogais antes da tônica ficam reduzidas, como em Portugal; para o falar paulista e carioca, deixe em 0." },
  { campo: "brasileiro", rotulo: "Pronúncia brasileira", min: 0, max: 2, passo: 1, grupo: "fonemas", formato: (v) => ["desligada", "sem traços de Portugal", "sílabas marcadas"][v] ?? "", dica: "Tira a vogal escura depois do r (\"pɔɾəta\"), põe o [i] de apoio do Brasil em consoantes soltas (\"ritmo\" → \"hitʃimu\", \"pneu\" → \"pineu\"), faz o l final soar [u], mantém plenas as vogais antes da tônica e corrige palavras que o gerador fala como em Portugal (\"controle\" → \"contrôle\"). O nível 2 também marca cada sílaba." },
  { campo: "reforcoFinal", rotulo: "Vogal final das frases", min: 0, max: 10, passo: 0.5, grupo: "todas", formato: (v) => (v < 0.1 ? "sem reforço" : `+${v.toFixed(1).replace(".", ",")} dB`), dica: "A voz costuma sussurrar a última vogal da frase (\"vent'\", \"noit'\"), como em Portugal. O reforço aumenta o volume desse final para a vogal ser ouvida." },
  { campo: "duracaoL", rotulo: "Duração do l", min: 0.5, max: 1.5, passo: 0.5, grupo: "kokoro", formato: (v) => (v < 0.75 ? "curto (25 ms)" : v > 1.25 ? "longo (75 ms)" : "normal (50 ms)"), dica: "Duração do l no começo da sílaba. Normal é como o modelo faz (50 ms); curto tira a sensação de l esticado (\"responsabil-lidade\", \"del-les\")." },
  { campo: "soproT", rotulo: "Sopro do t", min: 0, max: 14, passo: 2, grupo: "kokoro", formato: (v) => (v > 0 ? `−${v} dB` : "desligado"), dica: "dB tirados da faixa aguda (1,5–6 kHz) do t até o começo da vogal em \"tu\" (100%), \"to\" (80%) e \"tó\" (50%). −10 dB deixa a Santa no nível das vozes em português." },
  { campo: "chiadoFinal", rotulo: "Chiado do fim", min: 0, max: 40, passo: 10, grupo: "kokoro", formato: (v) => (v > 0 ? `−${v} dB` : "desligado"), dica: "Quando o fim da frase é alongado (\"caneta\", \"vida\", \"bonita\", ou o ponto mais longo do fecho), o tempo esticado da última vogal saía como chiado (\"canetax\"). O ajuste tira a faixa acima de 1,5 kHz só depois da vogal; a vogal e as consoantes antes dela não mudam." },
  { campo: "subidaPergunta", rotulo: "Subida da pergunta", min: 0, max: 10, passo: 1, grupo: "kokoro", formato: (v) => (v > 0 ? `até +${v} st` : "desligada"), dica: "Pergunta de sim/não: na última tônica o tom vai a 2 st acima do maior pico anterior (3 st acima da mediana numa pergunta de uma palavra), sem passar de 2 st acima do ponto mais agudo da própria frase nem da mediana + este valor; desce nas sílabas depois dela (SP/RJ). O modelo sozinho termina toda pergunta descendo. Perguntas com o que/quem/onde/quando/como/por que/qual/quanto não mudam." },
  { campo: "nitidezS", rotulo: "Nitidez do s", min: 0, max: 1.5, passo: 0.05, grupo: "kokoro", formato: (v) => (v < 0.03 ? "original" : pct(v)), dica: "O s desta voz sai entre \"s\" e \"ch\" (\"pro-ché-ssu\"). O ajuste tira o chiado só nos trechos de s; o ch e o j não mudam." },
  { campo: "timbre", rotulo: "Timbre", min: -1, max: 1, passo: 0.05, grupo: "todas", formato: (v) => (Math.abs(v) < 0.03 ? "original" : v > 0 ? `encorpado ${pct(v)}` : `brilhante ${pct(-v)}`), dica: "Encorpado tira agudos e reforça o corpo da voz: soa mais grave e maduro. Brilhante dá mais presença." },
  { campo: "enfase", rotulo: "Ênfase das palavras marcadas", min: 0, max: 2, passo: 0.1, grupo: "todas", formato: pct, dica: "Vale para as palavras entre *asteriscos* no texto: ficam mais lentas, mais fortes e com uma pausa antes." },
  { campo: "contraste", rotulo: "Contraste de volume", min: 0, max: 2, passo: 0.05, grupo: "todas", formato: pct, dica: "Quanto as emoções marcadas mudam o volume. 0% deixa tudo igual." },
  { campo: "bpm", rotulo: "Andamento da contagem", min: 60, max: 180, passo: 1, grupo: "todas", formato: (v) => `${v} BPM`, dica: "Usado nos trechos marcados com [contagem]." },
  { campo: "tom", rotulo: "Tom", min: 0.6, max: 1.8, passo: 0.02, grupo: "kokoro", formato: (v) => (v === 1 ? "original" : v < 1 ? `mais leve (${v.toFixed(2)})` : `mais grave (${v.toFixed(2)})`), dica: "Abaixo de 1 deixa a voz mais leve e jovem; acima, mais grave e madura." },
  { campo: "expressividade", rotulo: "Expressividade", min: 0, max: 0.7, passo: 0.01, grupo: "kokoro", formato: pct, dica: "Quanto da entonação vem da voz doadora escolhida abaixo. O timbre não muda." },
  { campo: "variacaoEntonacao", rotulo: "Variação de entonação", min: 0.2, max: 1.2, passo: 0.01, grupo: "piper", formato: (v) => v.toFixed(2), dica: "Valores maiores deixam a melodia da fala mais solta; menores, mais regular. Original: 0,67." },
  { campo: "variacaoPhonon", rotulo: "Variação da fala", min: 0.05, max: 1, passo: 0.05, grupo: "phonon", formato: (v) => v.toFixed(2).replace(".", ","), dica: "Temperatura do Phonon: valores maiores deixam a melodia e o ritmo mais soltos; menores, mais regulares. Original: 0,30. O mesmo texto com o mesmo valor sai sempre igual." },
  { campo: "variacaoRitmo", rotulo: "Variação de ritmo", min: 0.2, max: 1.4, passo: 0.01, grupo: "piper", formato: (v) => v.toFixed(2), dica: "Quanto a duração das sílabas varia. Original: 0,80." },
];

function montarTomada(lado: Lado) {
  const el = $(`tomada-${lado}`);
  const L = lado.toUpperCase();
  const outro = lado === "a" ? "B" : "A";
  const opcoesVoz = (motor: string, titulo: string) =>
    `<optgroup label="${titulo}">${VOZES.filter((v) => v.motor === motor).map((v) => `<option value="${v.id}">${v.nome}</option>`).join("")}</optgroup>`;
  el.innerHTML = `
    <div class="tomada-cab">
      <h2><span class="selo">${L}</span> Tomada ${L}</h2>
      <select class="predef" aria-label="Predefinição da tomada ${L}">
        <option value="">Aplicar predefinição…</option>
        ${PREDEFINICOES.map((p) => `<option value="${p.id}">${p.nome}</option>`).join("")}
      </select>
    </div>
    <label class="campo">
      <span>Voz</span>
      <select class="voz">${opcoesVoz("piper", "Piper (português do Brasil)")}${opcoesVoz("kokoro", "Kokoro")}${opcoesVoz("phonon", "Phonon (português do Brasil, uso não comercial)")}</select>
      <small class="voz-detalhe"></small>
    </label>
    <div class="controles">
      ${CONTROLES.map(
        (c) => `
        <div class="controle" data-grupo="${c.grupo}">
          <div class="controle-cab">
            <label for="${lado}-${c.campo}">${c.rotulo}</label>
            <output id="${lado}-${c.campo}-v"></output>
          </div>
          <input type="range" id="${lado}-${c.campo}" data-campo="${c.campo}" min="${c.min}" max="${c.max}" step="${c.passo}" />
          <small>${c.dica}</small>
        </div>`,
      ).join("")}
      <label class="campo" data-grupo="fonemas">
        <span>Sotaque</span>
        <select class="sotaque">
          <option value="neutro">Neutro (padrão do modelo)</option>
          <option value="paulistano">Paulistano: r batido em "porta", "falar"</option>
          <option value="carioca">Carioca: s chiado e r aspirado em "mesmo", "porta"</option>
        </select>
      </label>
      <label class="campo" data-grupo="kokoro">
        <span>Voz doadora de entonação</span>
        <select class="doador">${DOADORES.map((d) => `<option value="${d.id}">${d.nome}</option>`).join("")}</select>
      </label>
    </div>
    <div class="acoes">
      <button type="button" class="btn-prim gerar">Gerar ${L}</button>
      <button type="button" class="btn-sec restaurar">Restaurar</button>
      <button type="button" class="btn-sec copiar">Copiar para ${outro}</button>
    </div>
    <div class="progresso" hidden><div class="barra"><i></i></div><p class="etapa" role="status" aria-live="polite"></p></div>
    <div class="resultado" hidden>
      <audio id="player-${lado}" controls></audio>
      <dl class="metricas"></dl>
      <div class="acoes-res">
        <a class="baixar" download>Baixar WAV</a>
        <button type="button" class="btn-link exportar">Copiar ajustes (JSON)</button>
      </div>
    </div>`;

  el.querySelectorAll<HTMLInputElement>('input[type="range"]').forEach((inp) =>
    inp.addEventListener("input", () => {
      (estado[lado] as unknown as Record<string, number>)[inp.dataset.campo!] = Number(inp.value);
      atualizarValores(lado);
      salvar();
    }),
  );
  sel(lado, "voz").addEventListener("change", (e) => {
    estado[lado].voz = (e.target as HTMLSelectElement).value;
    preencher(lado);
    salvar();
  });
  sel(lado, "sotaque").addEventListener("change", (e) => {
    estado[lado].sotaque = (e.target as HTMLSelectElement).value as Ajustes["sotaque"];
    salvar();
  });
  sel(lado, "doador").addEventListener("change", (e) => {
    estado[lado].doador = (e.target as HTMLSelectElement).value;
    salvar();
  });
  sel(lado, "predef").addEventListener("change", (e) => {
    const s = e.target as HTMLSelectElement;
    if (!s.value) return;
    estado[lado] = aplicarPredefinicao(estado[lado], s.value);
    s.value = "";
    preencher(lado);
    salvar();
  });
  el.querySelector(".gerar")!.addEventListener("click", () => gerar(lado));
  el.querySelector(".restaurar")!.addEventListener("click", () => {
    estado[lado] = { ...PADRAO, voz: estado[lado].voz };
    preencher(lado);
    salvar();
  });
  el.querySelector(".copiar")!.addEventListener("click", () => {
    const destino: Lado = lado === "a" ? "b" : "a";
    estado[destino] = { ...estado[lado] };
    preencher(destino);
    salvar();
  });
  el.querySelector(".exportar")!.addEventListener("click", async (e) => {
    const b = e.target as HTMLButtonElement;
    try {
      await navigator.clipboard.writeText(JSON.stringify(estado[lado], null, 2));
      b.textContent = "Ajustes copiados";
    } catch {
      b.textContent = "Não foi possível copiar";
    }
    setTimeout(() => (b.textContent = "Copiar ajustes (JSON)"), 2500);
  });
}

const sel = (lado: Lado, cls: string) => $(`tomada-${lado}`).querySelector<HTMLSelectElement>(`select.${cls}`)!;

function preencher(lado: Lado) {
  const a = estado[lado];
  const voz = vozPorId(a.voz);
  sel(lado, "voz").value = voz.id;
  sel(lado, "doador").value = a.doador;
  sel(lado, "sotaque").value = a.sotaque;
  const el = $(`tomada-${lado}`);
  el.dataset.motor = voz.motor;
  el.querySelector(".voz-detalhe")!.textContent =
    voz.motor === "phonon"
      ? `${voz.detalhe} Precisa dos arquivos do modelo (${voz.tamanhoMb} MB), escolhidos uma vez em "Arquivos do Phonon".`
      : `${voz.detalhe} Download de ${voz.tamanhoMb} MB na primeira vez.`;
  for (const c of CONTROLES) ($(`${lado}-${c.campo}`) as HTMLInputElement).value = String(a[c.campo] ?? PADRAO[c.campo]);
  atualizarValores(lado);
  void mostrarArquivosPhonon();
}

function atualizarValores(lado: Lado) {
  for (const c of CONTROLES) $(`${lado}-${c.campo}-v`).textContent = c.formato((estado[lado][c.campo] ?? PADRAO[c.campo]) as number);
}

function ocupado(lado: Lado, sim: boolean) {
  const el = $(`tomada-${lado}`);
  const b = el.querySelector<HTMLButtonElement>(".gerar")!;
  b.disabled = sim;
  b.textContent = sim ? "Gerando…" : `Gerar ${lado.toUpperCase()}`;
  el.querySelector<HTMLElement>(".progresso")!.hidden = false;
}

function mostrarEtapa(lado: Lado, texto: string, fracao?: number, erro = false) {
  const el = $(`tomada-${lado}`);
  const p = el.querySelector<HTMLElement>(".progresso")!;
  p.hidden = false;
  p.dataset.erro = erro ? "1" : "";
  p.querySelector(".etapa")!.textContent = texto;
  const barra = p.querySelector<HTMLElement>(".barra")!;
  barra.hidden = fracao === undefined;
  if (fracao !== undefined) barra.querySelector<HTMLElement>("i")!.style.width = `${Math.round(Math.min(1, fracao) * 100)}%`;
}

const fmt = {
  s: (v: number) => `${v.toFixed(1)} s`,
  hz: (v: number) => (v ? `${Math.round(v)} Hz` : "—"),
  st: (v: number) => `${v.toFixed(1)} st`,
  ms: (v: number) => `${Math.round(v)} ms`,
};

function mostrarResultado(lado: Lado) {
  const r = estado.resultado[lado]!;
  const el = $(`tomada-${lado}`);
  el.querySelector<HTMLElement>(".resultado")!.hidden = false;
  ($(`player-${lado}`) as HTMLAudioElement).src = r.url;
  const baixar = el.querySelector<HTMLAnchorElement>(".baixar")!;
  baixar.href = r.url;
  baixar.download = `tomada-${lado}-${r.voz.toLowerCase()}.wav`;
  const m = r.metricas;
  el.querySelector(".metricas")!.innerHTML = [
    ["Duração", fmt.s(m.duracaoS)],
    ["Tom médio", fmt.hz(m.tomMedioHz)],
    ["Variação do tom", fmt.st(m.variacaoTomSt)],
    ["Pausas", `${m.pausas}, média de ${fmt.ms(m.pausaMediaMs)}`],
    ["Faixa de volume", `${(m.volumeMaxDb - m.volumeMinDb).toFixed(1)} dB`],
    ["Brilho do timbre", fmt.hz(m.brilhoHz)],
    ["Tempo para gerar", fmt.s(r.tempoMs / 1000)],
  ].map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join("");

  const ol = $(`trechos-${lado}`);
  ol.innerHTML = "";
  for (const t of r.trechos) {
    const li = document.createElement("li");
    li.innerHTML = `<p class="t-texto"></p><p class="t-meta"></p><p class="t-fon"></p>`;
    li.querySelector(".t-texto")!.textContent = t.texto;
    li.querySelector(".t-meta")!.textContent = `${t.estilo}, velocidade ${pct(t.vel)}, volume ${t.ganhoDb >= 0 ? "+" : ""}${t.ganhoDb.toFixed(1)} dB, ${t.detalhe}`;
    li.querySelector(".t-fon")!.textContent = t.fonemas;
    ol.append(li);
  }
  atualizarComparacao();
}

function atualizarComparacao() {
  const { a, b } = estado.resultado;
  $("comparacao").hidden = !(a && b);
  if (!a || !b) return;
  const linhas: [string, number, number, (v: number) => string][] = [
    ["Duração", a.metricas.duracaoS, b.metricas.duracaoS, fmt.s],
    ["Tom médio", a.metricas.tomMedioHz, b.metricas.tomMedioHz, fmt.hz],
    ["Variação do tom", a.metricas.variacaoTomSt, b.metricas.variacaoTomSt, fmt.st],
    ["Pausa média", a.metricas.pausaMediaMs, b.metricas.pausaMediaMs, fmt.ms],
    ["Faixa de volume", a.metricas.volumeMaxDb - a.metricas.volumeMinDb, b.metricas.volumeMaxDb - b.metricas.volumeMinDb, (v) => `${v.toFixed(1)} dB`],
    ["Brilho do timbre", a.metricas.brilhoHz, b.metricas.brilhoHz, fmt.hz],
    ["Tempo para gerar", a.tempoMs / 1000, b.tempoMs / 1000, fmt.s],
  ];
  $("comp-corpo").innerHTML =
    `<tr><th scope="row">Voz</th><td>${a.voz}</td><td>${b.voz}</td><td></td></tr>` +
    linhas
      .map(([k, va, vb, f]) => {
        const dif = va ? ((vb - va) / Math.abs(va)) * 100 : 0;
        return `<tr><th scope="row">${k}</th><td>${f(va)}</td><td>${f(vb)}</td><td>${va ? `${dif >= 0 ? "+" : ""}${dif.toFixed(0)}%` : "—"}</td></tr>`;
      })
      .join("");
}

// ------------------------------------------------------------------ texto e início
const ta = $<HTMLTextAreaElement>("texto");
const exemplo = $<HTMLSelectElement>("exemplo");
exemplo.innerHTML = `<option value="">Escolher…</option>${TEXTOS_EXEMPLO.map((t) => `<option value="${t.id}">${t.nome}</option>`).join("")}`;
exemplo.addEventListener("change", () => {
  const t = TEXTOS_EXEMPLO.find((x) => x.id === exemplo.value);
  if (t) {
    ta.value = estado.texto = t.texto;
    salvar();
  }
  exemplo.value = "";
});
ta.value = estado.texto;
ta.addEventListener("input", () => {
  estado.texto = ta.value;
  salvar();
});
const usar = $<HTMLInputElement>("usar-marcacoes");
usar.checked = estado.a.usarMarcacoes;
usar.addEventListener("change", () => {
  estado.a.usarMarcacoes = estado.b.usarMarcacoes = usar.checked;
  salvar();
});
$("gerar-ambas").addEventListener("click", () => {
  gerar("a");
  gerar("b");
});
$("limpar").addEventListener("click", async () => {
  await limparCache();
  $("limpar").textContent = "Vozes apagadas. Serão baixadas de novo no próximo uso.";
});

// ------------------------------------------------------------------ arquivos do Phonon
$<HTMLAnchorElement>("phonon-link-modelo").href = PHONON_MODELO_HF;
$<HTMLAnchorElement>("phonon-link-token").href = "https://huggingface.co/settings/tokens";
$<HTMLAnchorElement>("phonon-link-arquivos").href = `${PHONON_MODELO_HF}/tree/main`;
$<HTMLAnchorElement>("phonon-link-vozes").href = `${PHONON_VOZES_HF}/tree/main/voices`;
const usaPhonon = () => (["a", "b"] as const).some((l) => vozPorId(estado[l].voz).motor === "phonon");
async function mostrarArquivosPhonon(mensagem?: string) {
  const painel = $("phonon-arquivos");
  painel.hidden = !usaPhonon();
  if (painel.hidden) return;
  const e = await estadoArquivos();
  const linha = (ok: boolean, nome: string, extra = "") =>
    `<li data-ok="${ok ? 1 : 0}"><span class="marca-ok" aria-hidden="true">${ok ? "✓" : "–"}</span><span><code>${nome}</code> ${ok ? extra || "guardado" : "falta"}</span></li>`;
  const nomes = VOZES.filter((v) => v.motor === "phonon");
  const locais = nomes.filter((v) => e.vozes.includes(v.arquivo)).map((v) => v.nome);
  $("phonon-lista").innerHTML = [
    linha(e.config, "config.json"),
    linha(e.tokenizer, "tokenizer.json"),
    linha(!!e.pesos, e.pesos === "f32" ? "model.safetensors" : "model.q8.gguf", e.pesos ? `guardado (${e.pesosMb.toFixed(1).replace(".", ",")} MB)` : ""),
    `<li data-ok="1"><span class="marca-ok" aria-hidden="true">✓</span><span>Vozes: ${
      locais.length === nomes.length
        ? "todas guardadas neste navegador"
        : locais.length
          ? `${locais.join(", ")} guardadas; as outras vêm do catálogo no primeiro uso`
          : "vêm do catálogo da Gradium no primeiro uso de cada uma"
    }</span></li>`,
  ].join("");
  const falta = faltando(e);
  $("phonon-situacao").textContent =
    mensagem ?? (falta.length ? `Falta escolher: ${falta.join(", ")}.` : "Pronto: o Phonon pode ser usado nas tomadas.");
  $("phonon-situacao").dataset.ok = falta.length ? "" : "1";
}
$<HTMLInputElement>("phonon-escolher").addEventListener("change", async (ev) => {
  const inp = ev.target as HTMLInputElement;
  const arquivos = [...(inp.files ?? [])];
  inp.value = "";
  if (!arquivos.length) return;
  $("phonon-situacao").textContent = "Guardando os arquivos…";
  try {
    const { guardados, ignorados } = await guardarArquivos(arquivos);
    const e = await estadoArquivos();
    const falta = faltando(e);
    const partes = [`${guardados.length} ${guardados.length === 1 ? "arquivo guardado" : "arquivos guardados"}.`];
    if (ignorados.length) partes.push(`Ignorados (não são do Phonon): ${ignorados.join(", ")}.`);
    partes.push(falta.length ? `Falta escolher: ${falta.join(", ")}.` : "Pronto: o Phonon pode ser usado nas tomadas.");
    await mostrarArquivosPhonon(partes.join(" "));
  } catch (err) {
    $("phonon-situacao").textContent = err instanceof Error ? err.message : String(err);
  }
});
$("phonon-baixar").addEventListener("click", async () => {
  const botao = $<HTMLButtonElement>("phonon-baixar");
  const campo = $<HTMLInputElement>("phonon-token");
  const prog = $("phonon-progresso");
  const barra = prog.querySelector<HTMLElement>("i")!;
  botao.disabled = true;
  botao.textContent = "Baixando…";
  prog.hidden = false;
  barra.style.width = "0%";
  $("phonon-situacao").dataset.ok = "";
  $("phonon-situacao").textContent = "Conferindo o acesso ao modelo…";
  try {
    const { vozesFalharam } = await baixarDoHub(campo.value, (feito, total, arquivo) => {
      barra.style.width = `${Math.round(Math.min(1, total ? feito / total : 0) * 100)}%`;
      $("phonon-situacao").textContent = `Baixando ${arquivo}: ${feito.toFixed(1).replace(".", ",")} de ${total.toFixed(0)} MB`;
    });
    campo.value = "";
    barra.style.width = "100%";
    await mostrarArquivosPhonon(
      vozesFalharam.length
        ? `Modelo baixado. As vozes ${vozesFalharam.join(", ")} não vieram agora e serão baixadas no primeiro uso.`
        : "Modelo e vozes baixados. Pronto: o Phonon pode ser usado nas tomadas.",
    );
  } catch (err) {
    $("phonon-situacao").textContent = err instanceof Error ? err.message : String(err);
  } finally {
    botao.disabled = false;
    botao.textContent = "Baixar do Hugging Face";
    prog.hidden = true;
  }
});
$("phonon-apagar").addEventListener("click", async () => {
  await apagarArquivos();
  await mostrarArquivosPhonon("Arquivos do Phonon apagados deste navegador.");
});

montarTomada("a");
montarTomada("b");
preencher("a");
preencher("b");

montarTema();
