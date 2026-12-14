// Utilidades de áudio do laboratório: volume, aparar silêncio, WAV e medições.

export const db = (g: number) => Math.pow(10, g / 20);

export function rms(x: Float32Array): number {
  let s = 0;
  for (let i = 0; i < x.length; i++) s += x[i] * x[i];
  return Math.sqrt(s / Math.max(x.length, 1));
}

export const silencio = (ms: number, sr: number) => new Float32Array(Math.max(0, Math.round((sr * ms) / 1000)));

/**
 * Corta o silêncio das pontas sem comer o fim das palavras.
 * O limiar é relativo ao trecho mais forte da frase (−45 dB): as vogais finais átonas e o "s" final,
 * que saem bem mais fracos que o resto, ficam. Depois do último som sobra uma margem, e o fade
 * acontece dentro dessa margem (no silêncio), não em cima da fala.
 */
export function aparar(x: Float32Array, sr: number): Float32Array {
  const janela = Math.round(sr / 100);
  let max = 0;
  for (let i = 0; i + janela <= x.length; i += janela) max = Math.max(max, rms(x.subarray(i, i + janela)));
  const lim = Math.max(max * db(-45), 1e-4);
  let i = 0;
  let j = x.length;
  while (i < j - janela && rms(x.subarray(i, i + janela)) < lim) i += janela;
  while (j > i + janela && rms(x.subarray(j - janela, j)) < lim) j -= janela;
  const antes = Math.round(sr * 0.02), depois = Math.round(sr * 0.06);
  const ini = Math.max(0, i - antes), fim = Math.min(x.length, j + depois);
  const y = x.slice(ini, fim);
  const fIni = Math.min(i - ini, Math.floor(y.length / 4));
  const fFim = Math.min(fim - j, Math.floor(y.length / 4));
  for (let t = 0; t < fIni; t++) y[t] *= t / fIni;
  for (let t = 0; t < fFim; t++) y[y.length - 1 - t] *= t / fFim;
  return y;
}

/**
 * Reforça o fim da frase. O modelo costuma sussurrar a última vogal átona ("vento", "noite", "medo"),
 * o que soa como a vogal engolida do português de Portugal. Aqui os últimos ~200 ms de fala ganham
 * volume (rampa de 80 ms, sem degrau), e a margem de silêncio depois deles acompanha o mesmo ganho.
 */
export function reforcarFinal(x: Float32Array, sr: number, ganhoDb: number): Float32Array {
  if (ganhoDb <= 0.05 || x.length < sr / 10) return x;
  const janela = Math.round(sr / 100);
  let max = 0;
  for (let i = 0; i + janela <= x.length; i += janela) max = Math.max(max, rms(x.subarray(i, i + janela)));
  const lim = max * db(-45);
  let fim = x.length;
  while (fim > janela && rms(x.subarray(fim - janela, fim)) < lim) fim -= janela;
  const ini = Math.max(0, fim - Math.round(sr * 0.2)), rampa = Math.round(sr * 0.08);
  // Só a parte grave (até ~2,5 kHz, onde está a vogal) ganha volume. O sopro agudo do fim
  // ("mudou" virava "mudoush") fica como está.
  // filtro nos dois sentidos (sem atraso de fase): a parte grave soma em fase com o original
  const pb = passaBaixas(2500, sr);
  const graves = filtrar(filtrar(x, pb).reverse(), pb).reverse();
  const g = db(ganhoDb) - 1;
  const y = x.slice();
  for (let i = ini; i < y.length; i++) y[i] += g * Math.min(1, (i - ini) / rampa) * graves[i];
  return y;
}

function passaBaixas(fc: number, sr: number): Coef {
  const w = (2 * Math.PI * fc) / sr, c = Math.cos(w), al = Math.sin(w) / (2 * Math.SQRT1_2), a0 = 1 + al;
  return { b: [(1 - c) / 2 / a0, (1 - c) / a0, (1 - c) / 2 / a0], a: [(-2 * c) / a0, (1 - al) / a0] };
}

/** Normaliza a fala para -20 dBFS (só trechos com voz) e aplica o ganho pedido. */
export function volume(x: Float32Array, sr: number, ganhoDb: number, soprado = false): Float32Array {
  const bloco = Math.round(sr / 50);
  let soma = 0;
  let n = 0;
  for (let i = 0; i + bloco <= x.length; i += bloco) {
    const r = rms(x.subarray(i, i + bloco));
    if (r > 0.02) {
      soma += r * r;
      n++;
    }
  }
  const atual = n ? Math.sqrt(soma / n) : rms(x);
  const g = (db(-20) / Math.max(atual, 1e-4)) * db(ganhoDb);
  const y = new Float32Array(x.length);
  for (let i = 0; i < x.length; i++) y[i] = x[i] * g;
  if (soprado) {
    // "sussurro": passa-altas simples, tira o corpo da voz
    let ant = 0;
    let antY = 0;
    for (let i = 0; i < y.length; i++) {
      const v = y[i];
      antY = 0.94 * (antY + v - ant);
      ant = v;
      y[i] = antY * 1.4;
    }
  }
  return y;
}

/** Limitador suave + normalização de pico em -1 dBFS. */
export function finalizar(x: Float32Array): Float32Array {
  const k = Math.tanh(1.4);
  let pico = 0;
  const y = new Float32Array(x.length);
  for (let i = 0; i < x.length; i++) {
    y[i] = Math.tanh(x[i] * 1.4) / k;
    pico = Math.max(pico, Math.abs(y[i]));
  }
  const g = db(-1) / Math.max(pico, 1e-4);
  for (let i = 0; i < y.length; i++) y[i] *= g;
  return y;
}

/**
 * Ganho fixo com limitador suave (só age acima de 70% da escala). Usado quando o áudio sai em partes
 * e não dá para normalizar pelo pico do arquivo inteiro: todas as partes recebem o mesmo tratamento.
 */
export function limitarFixo(x: Float32Array, ganhoDb: number): Float32Array {
  const g = db(ganhoDb), joelho = 0.7, teto = db(-1);
  const y = new Float32Array(x.length);
  for (let i = 0; i < x.length; i++) {
    const v = x[i] * g, a = Math.abs(v);
    y[i] = a <= joelho ? v : Math.sign(v) * (joelho + (teto - joelho) * Math.tanh((a - joelho) / (teto - joelho)));
  }
  return y;
}

/**
 * Muda a duração sem mudar o tom (WSOLA): fator > 1 alonga, < 1 encurta. Usado nas vozes sem controle
 * de velocidade (Phonon). Janelas de 30 ms com 50% de sobreposição; cada janela é procurada até 8 ms
 * para os lados do ponto nominal, onde ela melhor continua a anterior (correlação), para os ciclos da
 * voz se encaixarem sem eco nem chiado.
 */
export function esticar(x: Float32Array, sr: number, fator: number): Float32Array {
  if (!(fator > 0) || Math.abs(fator - 1) < 0.005 || x.length === 0) return x.slice();
  const n = Math.max(64, Math.round(sr * 0.03) & ~1);
  const hs = n / 2; // passo na saída
  const ha = hs / fator; // passo na entrada
  const tol = Math.round(sr * 0.008);
  const janela = Float32Array.from({ length: n }, (_, i) => 0.5 - 0.5 * Math.cos((2 * Math.PI * i) / n));
  const saida = Math.round(x.length * fator);
  const y = new Float32Array(saida + n);
  const peso = new Float32Array(saida + n);
  const em = (i: number) => (i >= 0 && i < x.length ? x[i] : 0);
  let anterior = 0; // início, na entrada, da janela escolhida no passo anterior
  for (let k = 0; k * hs < saida; k++) {
    const nominal = Math.round(k * ha);
    let inicio = nominal;
    if (k > 0) {
      // continuação natural da janela anterior: o que vem hs amostras depois dela
      const alvo = anterior + hs;
      let melhor = -Infinity;
      for (let d = -tol; d <= tol; d++) {
        const c = nominal + d;
        if (c < 0) continue;
        let s = 0;
        for (let j = 0; j < hs; j += 2) s += em(alvo + j) * em(c + j);
        if (s > melhor) { melhor = s; inicio = c; }
      }
    }
    const o = k * hs;
    for (let j = 0; j < n; j++) {
      y[o + j] += em(inicio + j) * janela[j];
      peso[o + j] += janela[j];
    }
    anterior = inicio;
  }
  const out = new Float32Array(saida);
  for (let i = 0; i < saida; i++) out[i] = peso[i] > 1e-3 ? y[i] / peso[i] : 0;
  return out;
}

export function concatenar(partes: Float32Array[]): Float32Array {
  const out = new Float32Array(partes.reduce((n, p) => n + p.length, 0));
  let o = 0;
  for (const p of partes) {
    out.set(p, o);
    o += p.length;
  }
  return out;
}

export function wav(x: Float32Array, sr: number): Blob {
  const buf = new ArrayBuffer(44 + x.length * 2);
  const v = new DataView(buf);
  const txt = (o: number, s: string) => [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
  txt(0, "RIFF");
  v.setUint32(4, 36 + x.length * 2, true);
  txt(8, "WAVE");
  txt(12, "fmt ");
  v.setUint32(16, 16, true);
  v.setUint16(20, 1, true);
  v.setUint16(22, 1, true);
  v.setUint32(24, sr, true);
  v.setUint32(28, sr * 2, true);
  v.setUint16(32, 2, true);
  v.setUint16(34, 16, true);
  txt(36, "data");
  v.setUint32(40, x.length * 2, true);
  for (let i = 0; i < x.length; i++) v.setInt16(44 + i * 2, Math.max(-32768, Math.min(32767, Math.round(x[i] * 32767))), true);
  return new Blob([buf], { type: "audio/wav" });
}

// ------------------------------------------------------------------ medições

export interface Metricas {
  duracaoS: number;
  falaS: number;
  pausas: number;
  pausaMediaMs: number;
  tomMedioHz: number;
  variacaoTomSt: number; // faixa entre os percentis 10 e 90, em semitons
  volumeMinDb: number;
  volumeMaxDb: number;
  brilhoHz: number; // centroide espectral
}

/** Frequência fundamental por quadro (YIN simplificado), só em quadros com voz. */
export function f0(x: Float32Array, sr: number): number[] {
  // reduz para ~12 kHz para medir mais rápido
  const passo = Math.max(1, Math.round(sr / 12000));
  const s = sr / passo;
  const y = new Float32Array(Math.floor(x.length / passo));
  for (let i = 0; i < y.length; i++) y[i] = x[i * passo];
  const quadro = Math.round(s * 0.04);
  const hop = Math.round(s * 0.01);
  const minLag = Math.floor(s / 350);
  const maxLag = Math.floor(s / 60);
  const meio = Math.floor(quadro / 2);
  const out: number[] = [];
  const d = new Float32Array(maxLag + 1);
  for (let i = 0; i + quadro + maxLag < y.length; i += hop) {
    let e = 0;
    for (let t = 0; t < quadro; t++) e += y[i + t] * y[i + t];
    if (Math.sqrt(e / quadro) < 0.02) continue;
    let acum = 0;
    let achou = -1;
    for (let lag = 1; lag <= maxLag; lag++) {
      let soma = 0;
      for (let t = 0; t < meio; t++) {
        const dif = y[i + t] - y[i + t + lag];
        soma += dif * dif;
      }
      d[lag] = soma;
      acum += soma;
      const cmnd = (soma * lag) / Math.max(acum, 1e-9);
      if (lag >= minLag && cmnd < 0.15) {
        achou = lag;
        break;
      }
    }
    if (achou > 0) out.push(s / achou);
  }
  return out;
}

const percentil = (v: number[], p: number) => {
  if (!v.length) return 0;
  const o = [...v].sort((a, b) => a - b);
  return o[Math.min(o.length - 1, Math.floor((p / 100) * o.length))];
};

export function medir(x: Float32Array, sr: number): Metricas {
  // Trechos de fala separados por silêncios de pelo menos 120 ms
  const passo = Math.round(sr / 100);
  const blocos: [number, number][] = [];
  let ini = -1;
  let sil = 0;
  for (let i = 0; i + passo <= x.length; i += passo) {
    const voz = rms(x.subarray(i, i + passo)) > 0.015;
    if (voz) {
      if (ini < 0) ini = i;
      sil = 0;
    } else if (ini >= 0) {
      sil += passo;
      if (sil >= sr * 0.12) {
        blocos.push([ini, i - sil]);
        ini = -1;
        sil = 0;
      }
    }
  }
  if (ini >= 0) blocos.push([ini, x.length]);
  const pausas = blocos.slice(1).map(([s], k) => (s - blocos[k][1]) / sr);
  const niveis = blocos.map(([s, e]) => 20 * Math.log10(rms(x.subarray(s, e)) + 1e-9));
  const f = f0(x, sr);
  const med = percentil(f, 50) || 1;
  const st = f.map((v) => 12 * Math.log2(v / med));
  return {
    duracaoS: x.length / sr,
    falaS: blocos.reduce((n, [s, e]) => n + (e - s), 0) / sr,
    pausas: pausas.length,
    pausaMediaMs: pausas.length ? (1000 * pausas.reduce((a, b) => a + b, 0)) / pausas.length : 0,
    tomMedioHz: f.length ? med : 0,
    variacaoTomSt: f.length ? percentil(st, 90) - percentil(st, 10) : 0,
    volumeMinDb: niveis.length ? Math.min(...niveis) : -99,
    volumeMaxDb: niveis.length ? Math.max(...niveis) : -99,
    brilhoHz: centroide(x, sr),
  };
}

// ------------------------------------------------------------------ timbre (equalização)

type Coef = { b: [number, number, number]; a: [number, number] };

function pico(fc: number, ganhoDb: number, q: number, sr: number): Coef {
  const A = Math.pow(10, ganhoDb / 40), w = (2 * Math.PI * fc) / sr, al = Math.sin(w) / (2 * q), c = Math.cos(w);
  const a0 = 1 + al / A;
  return { b: [(1 + al * A) / a0, (-2 * c) / a0, (1 - al * A) / a0], a: [(-2 * c) / a0, (1 - al / A) / a0] };
}

function prateleiraAgudos(fc: number, ganhoDb: number, sr: number): Coef {
  const A = Math.pow(10, ganhoDb / 40), w = (2 * Math.PI * fc) / sr, c = Math.cos(w), s = 2 * Math.sqrt(A) * (Math.sin(w) / 2) * Math.SQRT2;
  const a0 = A + 1 - (A - 1) * c + s;
  return {
    b: [(A * (A + 1 + (A - 1) * c + s)) / a0, (-2 * A * (A - 1 + (A + 1) * c)) / a0, (A * (A + 1 + (A - 1) * c - s)) / a0],
    a: [(2 * (A - 1 - (A + 1) * c)) / a0, (A + 1 - (A - 1) * c - s) / a0],
  };
}

function passaAltasQ(fc: number, sr: number, q: number): Coef {
  const w = (2 * Math.PI * fc) / sr, al = Math.sin(w) / (2 * q), c = Math.cos(w), a0 = 1 + al;
  return { b: [(1 + c) / 2 / a0, -(1 + c) / a0, (1 + c) / 2 / a0], a: [(-2 * c) / a0, (1 - al) / a0] };
}

function passaBaixasQ(fc: number, sr: number, q: number): Coef {
  const w = (2 * Math.PI * fc) / sr, al = Math.sin(w) / (2 * q), c = Math.cos(w), a0 = 1 + al;
  return { b: [(1 - c) / 2 / a0, (1 - c) / a0, (1 - c) / 2 / a0], a: [(-2 * c) / a0, (1 - al) / a0] };
}

function filtrar(x: Float32Array, { b, a }: Coef): Float32Array {
  const y = new Float32Array(x.length);
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  for (let n = 0; n < x.length; n++) {
    const v = x[n];
    const o = b[0] * v + b[1] * x1 + b[2] * x2 - a[0] * y1 - a[1] * y2;
    x2 = x1; x1 = v; y2 = y1; y1 = o; y[n] = o;
  }
  return y;
}

/** nivel -1 = brilhante (mais presença nos agudos) … +1 = encorpado (menos agudos, mais corpo). */
export function timbre(x: Float32Array, sr: number, nivel: number): Float32Array {
  if (Math.abs(nivel) < 0.01) return x;
  if (nivel > 0) return filtrar(filtrar(x, prateleiraAgudos(2000, -9 * nivel, sr)), pico(260, 4 * nivel, 0.8, sr));
  const n = -nivel;
  return filtrar(filtrar(x, pico(3200, 6 * n, 0.8, sr)), pico(350, -3 * n, 1, sr));
}

// ------------------------------------------------------------------ nitidez do "s"

/**
 * O Kokoro faz o "s" com energia demais entre 2,2 e 4,5 kHz e pouca acima de 6 kHz: o som fica
 * entre "s" e "ch" ("pro-ché-ssu"). Aqui, só nos quadros de "s" (fricção aguda sem o pico grave
 * de 1,4–2,4 kHz que marca o "ch"), essa faixa média é reduzida e o agudo reforçado.
 * O "ch" e o "j" não são tocados. nivel 1 = −6 dB no médio e +4 dB no agudo.
 */
export function nitidezS(x: Float32Array, sr: number, nivel: number): Float32Array {
  if (nivel < 0.01 || x.length < 1024) return x;
  const n = 512, h = 128;
  const w = new Float64Array(n);
  for (let i = 0; i < n; i++) w[i] = 0.5 - 0.5 * Math.cos((2 * Math.PI * i) / n);
  const hz = (k: number) => (k * sr) / n;
  const interp = (f: number, xs: number[], ys: number[]) => {
    if (f <= xs[0] || f >= xs[xs.length - 1]) return 0;
    for (let i = 1; i < xs.length; i++) if (f < xs[i]) return ys[i - 1] + ((ys[i] - ys[i - 1]) * (f - xs[i - 1])) / (xs[i] - xs[i - 1]);
    return 0;
  };
  const curva = new Float64Array(n / 2 + 1);
  for (let k = 0; k <= n / 2; k++) {
    const f = hz(k);
    curva[k] = interp(f, [1800, 2200, 4500, 5200], [0, -6 * nivel, -6 * nivel, 0]) + interp(f, [5200, 6000, 9500, 11000], [0, 4 * nivel, 4 * nivel, 0]);
  }
  const quadros = Math.max(0, Math.floor((x.length - n) / h) + 1);
  const espectros: { re: Float64Array; im: Float64Array }[] = [];
  const peso = new Float64Array(quadros);
  const energias = new Float64Array(quadros);
  const soma = (p: Float64Array, a: number, b: number) => {
    let s = 0;
    for (let k = 0; k <= n / 2; k++) { const f = hz(k); if (f >= a && f < b) s += p[k]; }
    return s;
  };
  for (let q = 0; q < quadros; q++) {
    const re = new Float64Array(n), im = new Float64Array(n);
    for (let i = 0; i < n; i++) re[i] = x[q * h + i] * w[i];
    fft(re, im);
    espectros.push({ re, im });
    const p = new Float64Array(n / 2 + 1);
    let total = 0;
    for (let k = 0; k <= n / 2; k++) { p[k] = re[k] * re[k] + im[k] * im[k]; total += p[k]; }
    const fric = soma(p, 3000, 10000) > 3 * soma(p, 80, 1500) && total > 1e-7;
    peso[q] = fric && soma(p, 1400, 2400) < soma(p, 2500, 5000) * Math.pow(10, -11 / 10) ? 1 : 0;
    energias[q] = total;
  }
  // sopro fraco (fim de "mudou", respiração) não é "s": só quadros a menos de 28 dB do mais forte
  let maxE = 0;
  for (const e of energias) maxE = Math.max(maxE, e);
  for (let q = 0; q < quadros; q++) if (energias[q] < maxE * Math.pow(10, -28 / 10)) peso[q] = 0;
  // suaviza a decisão (sem liga-desliga brusco)
  const suave = peso.map((_, q) => ((peso[q - 1] ?? 0) + peso[q] + (peso[q + 1] ?? 0)) / 3);
  const y = new Float64Array(x.length + n), norm = new Float64Array(x.length + n);
  for (let q = 0; q < quadros; q++) {
    const { re, im } = espectros[q];
    if (suave[q] > 0) {
      for (let k = 0; k <= n / 2; k++) {
        const g = Math.pow(10, (curva[k] * suave[q]) / 20);
        re[k] *= g; im[k] *= g;
        if (k > 0 && k < n / 2) { re[n - k] *= g; im[n - k] *= g; }
      }
    }
    // inversa: conj(FFT(conj(X))) / n
    for (let k = 0; k < n; k++) im[k] = -im[k];
    fft(re, im);
    for (let i = 0; i < n; i++) {
      y[q * h + i] += (re[i] / n) * w[i];
      norm[q * h + i] += w[i] * w[i];
    }
  }
  const out = new Float32Array(x.length);
  for (let i = 0; i < x.length; i++) out[i] = norm[i] > 0.1 ? y[i] / norm[i] : x[i];
  return out;
}

/** FFT radix-2 in-place (re/im), tamanho potência de 2. */
function fft(re: Float64Array, im: Float64Array) {
  const n = re.length;
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) {
      [re[i], re[j]] = [re[j], re[i]];
      [im[i], im[j]] = [im[j], im[i]];
    }
  }
  for (let len = 2; len <= n; len <<= 1) {
    const ang = (-2 * Math.PI) / len;
    const wr = Math.cos(ang), wi = Math.sin(ang);
    for (let i = 0; i < n; i += len) {
      let cr = 1, ci = 0;
      for (let k = 0; k < len / 2; k++) {
        const ar = re[i + k], ai = im[i + k];
        const br = re[i + k + len / 2] * cr - im[i + k + len / 2] * ci;
        const bi = re[i + k + len / 2] * ci + im[i + k + len / 2] * cr;
        re[i + k] = ar + br; im[i + k] = ai + bi;
        re[i + k + len / 2] = ar - br; im[i + k + len / 2] = ai - bi;
        const t = cr * wr - ci * wi; ci = cr * wi + ci * wr; cr = t;
      }
    }
  }
}

/** Centroide espectral médio (Hz) dos trechos com voz: mais alto = som mais brilhante. */
export function centroide(x: Float32Array, sr: number): number {
  const N = 2048;
  const re = new Float64Array(N), im = new Float64Array(N);
  let somaF = 0, somaM = 0;
  for (let i = 0; i + N <= x.length; i += N / 2) {
    if (rms(x.subarray(i, i + N)) < 0.02) continue;
    for (let t = 0; t < N; t++) {
      re[t] = x[i + t] * (0.5 - 0.5 * Math.cos((2 * Math.PI * t) / (N - 1)));
      im[t] = 0;
    }
    fft(re, im);
    for (let k = 1; k < N / 2; k++) {
      const m = Math.hypot(re[k], im[k]);
      somaF += m * ((k * sr) / N);
      somaM += m;
    }
  }
  return somaM ? somaF / somaM : 0;
}

// ------------------------------------------------------------------ sopro do t

/**
 * Peso do corte conforme a vogal depois do t. Medido contra as vozes treinadas em português: "tu" +10 dB,
 * "to" +8, "tó" +5, "-to" do fim da palavra ([ʊ], "tanto") +3,4.
 */
export const VOGAIS_SOPRO: Record<string, number> = { u: 1, o: 0.8, "ɔ": 0.5, "ʊ": 0.35 };

/**
 * "tu", "to": a voz faz o começo da vogal com um chiado agudo ("too" do inglês), que soa como sopro.
 * Abaixa a faixa de 1,5 a 6 kHz de 25 ms antes do t até 50 ms depois do início da vogal.
 * tokens: sons que foram ao modelo; inicio: amostra em que cada um começa (tokens.length + 1 valores).
 */
export function suavizarSoproT(x: Float32Array, sr: number, tokens: string[], inicio: number[], ganhoDb: number): Float32Array {
  if (ganhoDb <= 0.05) return x;
  const g = new Float32Array(x.length);
  let algum = false;
  for (let k = 0; k < tokens.length; k++) {
    if (tokens[k] !== "t") continue;
    let j = k + 1;
    while (j < tokens.length && (tokens[j] === "ˈ" || tokens[j] === "ˌ")) j++;
    const peso = j < tokens.length ? VOGAIS_SOPRO[tokens[j]] : undefined;
    if (!peso) continue;
    const a = Math.max(0, inicio[k] - Math.round(0.025 * sr)), b = Math.min(x.length, inicio[j] + Math.round(0.05 * sr));
    const r = Math.min(Math.round(0.01 * sr), Math.floor((b - a) / 2));
    for (let i = a; i < b; i++) {
      const rampa = Math.min(1, (i - a) / r, (b - 1 - i) / r);
      g[i] = Math.max(g[i], peso * rampa);
    }
    algum = true;
  }
  if (!algum) return x;
  // faixa 1,5–6 kHz (Butterworth de 4ª ordem de cada lado), filtrada nos dois sentidos (sem atraso de fase)
  const secoes = [passaAltasQ(1500, sr, 0.5412), passaAltasQ(1500, sr, 1.3066), passaBaixasQ(6000, sr, 0.5412), passaBaixasQ(6000, sr, 1.3066)];
  let f = x;
  for (const c of secoes) f = filtrar(f, c);
  f = f.reverse();
  for (const c of secoes) f = filtrar(f, c);
  f = f.reverse();
  const corte = 1 - db(-ganhoDb);
  const y = x.slice();
  for (let i = 0; i < y.length; i++) if (g[i] > 0) y[i] -= corte * g[i] * f[i];
  return y;
}

/**
 * Chiado depois da última vogal da frase ("canetax", "vidax"). Quando o app alonga o fim ("aˑ.ˑ" depois
 * de t/d, ou o ponto final mais longo do fecho), o som da vogal sai adiantado, no tempo do som anterior
 * (o t de "ta"), e o tempo esticado da própria vogal fica só com sopro: 180–250 ms de chiado em torno de
 * 6 kHz, no nível da vogal.
 * `desde`: amostra em que começa o token da última vogal. A consoante antes dela (o t de "ta", o s de
 * "isso", o ch de "caixa") sai antes disso e fica de fora da busca.
 * Em quadros de 10 ms, faixa grave (< 1,5 kHz) e aguda (> 2,5 kHz): o chiado é o último trecho audível
 * (> −40 dB do pico) com mais energia aguda que grave. Só conta se tiver ≥ 40 ms, vier logo depois da
 * vogal (≥ 4 dos 8 quadros antes dele com a grave ≥ 4× a aguda, a menos de 35 dB do pico) e o que vem
 * depois dele for ≥ 6 dB mais fraco que essa vogal. Do começo do chiado (10 ms antes, rampa de 20 ms) até
 * o fim, o que está acima de 1,5 kHz cai `ganhoDb`. O sopro grave fica; nada antes do chiado muda e a
 * duração é a mesma (filtro nos dois sentidos, sem atraso de fase). Sem chiado, devolve o próprio `x`.
 */
export function tirarChiadoFinal(x: Float32Array, sr: number, desde: number, ganhoDb: number): Float32Array {
  if (ganhoDb <= 0.05) return x;
  const J = Math.round(sr / 100), n = Math.floor(x.length / J);
  const d = Math.floor(Math.max(0, desde) / J);
  if (n < 12 || d >= n) return x;
  const energia = (y: Float32Array, i: number, o = 0) => {
    let s = 0;
    for (let k = i * J - o, fim = k + J; k < fim; k++) s += y[k] * y[k];
    return s / J;
  };
  let mx = 0;
  for (let i = 0; i < n; i++) mx = Math.max(mx, energia(x, i));
  if (mx <= 0) return x;
  let fimS = n - 1;
  while (fimS > d && energia(x, fimS) <= mx * 10 ** -4.5) fimS--;
  // só o fim passa pelos filtros: a partir de 300 ms antes da última vogal
  const i0 = Math.max(0, d - 30), o = i0 * J, trecho = x.subarray(o);
  const nosDoisSentidos = (secoes: Coef[]) => {
    let f: Float32Array = trecho;
    for (const c of secoes) f = filtrar(f, c);
    f = f.slice().reverse();
    for (const c of secoes) f = filtrar(f, c);
    return f.reverse();
  };
  const grave = nosDoisSentidos([passaBaixasQ(1500, sr, Math.SQRT1_2)]);
  const agudo = nosDoisSentidos([passaAltasQ(2500, sr, 0.5412), passaAltasQ(2500, sr, 1.3066)]);
  const et = (i: number) => energia(x, i), el = (i: number) => energia(grave, i, o), eh = (i: number) => energia(agudo, i, o);
  const chiado = (i: number) => i >= d && eh(i) > el(i) && et(i) > mx * 1e-4;
  let b = fimS;
  while (b >= d && !chiado(b)) b--;
  if (b < d) return x;
  let a = b;
  while (a - 1 >= d && (chiado(a - 1) || chiado(a - 2))) a -= chiado(a - 1) ? 1 : 2;
  if (b - a + 1 < 4) return x;
  let vogal = 0, forte = 0;
  for (let i = Math.max(i0, a - 8); i < a; i++) {
    if (el(i) >= 4 * eh(i) && et(i) > mx * 10 ** -3.5) { vogal++; forte = Math.max(forte, et(i)); }
  }
  if (vogal < 4) return x;
  let depois = 0;
  for (let i = b + 1; i <= fimS; i++) depois = Math.max(depois, et(i));
  if (depois > forte * 10 ** -0.6) return x;
  const acima = nosDoisSentidos([passaAltasQ(1500, sr, 0.5412), passaAltasQ(1500, sr, 1.3066)]);
  const corte = 1 - db(-ganhoDb), ini = a * J - Math.round(0.01 * sr), rampa = Math.round(0.02 * sr);
  const y = x.slice();
  for (let s = Math.max(ini, o); s < y.length; s++) y[s] -= corte * Math.min(1, (s - ini) / rampa) * acima[s - o];
  return y;
}
