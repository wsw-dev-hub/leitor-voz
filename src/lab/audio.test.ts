import { describe, expect, it } from "vitest";
import { centroide, timbre } from "./audio";

const sr = 24000;
const tom = (hz: number, s = 1) => Float32Array.from({ length: sr * s }, (_, i) => 0.5 * Math.sin((2 * Math.PI * hz * i) / sr));
const mistura = () => {
  const a = tom(200), b = tom(4000);
  return a.map((v, i) => v + b[i]);
};

describe("brilho e timbre", () => {
  it("centroide de uma senoide fica na frequência dela", () => {
    expect(centroide(tom(1000), sr)).toBeGreaterThan(900);
    expect(centroide(tom(1000), sr)).toBeLessThan(1150);
  });
  it("encorpado escurece e brilhante clareia", () => {
    const base = centroide(mistura(), sr);
    expect(centroide(timbre(mistura(), sr, 1), sr)).toBeLessThan(base * 0.8);
    expect(centroide(timbre(mistura(), sr, -1), sr)).toBeGreaterThan(base * 1.05);
  });
});

describe("aparar", async () => {
  const { aparar } = await import("./audio");
  it("mantém o fim fraco da palavra e tira o silêncio", () => {
    const sr = 24000;
    const forte = Float32Array.from({ length: sr / 2 }, (_, i) => 0.5 * Math.sin((2 * Math.PI * 150 * i) / sr));
    const fraco = Float32Array.from({ length: sr / 10 }, (_, i) => 0.012 * Math.sin((2 * Math.PI * 150 * i) / sr)); // −32 dB
    const x = new Float32Array([...new Float32Array(sr / 5), ...forte, ...fraco, ...new Float32Array(sr / 2)]);
    const y = aparar(x, sr);
    expect(y.length).toBeGreaterThan(forte.length + fraco.length);
    expect(y.length).toBeLessThan(forte.length + fraco.length + 0.1 * sr);
    // o trecho fraco continua lá, sem fade em cima dele
    const meio = y.length - Math.round(0.06 * sr) - Math.round(0.05 * sr);
    expect(Math.abs(y[meio + 40])).toBeLessThan(0.013);
    expect(Math.max(...y.subarray(meio - 200, meio + 200).map(Math.abs))).toBeGreaterThan(0.01);
  });
});

describe("reforço do fim da frase", async () => {
  const { reforcarFinal, rms } = await import("./audio");
  it("não aumenta o sopro agudo do fim", () => {
    const sr = 24000;
    const x = Float32Array.from({ length: sr }, (_, i) => 0.3 * Math.sin((2 * Math.PI * 6000 * i) / sr));
    const y = reforcarFinal(x, sr, 6);
    expect(20 * Math.log10(rms(y.subarray(sr - 2400)) / rms(x.subarray(sr - 2400)))).toBeLessThan(0.5);
  });
  it("aumenta só o final e sem degrau", () => {
    const sr = 24000;
    const x = Float32Array.from({ length: sr }, (_, i) => 0.3 * Math.sin((2 * Math.PI * 150 * i) / sr));
    const y = reforcarFinal(x, sr, 6);
    expect(rms(y.subarray(0, sr / 2))).toBeCloseTo(rms(x.subarray(0, sr / 2)), 5);
    const fim = 20 * Math.log10(rms(y.subarray(sr - 2400)) / rms(x.subarray(sr - 2400)));
    expect(fim).toBeGreaterThan(5.5);
    // ganho amostra a amostra (onde o sinal não passa perto de zero) muda devagar
    let ant = 1, salto = 0;
    for (let i = 0; i < y.length; i++) {
      if (Math.abs(x[i]) < 0.1) continue;
      const g = y[i] / x[i];
      salto = Math.max(salto, Math.abs(g - ant));
      ant = g;
    }
    expect(salto).toBeLessThan(0.05);
  });
});

describe("nitidez do s", async () => {
  const { nitidezS } = await import("./audio");
  const sr = 24000;
  // soma de senoides de fase aleatória numa faixa (ruído "colorido" reproduzível)
  const ruido = (faixas: [number, number, number][], s = 0.5) => {
    const x = new Float32Array(sr * s);
    let semente = 7;
    const rnd = () => ((semente = (semente * 16807) % 2147483647) / 2147483647);
    for (const [a, b, amp] of faixas) for (let f = a; f < b; f += 37) {
      const fase = rnd() * 2 * Math.PI;
      for (let i = 0; i < x.length; i++) x[i] += amp * Math.sin((2 * Math.PI * f * i) / sr + fase);
    }
    return x;
  };
  const energia = (x: Float32Array, a: number, b: number) => {
    let e = 0;
    for (let f = a; f < b; f += 50) {
      let re = 0, im = 0;
      for (let i = 2000; i < 6000; i++) { re += x[i] * Math.cos((2 * Math.PI * f * i) / sr); im += x[i] * Math.sin((2 * Math.PI * f * i) / sr); }
      e += re * re + im * im;
    }
    return e;
  };
  it("clareia o s e não mexe no ch", () => {
    const s = ruido([[2500, 10000, 0.01]]);
    const ch = ruido([[1400, 2400, 0.03], [2500, 10000, 0.01]]);
    const ys = nitidezS(s, sr, 1), ych = nitidezS(ch, sr, 1);
    const tilt = (x: Float32Array) => 10 * Math.log10(energia(x, 6200, 9200) / energia(x, 2600, 4400));
    expect(tilt(ys) - tilt(s)).toBeGreaterThan(6);
    expect(Math.abs(tilt(ych) - tilt(ch))).toBeLessThan(0.5);
  });
});

describe("esticar (velocidade sem mudar o tom)", async () => {
  const { esticar } = await import("./audio");
  // passagens por zero (subindo) por segundo: mede a frequência da senoide
  const freq = (x: Float32Array) => {
    let n = 0;
    for (let i = 1; i < x.length; i++) if (x[i - 1] < 0 && x[i] >= 0) n++;
    return n / (x.length / sr);
  };
  it("alonga e encurta mantendo a frequência", () => {
    const x = tom(180, 2);
    for (const f of [1 / 0.9, 0.85, 1.2]) {
      const y = esticar(x, sr, f);
      expect(y.length).toBe(Math.round(x.length * f));
      expect(y.every(Number.isFinite)).toBe(true);
      const meio = y.subarray(Math.round(y.length * 0.1), Math.round(y.length * 0.9));
      expect(Math.abs(freq(meio) - 180)).toBeLessThan(180 * 0.02);
    }
  });
  it("sem emendas audíveis: o volume da senoide fica estável", () => {
    const y = esticar(tom(150, 2), sr, 1 / 0.9);
    const h = Math.round(sr * 0.02);
    const niveis: number[] = [];
    for (let i = h * 5; i + h < y.length - h * 5; i += h) {
      let s = 0;
      for (let j = i; j < i + h; j++) s += y[j] * y[j];
      niveis.push(Math.sqrt(s / h));
    }
    const max = Math.max(...niveis), min = Math.min(...niveis);
    expect(20 * Math.log10(max / min)).toBeLessThan(1);
  });
  it("fator 1 devolve uma cópia igual", () => {
    const x = tom(200, 0.2);
    const y = esticar(x, sr, 1);
    expect(y).not.toBe(x);
    expect([...y]).toEqual([...x]);
  });
});

describe("chiado depois da última vogal (\"canetax\")", async () => {
  const { tirarChiadoFinal } = await import("./audio");
  const sr = 24000;
  // vogal: harmônicos de 120 Hz até 1 kHz; chiado/"s": ruído só acima de 3 kHz (diferença de dois ruídos suavizados)
  let semente = 7;
  const aleatorio = () => ((semente = (semente * 1103515245 + 12345) % 2147483648) / 2147483648) * 2 - 1;
  const vogal = (ms: number, amp = 0.3) => Float32Array.from({ length: (sr * ms) / 1000 }, (_, i) => {
    let s = 0;
    for (let h = 1; h * 120 <= 1000; h++) s += Math.sin((2 * Math.PI * 120 * h * i) / sr) / h;
    return amp * s * 0.5;
  });
  const chiado = (ms: number, amp = 0.3) => {
    const n = (sr * ms) / 1000, x = new Float32Array(n);
    let a = 0, b = 0;
    for (let i = 0; i < n; i++) { const r = aleatorio(); a = 0.5 * a + 0.5 * r; b = r - a; x[i] = amp * b; }
    return x;
  };
  const juntar = (...p: Float32Array[]) => { const y = new Float32Array(p.reduce((n, x) => n + x.length, 0)); let o = 0; for (const x of p) { y.set(x, o); o += x.length; } return y; };
  const agudo = (x: Float32Array, a: number, b: number) => {
    let s = 0;
    for (let i = a + 1; i < b; i++) s += (x[i] - x[i - 1]) ** 2; // diferença: pesa os agudos
    return Math.sqrt(s / (b - a));
  };
  it("tira o chiado depois da vogal e não mexe na vogal nem na duração", () => {
    const x = juntar(vogal(250), chiado(220), new Float32Array(sr * 0.06));
    const y = tirarChiadoFinal(x, sr, Math.round(sr * 0.05), 40);
    expect(y.length).toBe(x.length);
    const ini = Math.round(sr * 0.25);
    for (let i = 0; i < ini - sr * 0.02; i++) expect(y[i]).toBe(x[i]);
    const antes = agudo(x, ini + 960, ini + 4800), depois = agudo(y, ini + 960, ini + 4800);
    expect(20 * Math.log10(depois / antes)).toBeLessThan(-25);
  });
  it("não mexe quando o agudo é a consoante antes da vogal final (\"isso\", \"caixa\")", () => {
    // s forte e, depois dele, a vogal final fraca; a busca começa depois do s, como no app
    const x = juntar(vogal(200), chiado(150), vogal(200, 0.05), new Float32Array(sr * 0.06));
    expect(tirarChiadoFinal(x, sr, Math.round(sr * 0.36), 40)).toBe(x);
    // mesmo começando a busca antes do s: o que vem depois dele é a vogal (não é mais fraco que 6 dB)
    const z = juntar(vogal(200), chiado(150), vogal(200, 0.2), new Float32Array(sr * 0.06));
    expect(tirarChiadoFinal(z, sr, Math.round(sr * 0.1), 40)).toBe(z);
  });
  it("sem chiado, ou com o ajuste desligado, devolve o próprio áudio", () => {
    const x = juntar(vogal(300), new Float32Array(sr * 0.1));
    expect(tirarChiadoFinal(x, sr, Math.round(sr * 0.1), 40)).toBe(x);
    const c = juntar(vogal(250), chiado(220));
    expect(tirarChiadoFinal(c, sr, Math.round(sr * 0.05), 0)).toBe(c);
    // chiado curto (< 40 ms), como a explosão de um t
    const t = juntar(vogal(250), chiado(25), new Float32Array(sr * 0.1));
    expect(tirarChiadoFinal(t, sr, Math.round(sr * 0.05), 40)).toBe(t);
  });
});
