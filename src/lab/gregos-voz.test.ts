import { beforeAll, describe, expect, it } from "vitest";
import { iniciarFonemas, ipa, kokoroDeIpa } from "./fonemas";
import { aplicarRegras, type Sotaque } from "./regras";

beforeAll(iniciarFonemas);
const f = (t: string, voz: string, sotaque: Sotaque = "neutro") =>
  kokoroDeIpa(aplicarRegras(ipa(t), { vogais: 0, sotaque, brasileiro: 1, kokoro: true, voz }, t));

describe('voz Santa: "gregos" e "voz"', () => {
  for (const s of ["neutro", "paulistano", "carioca"] as Sotaque[]) {
    it(`corrige as duas palavras (${s})`, () => {
      expect(f("Entre gregos e romanos.", "pm_santa", s)).toContain("ɡrˈe\u200Cɪ\u0306ɡʊ");
      expect(f("O alfabeto grego é antigo.", "pm_santa", s)).toContain("ɡrˈe\u200Cɪ\u0306ɡʊ");
      expect(f("A voz dos nossos hábitos.", "pm_santa", s)).toMatch(/vˈɔ[zʒ] /u);
      expect(f("Ouça a sua voz.", "pm_santa", s)).toMatch(/vˈɔ[sʃ]\./u);
    });
  }
  it("não muda outras palavras nem outras vozes", () => {
    const t = "Nós temos três segredos, e o negro céu faz bem.";
    expect(f(t, "pm_santa")).toBe(f(t, "pm_alex"));
    expect(f("A voz dos gregos.", "pm_alex")).toContain("vˈY");
    expect(f("A voz dos gregos.", "pm_alex")).not.toContain("\u200Cɪ");
  });
});
