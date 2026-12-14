// Ajuste de timbre: desloca o tom e as formantes (a "cor" da voz) juntos, em semitons,
// sem mudar a duração da fala. É o efeito de uma voz de pessoa "maior" (grave) ou "menor" (aguda).
//
// Como funciona:
//   1. WSOLA estica (ou encurta) o áudio no tempo pelo fator r, sem mudar o tom;
//   2. a reamostragem lê esse áudio r vezes mais rápido, o que volta à duração original
//      e multiplica todas as frequências (tom e formantes) por r.
// Funciona com qualquer motor (Kokoro, Piper), porque age sobre o áudio pronto.

export interface FaixaTimbre {
  id: string;
  nome: string;
  semitons: number;
}

/** A escala sugerida na interface. Os valores intermediários continuam disponíveis no controle. */
export const ESCALA_TIMBRE: FaixaTimbre[] = [
  { id: "muito-grave", nome: "Muito grave", semitons: -5 },
  { id: "grave", nome: "Grave", semitons: -2.5 },
  { id: "natural", nome: "Natural", semitons: 0 },
  { id: "agudo", nome: "Agudo", semitons: 2.5 },
  { id: "muito-agudo", nome: "Muito agudo", semitons: 5 },
];

export const TIMBRE_MIN = -6;
export const TIMBRE_MAX = 6;

/** Nome da faixa da escala mais próxima de um valor em semitons. */
export function faixaTimbre(st: number): FaixaTimbre {
  return ESCALA_TIMBRE.reduce((m, f) => (Math.abs(f.semitons - st) < Math.abs(m.semitons - st) ? f : m));
}

// ------------------------------------------------------------------ WSOLA

function hann(n: number): Float32Array {
  const w = new Float32Array(n);
  for (let i = 0; i < n; i++) w[i] = 0.5 - 0.5 * Math.cos((2 * Math.PI * i) / n);
  return w;
}

/**
 * Muda a duração por um fator `alfa` (2 = o dobro) mantendo o tom (Waveform Similarity Overlap-Add).
 * Quadros de 30 ms com 50% de sobreposição; cada quadro é procurado (±12 ms) onde a forma de onda
 * melhor continua o quadro anterior, o que evita os "chiados" de fase.
 */
export function wsola(x: Float32Array, sr: number, alfa: number): Float32Array {
  const N = 2 * Math.round((0.03 * sr) / 2);
  const Hs = N / 2;
  const Ha = Hs / alfa;
  const tol = Math.round(0.012 * sr);
  const w = hann(N);
  const saidaLen = Math.round(x.length * alfa);
  const out = new Float32Array(saidaLen + N);
  const soma = new Float32Array(saidaLen + N);
  const passoCorr = 2; // correlação com metade das amostras: mesma escolha, metade do custo

  let delta = 0;
  for (let k = 0; ; k++) {
    const posOut = k * Hs;
    const posIn = Math.round(k * Ha) + delta;
    if (posOut >= saidaLen || posIn + N > x.length) break;
    for (let i = 0; i < N; i++) {
      out[posOut + i] += x[posIn + i] * w[i];
      soma[posOut + i] += w[i];
    }
    // continuação natural do quadro que acabou de entrar
    const natural = posIn + Hs;
    const ideal = Math.round((k + 1) * Ha);
    let melhor = 0;
    let melhorCorr = -Infinity;
    if (natural + N <= x.length) {
      for (let d = -tol; d <= tol; d++) {
        const p = ideal + d;
        if (p < 0 || p + N > x.length) continue;
        let c = 0;
        for (let i = 0; i < N; i += passoCorr) c += x[natural + i] * x[p + i];
        if (c > melhorCorr) {
          melhorCorr = c;
          melhor = d;
        }
      }
    }
    delta = melhor;
  }
  const y = new Float32Array(saidaLen);
  for (let i = 0; i < saidaLen; i++) y[i] = soma[i] > 1e-3 ? out[i] / soma[i] : 0;
  return y;
}

// ------------------------------------------------------------------ reamostragem

/** Passa-baixas Butterworth de 2ª ordem aplicado duas vezes (ida e volta, sem atraso de fase). */
function passaBaixas(x: Float32Array, sr: number, corte: number): Float32Array {
  const w0 = (2 * Math.PI * Math.min(corte, sr * 0.49)) / sr;
  const alfa = Math.sin(w0) / Math.SQRT2;
  const cos = Math.cos(w0);
  const a0 = 1 + alfa;
  const b0 = (1 - cos) / 2 / a0, b1 = (1 - cos) / a0, b2 = b0;
  const a1 = (-2 * cos) / a0, a2 = (1 - alfa) / a0;
  const passada = (v: Float32Array) => {
    const y = new Float32Array(v.length);
    let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
    for (let i = 0; i < v.length; i++) {
      const s = b0 * v[i] + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2;
      x2 = x1; x1 = v[i]; y2 = y1; y1 = s; y[i] = s;
    }
    return y;
  };
  const ida = passada(x);
  ida.reverse();
  const volta = passada(ida);
  volta.reverse();
  return volta;
}

/** Lê o sinal `fator` vezes mais rápido (interpolação cúbica), gerando `tamanho` amostras. */
function reamostrar(x: Float32Array, fator: number, tamanho: number): Float32Array {
  const y = new Float32Array(tamanho);
  const at = (i: number) => x[Math.min(x.length - 1, Math.max(0, i))];
  for (let n = 0; n < tamanho; n++) {
    const p = n * fator;
    const i = Math.floor(p);
    const t = p - i;
    const p0 = at(i - 1), p1 = at(i), p2 = at(i + 1), p3 = at(i + 2);
    // Catmull-Rom
    y[n] = p1 + 0.5 * t * (p2 - p0 + t * (2 * p0 - 5 * p1 + 4 * p2 - p3 + t * (3 * (p1 - p2) + p3 - p0)));
  }
  return y;
}

// ------------------------------------------------------------------ ajuste completo

/** Desloca o timbre em `semitons` (negativo = mais grave), mantendo a duração. */
export function ajustarTimbre(x: Float32Array, sr: number, semitons: number): Float32Array {
  const st = Math.max(TIMBRE_MIN, Math.min(TIMBRE_MAX, semitons));
  if (Math.abs(st) < 0.05 || x.length < sr * 0.05) return x;
  const r = Math.pow(2, st / 12);
  let esticado = wsola(x, sr, r);
  // Subindo o timbre, frequências altas passariam do limite (Nyquist) e virariam ruído: corta antes.
  if (r > 1) esticado = passaBaixas(esticado, sr, (0.46 * sr) / r);
  return reamostrar(esticado, r, x.length);
}
