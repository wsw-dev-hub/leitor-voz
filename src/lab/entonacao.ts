// Entonação de pergunta de sim/não, como em São Paulo e no Rio: o tom sobe na última sílaba tônica
// ("Ele che-GOU↗?", "Você gosta de MÚ↗-si-ca↘?") e, se houver sílabas depois dela, desce nelas.
// O Kokoro termina toda frase descendo, com "?" ou sem (medido: "Ele chegou?" e "Ele chegou." caem
// os mesmos ~10 semitons no fim). Aqui o tom do áudio gerado é refeito a partir da tônica, sem mudar
// a duração nem o timbre: as ondas de cada período da voz são recortadas e sobrepostas mais juntas
// (tom mais alto) ou mais separadas (PSOLA, o mesmo método do Praat).

/** Palavras que abrem pergunta com "o que/quem/onde…": essa pergunta desce no fim, como afirmação. */
const PALAVRA_QU =
  "o\\s+que|o\\s+quê|que|quê|quem|onde|aonde|donde|de\\s+onde|pra\\s+onde|para\\s+onde|quando|como|por\\s*que|por\\s*quê|porque|pra\\s+que|para\\s+que|qual|quais|quanto|quanta|quantos|quantas|cadê|de\\s+quem|com\\s+quem|a\\s+quem|em\\s+que|de\\s+que";
/** Começos que não mudam a pergunta: "E aí, quem…", "Mas, afinal, o que…". */
const INICIO = "(?:(?:e|mas|então|ora|afinal|ah|ei|aí|bom|enfim)[,\\s]+)*";
const PERGUNTA_QU = new RegExp(`^${INICIO}(?:${PALAVRA_QU})(?![\\p{L}])`, "iu");
/** Palavras que só abrem pergunta (não abrem oração comum, como "quando ele chegar, …"). */
const SO_PERGUNTA = /^(?:(?:e|mas|então|ora|afinal|ah|ei|aí|bom|enfim)[,\s]+)*(?:o\s+que|o\s+quê|quem|onde|aonde|donde|de\s+onde|pra\s+onde|para\s+onde|por\s*que|por\s*quê|pra\s+que|para\s+que|qual|quais|quanto|quanta|quantos|quantas|cadê|de\s+quem|com\s+quem|a\s+quem)(?![\p{L}])/iu;

/**
 * Pergunta de sim/não: termina com "?" (também "?!", "?…") e não é pergunta com "o que/quem/onde…".
 * Em frase longa a palavra interrogativa pode vir depois de uma introdução ("Depois de tudo isso, o que
 * você vai fazer?", "E aí, quem paga?"): vale o último trecho entre vírgulas. "Quando ele chegar, você
 * me avisa?" continua de sim/não: o "quando" abre uma oração comum, e a pergunta é "você me avisa?".
 */
export function ehPerguntaSimNao(frase: string): boolean {
  const t = frase.replace(/\*/g, "").trim();
  if (!/\?[!?…]*[\s"'”’»)\]]*$/u.test(t)) return false;
  const limpo = (x: string) => x.replace(/^[^\p{L}]+/u, "");
  const trechos = t.split(/[,;:—–]+/u).map(limpo).filter((x) => /\p{L}/u.test(x));
  if (!trechos.length) return true;
  if (PERGUNTA_QU.test(trechos[trechos.length - 1])) return false;
  if (SO_PERGUNTA.test(trechos[0])) return false;
  return true;
}

const VOGAIS = "aeiouɐɛɔæyʊɪWAIOYQ";
/** Deslocamento máximo do tom (semitons). O fim de afirmação do modelo vai a ~70 Hz ("che-GOU" cai de
 * 150 para 70 Hz); levar isso ao alto da pergunta pede ~17 semitons. */
const LIMITE_ST = 20;

/** Onde a subida começa (início da vogal tônica) e onde termina (fim da tônica; null se não houver sílaba depois). */
export function regiaoDaTonica(tokens: string[], inicio: number[]): { tA: number; tP: number | null; tAnterior: number | null } | null {
  let k = -1;
  for (let i = Math.min(tokens.length, inicio.length) - 1; i >= 0; i--) if (tokens[i] === "ˈ") { k = i; break; }
  if (k < 0) return null;
  // O som de cada símbolo sai um pouco antes do que as durações dizem: a vogal tônica soa já durante
  // o sinal de acento.
  const tA = inicio[k];
  let j = k + 1;
  while (j < tokens.length && (VOGAIS.includes(tokens[j]) || tokens[j] === "̃")) j++;
  let nucleos = 0;
  let antes = false;
  for (let i = j; i < tokens.length; i++) {
    const c = tokens[i];
    if (" .?!,;:…".includes(c)) break;
    const v = VOGAIS.includes(c);
    if (v && !antes) nucleos++;
    antes = v;
  }
  // vogal da sílaba anterior (na mesma frase): o som dela sai durante o símbolo antes dela
  let pv = k - 1;
  while (pv > 0 && !VOGAIS.includes(tokens[pv]) && !".?!,;:…".includes(tokens[pv])) pv--;
  const tAnterior = pv > 0 && VOGAIS.includes(tokens[pv]) ? inicio[pv - 1] : null;
  return { tA, tP: nucleos && j < inicio.length ? inicio[j] : null, tAnterior };
}

/** Tom (Hz) a cada `hop` amostras; 0 onde não há voz. Autocorrelação em 12 kHz, janelas de 40 ms, 50–450 Hz. */
export function alturas(x: Float32Array, sr: number, hop: number, clareza?: Float32Array): Float32Array {
  const d = new Float32Array(Math.floor(x.length / 2));
  for (let i = 0; i < d.length; i++) d[i] = 0.25 * (x[2 * i - 1] ?? 0) + 0.5 * x[2 * i] + 0.25 * (x[2 * i + 1] ?? 0);
  // piso de 50 Hz: no fim de frase longa a voz do modelo desce abaixo de 70 Hz (rouca)
  const sr2 = sr / 2, n = Math.round(0.04 * sr2), l0 = Math.floor(sr2 / 450), l1 = Math.ceil(sr2 / 50);
  const nq = Math.floor(x.length / hop) + 1;
  const f0 = new Float32Array(nq);
  let max = 0;
  for (let i = 0; i < d.length; i++) max = Math.max(max, Math.abs(d[i]));
  const piso = (max * Math.pow(10, -40 / 20)) ** 2 * n * 0.05;
  const c = new Float32Array(l1 + 2);
  for (let q = 0; q < nq; q++) {
    const a = Math.round((q * hop) / 2) - (n >> 1);
    if (a < 0 || a + n + l1 + 1 > d.length) continue;
    let m = 0;
    for (let k = a; k < a + n; k++) m += d[k];
    m /= n;
    let e0 = 0;
    for (let k = a; k < a + n; k++) e0 += (d[k] - m) ** 2;
    if (e0 < piso) continue;
    let melhor = 0, lm = 0;
    for (let L = l0; L <= l1 + 1; L++) {
      let ab = 0, bb = 0;
      for (let k = a; k < a + n; k++) {
        const u = d[k + L] - m;
        ab += (d[k] - m) * u;
        bb += u * u;
      }
      c[L] = ab / Math.sqrt(e0 * bb + 1e-12);
      if (L <= l1 && c[L] > melhor) { melhor = c[L]; lm = L; }
    }
    if (clareza && q < clareza.length) clareza[q] = melhor;
    if (melhor < 0.45 || lm <= l0) continue;
    // evita a oitava abaixo: um submúltiplo do período quase tão bom quanto ele vence
    for (const div of [3, 2]) {
      const Ls = Math.round(lm / div);
      if (Ls >= l0 && c[Ls] > 0.97 * melhor) { lm = Ls; break; }
    }
    // pico refinado (parábola)
    const y0 = c[lm - 1], y1 = c[lm], y2 = c[lm + 1];
    const den = y0 - 2 * y1 + y2;
    const des = den < 0 ? (0.5 * (y0 - y2)) / den : 0;
    f0[q] = sr2 / (lm + Math.max(-0.5, Math.min(0.5, des)));
  }
  // erro de oitava (dobro ou metade do tom): compara com a mediana dos vizinhos (±50 ms, depois ±125 ms) e traz para
  // a oitava mais perto dela. Medido contra o Praat: 4–5% dos quadros saíam uma oitava errados.
  for (const raio of [10, 25, 25]) {
    const st = Array.from(f0, (f) => (f > 0 ? 12 * Math.log2(f) : NaN));
    for (let q = 0; q < nq; q++) {
      if (!(f0[q] > 0)) continue;
      const viz: number[] = [];
      for (let k = Math.max(0, q - raio); k <= Math.min(nq - 1, q + raio); k++) if (k !== q && st[k] === st[k]) viz.push(st[k]);
      if (viz.length < 4) continue;
      viz.sort((a, b) => a - b);
      const md = viz[viz.length >> 1], dif = st[q] - md;
      if (dif > 9) f0[q] /= dif > 15 ? 3 : 2;
      else if (dif < -9) f0[q] *= dif < -15 ? 3 : 2;
    }
  }
  // lacunas de até 40 ms no meio da voz (fim de frase rouco): interpola
  for (let q = 1; q < nq; q++) {
    if (f0[q] || !f0[q - 1]) continue;
    let k = q;
    while (k < nq && !f0[k]) k++;
    if (k < nq && k - q <= 8) for (let i = q; i < k; i++) f0[i] = f0[q - 1] + ((f0[k] - f0[q - 1]) * (i - q + 1)) / (k - q + 1);
    q = k;
  }
  // mediana de 5 quadros onde há voz (tira saltos isolados)
  const r = Float32Array.from(f0);
  for (let q = 2; q < nq - 2; q++) {
    if (!f0[q]) continue;
    const v = [f0[q - 2], f0[q - 1], f0[q], f0[q + 1], f0[q + 2]].filter((z) => z > 0).sort((p, s) => p - s);
    r[q] = v[v.length >> 1];
  }
  return r;
}

/** Marcas de período (uma por ciclo da voz), alinhadas por correlação com o ciclo vizinho. */
export function marcasDePeriodo(x: Float32Array, sr: number, f0: Float32Array, hop: number): number[] {
  const marcas: number[] = [];
  const per = (t: number) => {
    const q = Math.min(f0.length - 1, Math.max(0, Math.round(t / hop)));
    return f0[q] > 0 ? sr / f0[q] : 0;
  };
  // trechos com voz
  let q = 0;
  while (q < f0.length) {
    if (!f0[q]) { q++; continue; }
    let fimQ = q;
    while (fimQ + 1 < f0.length && f0[fimQ + 1]) fimQ++;
    const a = q * hop, b = Math.min(x.length - 1, fimQ * hop + hop);
    // começa no maior pico do meio do trecho
    const meio = Math.round((a + b) / 2), T0 = per(meio) || sr / 150;
    let m0 = meio;
    for (let i = Math.max(0, meio - Math.round(T0 / 2)); i <= Math.min(x.length - 1, meio + Math.round(T0 / 2)); i++) if (x[i] > x[m0]) m0 = i;
    const run: number[] = [m0];
    for (const dir of [1, -1]) {
      let cur = m0;
      for (;;) {
        const T = per(cur);
        if (!T) break;
        const meia = Math.round(T / 2);
        let melhor = -Infinity, cand = -1;
        for (let dlt = Math.round(0.8 * T); dlt <= Math.round(1.2 * T); dlt++) {
          const c = cur + dir * dlt;
          if (c - meia < 0 || c + meia >= x.length) break;
          let s = 0;
          for (let k = -meia; k < meia; k++) s += x[cur + k] * x[c + k];
          if (s > melhor) { melhor = s; cand = c; }
        }
        if (cand < 0 || cand < a - T || cand > b + T) break;
        run.push(cand);
        cur = cand;
      }
    }
    run.sort((p, s) => p - s);
    marcas.push(...run);
    q = fimQ + 1;
  }
  return marcas;
}

/**
 * Refaz o tom a partir da amostra r0, sem mudar a duração. f0Saida(t) = tom desejado (Hz) na amostra t
 * (0 = sem voz ali). Cada ciclo do original (recortado na marca de período mais próxima) é colocado
 * no espaçamento do tom desejado. Como o espaçamento vem do alvo e não do original, até um trecho
 * rouco (fim de frase longa, ciclos irregulares a ~60 Hz) sai com tom definido. Depois de `reusoDesde`,
 * onde a voz é tão rouca que nem há marca, o ciclo bom mais próximo (até 50 ms) é reaproveitado. Com
 * `voz`, só os trechos com voz no original mudam (s, t, ch, f ficam intactos).
 */
export function mudarTom(x: Float32Array, sr: number, marcas: number[], f0Saida: (t: number) => number, r0: number, reusoDesde = Infinity, boa?: (i: number) => boolean, voz?: (t: number) => boolean): Float32Array {
  const y = Float32Array.from(x);
  if (marcas.length < 3) return y;
  const acc = new Float32Array(x.length), peso = new Float32Array(x.length);
  const maxPer = Math.round(sr / 45);
  const indice = (t: number) => {
    let lo = 0, hi = marcas.length - 1;
    while (hi - lo > 1) { const md = (lo + hi) >> 1; if (marcas[md] < t) lo = md; else hi = md; }
    return Math.abs(marcas[lo] - t) <= Math.abs(marcas[hi] - t) ? lo : hi;
  };
  const i0 = marcas.findIndex((m) => m >= r0);
  if (i0 < 0) return y;
  let t = marcas[i0];
  while (t < x.length) {
    const F = f0Saida(t);
    let i = indice(t);
    // da tônica em diante, ciclo rouco (pouco periódico) dá lugar ao ciclo claro mais próximo antes
    // dele (até 50 ms, ainda o mesmo som; mais longe o timbre muda): repetir ciclos irregulares, mesmo
    // no espaçamento certo, ainda soa rouco
    if (t >= reusoDesde && boa && !boa(i)) {
      let j = i;
      while (j > 0 && !boa(j) && marcas[i] - marcas[j - 1] < 0.05 * sr) j--;
      if (boa(j)) i = j;
    }
    const m = marcas[i];
    // trecho rouco sem marca por perto (fim de frase longa): a partir de `reusoDesde` reaproveita o
    // ciclo bom mais próximo (até 3 períodos longos de distância), como no PSOLA clássico
    const alcance = t >= reusoDesde ? 0.05 * sr + maxPer : maxPer;
    if (!F || Math.abs(m - t) > alcance) {
      // sem voz aqui: segue para a próxima marca com voz
      let j = i;
      while (j < marcas.length && (marcas[j] <= t || !f0Saida(marcas[j]))) j++;
      if (j >= marcas.length) break;
      t = marcas[j];
      continue;
    }
    // Recorte de dois períodos do tom novo. Com o período do original (mais longo) a subida grande
    // sobrepõe 4–6 recortes, e o menor desalinhamento entre eles cancela parte da onda: medido, 4×
    // mais quedas de volume, para o mesmo timbre
    // Descendo o tom, o recorte fica no máximo com dois períodos do original: com dois do tom novo
    // (mais longo) entram três ou mais pulsos da voz num recorte só, e o ouvido escuta outro tom
    // (medido: começo de "Isso é prudência?" com alvo de 79 Hz saía a 227–244 Hz, um chiado agudo)
    let perOrig = Infinity;
    if (i > 0 && i < marcas.length - 1) {
      const p = [marcas[i] - marcas[i - 1], marcas[i + 1] - marcas[i]].filter((v) => v > 0 && v <= maxPer);
      if (p.length) perOrig = Math.min(...p);
    }
    const Ta = Math.min(maxPer, Math.round(sr / F), perOrig);
    if (m - Ta >= 0 && m + Ta < x.length && t - Ta >= 0 && t + Ta < x.length) {
      for (let k = 0; k < 2 * Ta; k++) {
        const w = 0.5 - 0.5 * Math.cos((Math.PI * 2 * (k + 0.5)) / (2 * Ta));
        acc[t - Ta + k] += x[m - Ta + k] * w;
        peso[t - Ta + k] += w;
      }
    }
    // variação natural de ciclo a ciclo (jitter da voz): o passo acompanha a razão entre o período
    // deste ciclo no original e a média dos vizinhos (sem ela a voz fica lisa demais, "sintética")
    let razao = 1;
    if (i > 2 && i < marcas.length - 3) {
      const loc = marcas[i + 1] - marcas[i];
      const viz = [marcas[i - 1] - marcas[i - 2], marcas[i] - marcas[i - 1], loc, marcas[i + 2] - marcas[i + 1], marcas[i + 3] - marcas[i + 2]].sort((a, b) => a - b)[2];
      if (viz > 0 && loc <= maxPer) razao = Math.max(0.9, Math.min(1.1, loc / viz));
    }
    t = Math.round(t + (sr / F) * razao);
  }
  // onde houve sobreposição usa o resultado; transição de 5 ms com o original
  const tr = Math.round(0.005 * sr);
  const mascara = new Float32Array(x.length);
  for (let k = Math.max(0, r0); k < x.length; k++) mascara[k] = peso[k] > 0.3 && (!voz || voz(k)) ? 1 : 0;
  const suave = new Float32Array(x.length);
  let s = 0;
  for (let k = 0; k < x.length; k++) {
    s += mascara[k] - (k - tr >= 0 ? mascara[k - tr] : 0);
    suave[k] = s / tr;
  }
  for (let k = Math.max(0, r0 - tr); k < x.length; k++) {
    const g = suave[Math.min(x.length - 1, k + (tr >> 1))];
    if (g <= 0) continue;
    const o = peso[k] > 1e-3 ? acc[k] / peso[k] : x[k];
    y[k] = g * o + (1 - g) * x[k];
  }
  return y;
}

/** Quanto da descida ao longo da frase (declinação) é desfeita na pergunta de sim/não. */
const COMPENSA_DECLINACAO = 0.4;
/** O pico final da pergunta fica isto (semitons) acima do maior pico anterior da frase: o bastante
 * para soar pergunta. Mais que isso tira a voz da sua faixa (medido: com "mediana + 8" a pergunta curta
 * ia a 251 Hz, 84 Hz acima do teto da Santa em afirmações, e soava outra voz). */
const FOLGA_PICO = 3;
/** Sem pico anterior (pergunta de uma palavra: "Vem?"), o alto fica isto acima da mediana. */
const MINIMO_SOBRE_MEDIANA = 3;
/** O alto fica no máximo isto (semitons) acima do ponto mais agudo que a própria frase já tinha. */
const ACIMA_DO_TOPO = 3;
/** Antes da tônica, só os picos acima do alto − FOLGA_PICO são contidos (joelho suave de até 1 st). */
const JOELHO = 1;

/**
 * Pergunta de sim/não: refaz o tom da frase inteira. O modelo faz toda frase como afirmação: começa
 * agudo e vai descendo, e mesmo com o fim levantado o pico final fica abaixo do começo (medido: até
 * 7 semitons abaixo em frase longa), e o ouvido ainda escuta afirmação. Na pergunta de São Paulo e do
 * Rio o trecho antes da tônica fica mais nivelado e a subida final é o ponto mais agudo da frase.
 * 1) Desfaz 40% da descida antes da última tônica (reta ajustada ao tom, de onde a voz começa até a
 *    tônica) e contém só os picos que passariam do alto planejado (joelho suave). 2) Da tônica em
 *    diante o tom vai do ponto em que está até o alto, "na medida": 2 semitons acima do maior pico
 *    anterior (3 acima da mediana numa pergunta de uma palavra), sem passar de 2 semitons acima do
 *    ponto mais agudo da própria frase nem de mediana + `subida`. 3) Nas sílabas depois da tônica
 *    desce até a mediana (já na 1ª); oxítona ("chegou", "amanhã") chega ao alto aos 70% da sílaba e
 *    termina lá. Até 20 semitons para cima (8 para baixo antes da tônica); a duração não muda.
 */
export function entonarPergunta(x: Float32Array, sr: number, tokens: string[], inicio: number[], subida: number): Float32Array {
  if (!(subida > 0)) return x;
  const reg = regiaoDaTonica(tokens, inicio);
  if (!reg) return x;
  const hop = Math.round(sr / 200);
  const clareza = new Float32Array(Math.floor(x.length / hop) + 1);
  const f0 = alturas(x, sr, hop, clareza);
  const st = (f: number) => 12 * Math.log2(f / 100);
  const { tA } = reg;
  const qA = Math.round(tA / hop);
  // fim da voz: o do trecho com voz que vem da tônica. Pausas de até 100 ms (fechamento de consoante:
  // o "g" de "chegou", o "dj" de "verdade") continuam a palavra, se depois delas houver voz por pelo
  // menos 15 ms; um quadro solto de ruído no fim não conta.
  let q = qA;
  while (q < f0.length && !f0[q]) q++;
  let ultimo = q;
  while (q < f0.length) {
    let r = q;
    while (r < f0.length && f0[r]) r++;
    if (r - q >= 3 || q === ultimo) ultimo = r - 1;
    let g = r;
    while (g < f0.length && !f0[g]) g++;
    if (g >= f0.length || g - r > 20) break;
    q = g;
  }
  const tE = ultimo * hop;
  if (tE <= tA) return x;
  const oxitona = reg.tP === null || reg.tP >= tE;
  const tP = oxitona ? tA + 0.7 * (tE - tA) : reg.tP!;
  // oxítona: a subida já começa na sílaba de antes ("jan↗-TAR↗", "a-ma↗-NHÃ↗"), que em frase longa
  // ainda tem voz clara (a tônica final sai rouca e aceita pouca subida)
  const tR = oxitona && reg.tAnterior !== null ? Math.max(reg.tAnterior, tA - 0.25 * sr) : tA;
  // 1) declinação: reta (mínimos quadrados) do tom antes da tônica
  const antes: [number, number][] = [];
  for (let k = 0; k < qA; k++) if (f0[k] > 0) antes.push([k * hop, st(f0[k])]);
  let incl = 0;
  if (antes.length >= 10) {
    const mt = antes.reduce((a, [t]) => a + t, 0) / antes.length, ms = antes.reduce((a, [, v]) => a + v, 0) / antes.length;
    let num = 0, den = 0;
    for (const [t, v] of antes) { num += (t - mt) * (v - ms); den += (t - mt) ** 2; }
    incl = den > 0 ? num / den : 0; // semitons por amostra
  }
  const t0 = antes.length ? antes[0][0] : tA;
  const decl = (t: number) => (incl < 0 ? -COMPENSA_DECLINACAO * incl * (Math.min(t, tA) - t0) : 0);
  // tom já compensado antes da tônica: mediana e maior pico (percentil 95, sem saltos isolados)
  const comp = antes.map(([t, v]) => v + decl(t)).sort((a, b) => a - b);
  const todos = Array.from(f0).filter((f) => f > 0).map(st).sort((a, b) => a - b);
  if (todos.length < 10) return x;
  const M = comp.length >= 10 ? comp[comp.length >> 1] : todos[todos.length >> 1];
  const picoComp = comp.length >= 10 ? comp[Math.floor(0.95 * (comp.length - 1))] : -Infinity;
  // alto da pergunta "na medida": 2 st acima do maior pico de antes (ou 3 st acima da mediana), sem
  // passar de 3 st acima do ponto mais agudo da própria frase, nem de mediana + `subida` (o controle)
  // ponto mais agudo da frase: no original ou no corpo já compensado (a compensação eleva o corpo)
  const topo = Math.max(todos[Math.floor(0.95 * (todos.length - 1))], picoComp);
  const precisa = Math.max(M + MINIMO_SOBRE_MEDIANA, picoComp + FOLGA_PICO);
  const altoPlanejado = Math.min(precisa, M + subida, topo + ACIMA_DO_TOPO);
  const teto = altoPlanejado - FOLGA_PICO;
  // antes da tônica: tom compensado; só o que passa do teto é contido (joelho suave acima dele); o
  // resto da faixa da persona fica como está
  const limitar = (v: number) => (v <= teto ? v : teto + JOELHO * (1 - Math.exp(-(v - teto) / JOELHO)));
  const antesAlvo = (v: number, t: number) => limitar(v + decl(t));
  const picoAntes = limitar(picoComp);
  const qR = Math.round(tR / hop);
  const ini0 = Array.from(f0.subarray(Math.max(0, qR - 2), qR + 7)).filter((f) => f > 0).map(st).sort((a, b) => a - b);
  const ini = Math.max((ini0.length ? ini0[ini0.length >> 1] : M) + decl(tR), M - 2);
  const alto = Math.max(altoPlanejado, picoAntes + FOLGA_PICO), baixo = M;
  // depois da tônica a descida vem logo na 1ª sílaba ("MÚ↗-si↘-ca"): chega à mediana na metade do trecho
  const meio = tP + (tE - tP) / 2;
  const alvo = (t: number) =>
    t <= tP ? ini + ((alto - ini) * (t - tR)) / Math.max(1, tP - tR) : oxitona ? alto : t >= meio ? baixo : alto + ((baixo - alto) * (t - tP)) / Math.max(1, meio - tP);
  // deslocamento por quadro (só sobe), suavizado em 30 ms
  const d = new Float32Array(f0.length);
  for (let k = 0; k < f0.length; k++) {
    const t = k * hop;
    if (!f0[k]) continue;
    d[k] = t < tR ? Math.max(-8, Math.min(LIMITE_ST, antesAlvo(st(f0[k]), t) - st(f0[k]))) : Math.max(0, Math.min(LIMITE_ST, Math.max(alvo(Math.min(t, tE)), t < tA ? antesAlvo(st(f0[k]), t) : -Infinity) - st(f0[k])));
  }
  for (let k = 1; k < d.length; k++) if (!f0[k] && k * hop >= tA) d[k] = d[k - 1];
  // suaviza: ±50 ms antes da tônica (só a forma geral; um quadro medido errado não vira salto),
  // ±15 ms da tônica em diante (a subida tem de ser rápida)
  const ds = new Float32Array(d.length);
  for (let k = 0; k < d.length; k++) {
    const r = k < qA - 10 ? 10 : 3;
    let s = 0, c = 0;
    for (let j = k - r; j <= k + r; j++) if (j >= 0 && j < d.length && (f0[j] > 0 || j * hop >= tA)) { s += d[j]; c++; }
    ds[k] = c ? s / c : d[k];
  }
  const marcas = marcasDePeriodo(x, sr, f0, hop);
  // consoante surda (s, t, ch, f): trecho de 10 ms ou mais sem periodicidade e com o som nos agudos
  // (ruído); fica intacta. A voz rouca do fim de frase também é pouco periódica, mas tem o som nos
  // graves: essa continua sendo refeita (é ela que precisa subir).
  const agudo = (q: number) => {
    const a = q * hop - hop, b = Math.min(x.length, a + 2 * hop);
    let e = 0, d = 0;
    for (let k = Math.max(1, a); k < b; k++) { e += x[k] * x[k]; d += (x[k] - x[k - 1]) ** 2; }
    return e > 0 ? d / e : 0; // ~0,1 numa vogal, > 0,6 num s/ch/f
  };
  // antes da tônica basta não ter periodicidade; da tônica em diante tem de ser também ruído agudo
  const semVoz = (q: number) => (clareza[q] ?? 0) < 0.45 && (q < qA || agudo(q) >= 0.5);
  const surda = new Uint8Array(f0.length);
  for (let k = 0; k < f0.length; ) {
    if (!semVoz(k)) { k++; continue; }
    let j = k;
    while (j < f0.length && semVoz(j)) j++;
    if (j - k >= 2) for (let m = k; m < j; m++) surda[m] = 1;
    k = j;
  }
  const hz = (v: number) => 100 * Math.pow(2, v / 12);
  const fimVoz = tE + 0.02 * sr;
  const r0 = Math.max(0, Math.round(t0 - 0.02 * sr));
  return mudarTom(x, sr, marcas, (t) => {
    if (t > fimVoz) return 0;
    const k = Math.min(ds.length - 1, Math.max(0, Math.round(t / hop)));
    // com tom medido: o medido mais o deslocamento; num buraco da medição depois da tônica (voz rouca): o próprio alvo
    return f0[k] > 0 ? f0[k] * Math.pow(2, ds[k] / 12) : t >= tA && t <= tE ? hz(alvo(t)) : 0;
  }, r0, tA, (i) => (clareza[Math.min(clareza.length - 1, Math.round(marcas[i] / hop))] ?? 0) >= 0.7, (t) => !surda[Math.min(surda.length - 1, Math.max(0, Math.round(t / hop)))]);
}

/** Maior deslocamento de tom (semitons) ao levar o contorno da frase sozinha para a frase com contexto. */
const LIMITE_TRANSFERENCIA = 8;
/** Da última tônica em diante, clareza (autocorrelação) abaixo da qual a voz deixa de ser refeita no
 * novo tom (dali até o fim do trecho com voz: é a voz rouca do fim). */
const LIMIAR_CLARA = 0.55;
/** Quadros (5 ms) para o deslocamento ir de zero ao valor cheio na borda de um trecho que é refeito. */
const RAMPA_TRANSFERENCIA = 8;
/** Quadros (5 ms) para a cópia de tom sair antes da última palavra forte de uma afirmação. */
const RAMPA_FIM_AFIRMACAO = 12;
/** Quanto a cópia de tom pode subir o tom da frase gerada com contexto (semitons). */
const SUBIDA_MAX_COPIA = 2;
/** Clareza mínima do tom da frase sozinha para ele servir de referência (abaixo, o medido é incerto). */
const CLAREZA_FONTE = 0.45;

/**
 * Peso (0–1) do deslocamento da cópia de tom em cada quadro refeito. Antes de cada trecho da tônica
 * em diante que não é refeito (quadro `qA` em diante), o deslocamento vai a zero aos poucos em
 * RAMPA_TRANSFERENCIA quadros, e volta aos poucos depois dele: sem degrau entre o tom refeito e o
 * original. A rampa pode começar antes da tônica: a vogal tônica soa já durante o sinal de acento, e
 * com a rampa só dali em diante ela era espremida em 2–3 quadros ("técnica": 158 → 126 Hz em 10 ms
 * na mesma vogal). Os trechos não refeitos antes da tônica (consoantes) não pedem rampa.
 */
export function pesoDaCopia(n: number, qA: number, refaz: (k: number) => boolean, antesDaTonica = true): Float32Array {
  const peso = new Float32Array(n).fill(1);
  if (!antesDaTonica) {
    // rampa só da tônica em diante (o que a pergunta usa: a subida dela refaz a tônica logo depois)
    for (let k = n - 1, dist = 0; k >= qA; k--) { dist = refaz(k) ? dist + 1 : 0; peso[k] = Math.min(1, dist / RAMPA_TRANSFERENCIA); }
    for (let k = 0, dist = 0; k < n; k++) { dist = refaz(k) ? dist + 1 : 0; if (k >= qA) peso[k] = Math.min(peso[k], dist / RAMPA_TRANSFERENCIA); }
    return peso;
  }
  const borda = (k: number) => k >= qA && !refaz(k);
  for (let k = n - 1, dist = 0; k >= 0; k--) {
    dist = refaz(k) ? dist + 1 : borda(k) ? 0 : dist;
    if (refaz(k)) peso[k] = Math.min(1, dist / RAMPA_TRANSFERENCIA);
  }
  for (let k = 0, dist = 0; k < n; k++) {
    dist = refaz(k) ? dist + 1 : borda(k) ? 0 : dist;
    if (refaz(k)) peso[k] = Math.min(peso[k], dist / RAMPA_TRANSFERENCIA);
  }
  return peso;
}

/**
 * Leva o contorno de tom de `fonte` (a frase gerada sozinha) para `x` (a mesma frase gerada depois do
 * contexto), som a som: o tempo de cada som de `x` é levado ao mesmo ponto do mesmo som em `fonte`
 * (pelas durações do modelo). Só a diferença suavizada (±25 ms) é aplicada sobre o tom de `x`, então a
 * variação natural de ciclo a ciclo continua a de `x`. Consoantes surdas ficam intactas.
 * Medido (8 afirmações e negações curtas e médias): deslocamento mediano 1,7 semitom (90% abaixo de 4).
 */
export function transferirTom(x: Float32Array, sr: number, inicioX: number[], fonte: Float32Array, inicioF: number[], tokens: string[] = [], pergunta = false): Float32Array {
  const n = Math.min(inicioX.length, inicioF.length);
  if (n < 2) return x;
  const hop = Math.round(sr / 200);
  const clareza = new Float32Array(Math.floor(x.length / hop) + 1);
  const fx = alturas(x, sr, hop, clareza);
  const clarezaF = new Float32Array(Math.floor(fonte.length / hop) + 1);
  const ff = alturas(fonte, sr, hop, clarezaF);
  const st = (f: number) => 12 * Math.log2(f / 100);
  let i = 0;
  const mapa = (t: number) => {
    if (t < inicioX[0]) return (inicioF[0] * t) / Math.max(1, inicioX[0]);
    while (i + 1 < n && inicioX[i + 1] <= t) i++;
    while (i > 0 && inicioX[i] > t) i--;
    const a = inicioX[i], b = i + 1 < n ? inicioX[i + 1] : x.length;
    const a2 = inicioF[i], b2 = i + 1 < n ? inicioF[i + 1] : fonte.length;
    return a2 + ((t - a) / Math.max(1, b - a)) * (b2 - a2);
  };
  const d = new Float32Array(fx.length);
  const tem = new Uint8Array(fx.length);
  for (let k = 0; k < fx.length; k++) {
    if (!fx[k]) continue;
    const m = Math.min(ff.length - 1, Math.max(0, Math.round(mapa(k * hop) / hop)));
    const g = (clarezaF[m] ?? 0) >= CLAREZA_FONTE ? ff[m] : 0;
    if (g > 0) { d[k] = Math.max(-LIMITE_TRANSFERENCIA, Math.min(LIMITE_TRANSFERENCIA, st(g) - st(fx[k]))); tem[k] = 1; }
  }
  const com = [...tem.keys()].filter((k) => tem[k]);
  if (com.length < 3) return x;
  // quadros com voz em x mas sem tom na fonte: interpola entre os vizinhos que têm
  for (let k = 0, p = 0; k < d.length; k++) {
    if (tem[k]) continue;
    while (p + 1 < com.length && com[p + 1] < k) p++;
    const a = com[p], b = com[Math.min(com.length - 1, p + 1)];
    d[k] = k <= a ? d[a] : k >= b ? d[b] : d[a] + ((d[b] - d[a]) * (k - a)) / (b - a);
  }
  // mediana de 5 quadros (um quadro medido errado não puxa a média) e média de ±25 ms
  const dm = new Float32Array(d.length);
  for (let k = 0; k < d.length; k++) {
    const v = Array.from(d.subarray(Math.max(0, k - 2), Math.min(d.length, k + 3))).sort((a, b) => a - b);
    dm[k] = v[v.length >> 1];
  }
  const ds = new Float32Array(d.length);
  for (let k = 0; k < d.length; k++) {
    let s = 0, c = 0;
    for (let j = Math.max(0, k - 5); j <= Math.min(d.length - 1, k + 5); j++) { s += dm[j]; c++; }
    ds[k] = s / c;
  }
  // a cópia sobe no máximo SUBIDA_MAX_COPIA semitons: a frase sozinha levantava a sílaba forte do meio
  // ("é preciso dominar o medo": "NAR" 117 → 147 Hz, um degrau de 4 semitons sobre o "mi")
  for (let k = 0; k < ds.length; k++) ds[k] = Math.min(ds[k], SUBIDA_MAX_COPIA);
  // Consoantes surdas (sem periodicidade) ficam como estão. Da última tônica em diante, também a voz
  // rouca do fim (ciclos irregulares, onde o tom medido salta de oitava), para a descida final de x
  // continuar: o primeiro quadro pouco claro desliga a cópia até o fim do trecho com voz. Antes era
  // quadro a quadro com limiar 0,7, e a clareza do "ên" nasal oscila em torno dele: a mesma vogal
  // ligava e desligava, com 2,5 semitons de degrau em cada borda ("prudência": 138 → 104 Hz em 5 ms).
  const reg = tokens.length ? regiaoDaTonica(tokens, inicioX) : null;
  const qA = reg ? Math.round(reg.tA / hop) : fx.length;
  const clara = (k: number) => (clareza[k] ?? 0) >= (k >= qA ? LIMIAR_CLARA : 0.45);
  const desligou = new Uint8Array(fx.length);
  for (let k = qA, off = 0; k < fx.length; k++) {
    if (!fx[k]) { off = 0; continue; }
    if (!clara(k)) off = 1;
    desligou[k] = off;
  }
  const refaz = (k: number) => fx[k] > 0 && clara(k) && !desligou[k];
  // rampa antes e depois de cada trecho que não é refeito (ver pesoDaCopia)
  const peso = pesoDaCopia(fx.length, qA, refaz, !pergunta);
  // Afirmação: a última palavra forte fica com o tom da frase gerada com contexto. A frase sozinha subia
  // na última sílaba forte e despencava nela mesma ("É preciso a-GIR": 97 → 134 → 85 Hz; "sozinho.",
  // "prudência."); numa afirmação do Brasil ela fica baixa ou descendo, como na versão com contexto
  // (97 → 92). A cópia para num quadro sem voz entre 3 sons antes do acento e o acento (a vogal tônica
  // soa já antes do sinal de acento); sem ele, no som antes do acento. Até lá o deslocamento vai a zero
  // aos poucos (RAMPA_FIM_AFIRMACAO).
  let qFim = fx.length;
  if (!pergunta) {
    const kA = tokens.lastIndexOf("ˈ");
    if (kA > 0) {
      qFim = Math.round(inicioX[kA - 1] / hop);
      const a = Math.round(inicioX[Math.max(0, kA - 3)] / hop), b = Math.min(fx.length - 1, Math.round(inicioX[kA] / hop));
      for (let k = b; k >= a; k--) if (!fx[k]) { qFim = k; break; }
      for (let k = 0; k < fx.length; k++) peso[k] = Math.min(peso[k], Math.max(0, Math.min(1, (qFim - k) / RAMPA_FIM_AFIRMACAO)));
    }
  }
  const copia = (k: number) => refaz(k) && k < qFim;
  const marcas = marcasDePeriodo(x, sr, fx, hop);
  const q = (t: number) => Math.min(fx.length - 1, Math.max(0, Math.round(t / hop)));
  return mudarTom(x, sr, marcas, (t) => (copia(q(t)) ? fx[q(t)] * Math.pow(2, (ds[q(t)] * peso[q(t)]) / 12) : 0), 0, Infinity, undefined, (t) => copia(q(t)));
}

/**
 * Tom do fim que se ouve, em semitons em relação à mediana de tom da frase: mediana dos últimos 30 ms
 * de voz clara (clareza ≥ 0,6; a voz rouca e o sussurro do fim não contam, porque quase não se ouve o
 * tom deles). null se a frase tem pouca voz.
 */
export function fimAudivel(x: Float32Array, sr: number): number | null {
  const hop = Math.round(sr / 200);
  const clareza = new Float32Array(Math.floor(x.length / hop) + 1);
  const f0 = alturas(x, sr, hop, clareza);
  const st = (f: number) => 12 * Math.log2(f / 100);
  const com: number[] = [], claros: number[] = [];
  for (let k = 0; k < f0.length; k++) if (f0[k] > 0) { com.push(st(f0[k])); if ((clareza[k] ?? 0) >= 0.6) claros.push(st(f0[k])); }
  if (com.length < 20 || claros.length < 6) return null;
  const med = (v: number[]) => [...v].sort((a, b) => a - b)[Math.floor(v.length / 2)];
  return med(claros.slice(-6)) - med(com);
}
