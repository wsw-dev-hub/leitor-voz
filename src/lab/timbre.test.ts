import { describe, expect, it } from "vitest";
import { f0 } from "./audio";
import { ajustarTimbre, ESCALA_TIMBRE, faixaTimbre, wsola } from "./timbre";

const SR = 24000;

/** "Vogal" sintética: harmônicos de f0 com envelope de formantes em 700 e 1200 Hz, pausas no meio. */
function vogal(f: number, segundos: number): Float32Array {
  const x = new Float32Array(Math.round(SR * segundos));
  for (let n = 0; n < x.length; n++) {
    const t = n / SR;
    if (t > segundos * 0.45 && t < segundos * 0.55) continue; // pausa
    let s = 0;
    for (let h = 1; h * f < 5000; h++) {
      const fh = h * f;
      const env = Math.exp(-(((fh - 700) / 250) ** 2)) + 0.6 * Math.exp(-(((fh - 1200) / 300) ** 2)) + 0.05;
      s += env * Math.sin(2 * Math.PI * fh * t);
    }
    x[n] = 0.2 * s;
  }
  return x;
}

const mediana = (v: number[]) => [...v].sort((a, b) => a - b)[Math.floor(v.length / 2)];

/** Frequência do pico do espectro (a formante mais forte da vogal), num trecho com voz. */
function formante(x: Float32Array): number {
  const N = 2048, ini = 4000;
  let melhor = 0, bin = 0;
  for (let k = 1; k < 300; k++) {
    let re = 0, im = 0;
    for (let n = 0; n < N; n++) {
      const a = (2 * Math.PI * k * n) / N;
      re += x[ini + n] * Math.cos(a);
      im -= x[ini + n] * Math.sin(a);
    }
    const m = Math.hypot(re, im);
    if (m > melhor) { melhor = m; bin = k; }
  }
  return (bin * SR) / N;
}

describe("timbre", () => {
  const base = vogal(140, 1.6);
  const f0Base = mediana(f0(base, SR));

  it("WSOLA muda a duração sem mudar o tom", () => {
    const y = wsola(base, SR, 1.3);
    expect(y.length).toBe(Math.round(base.length * 1.3));
    expect(mediana(f0(y, SR)) / f0Base).toBeCloseTo(1, 1);
  });

  it.each(ESCALA_TIMBRE.map((f) => [f.nome, f.semitons] as const))("%s: desloca o tom pelos semitons pedidos e mantém a duração", (_nome, st) => {
    const y = ajustarTimbre(base, SR, st);
    expect(y.length).toBe(base.length);
    const medido = 12 * Math.log2(mediana(f0(y, SR)) / f0Base);
    expect(Math.abs(medido - st)).toBeLessThan(0.35);
  });

  it("formantes acompanham o deslocamento (voz 'maior' ou 'menor')", () => {
    const f = formante(base);
    const st = (y: Float32Array) => 12 * Math.log2(formante(y) / f);
    expect(Math.abs(st(ajustarTimbre(base, SR, -5)) + 5)).toBeLessThan(0.5);
    expect(Math.abs(st(ajustarTimbre(base, SR, 5)) - 5)).toBeLessThan(0.5);
  });

  it("valor zero devolve o mesmo áudio; faixa mais próxima pelo nome", () => {
    expect(ajustarTimbre(base, SR, 0)).toBe(base);
    expect(faixaTimbre(-3).nome).toBe("Grave");
    expect(faixaTimbre(-4.5).nome).toBe("Muito grave");
    expect(faixaTimbre(0.4).nome).toBe("Natural");
    expect(faixaTimbre(6).nome).toBe("Muito agudo");
  });
});
