import { describe, expect, it } from "vitest";
import { PREDEFINICOES } from "./lab/ajustes";
import { novaPersona } from "../shared/persona";
import { ajustesDaPersona, sotaqueDaPersona, VOZ_LOCAL_PADRAO } from "./localPersona";
import { VOZ_SANTA } from "./lab/entonacao";
import { PERSONAS_PADRAO } from "../shared/persona";

describe("persona → voz local", () => {
  const ref = PREDEFINICOES.find((p) => p.id === "referencia")!.ajustes;
  it("narrador maduro, ritmo natural e energia moderada = voz aprovada no laboratório", () => {
    const a = ajustesDaPersona(novaPersona({ sexo: "masculino", idade: "maduro", entonacao: "narrador", ritmo: 3, energia: "media" }));
    for (const k of ["voz", "velocidade", "pausas", "contraste", "tom", "expressividade", "doador", "vogais", "timbre", "enfase"] as const) expect(a[k]).toBe(ref[k]);
  });
  it("ritmo e idade mudam velocidade e tom", () => {
    const lento = ajustesDaPersona(novaPersona({ ritmo: 1, idade: "jovem" }));
    const rapido = ajustesDaPersona(novaPersona({ ritmo: 5, idade: "idoso" }));
    expect(lento.velocidade).toBeLessThan(rapido.velocidade);
    expect(lento.pausas).toBeGreaterThan(rapido.pausas);
    expect(lento.tom).toBeLessThan(rapido.tom);
  });
  it("voz desconhecida volta para a Santa", () => {
    expect(ajustesDaPersona(novaPersona({ voz: "alloy" })).voz).toBe("kokoro-santa");
    expect(ajustesDaPersona(novaPersona({ voz: "piper-cadu" })).voz).toBe("piper-cadu");
  });
});

describe("sotaque da voz local", () => {
  it("lê o campo de sotaque da persona", () => {
    expect(sotaqueDaPersona("português do Brasil, sotaque neutro")).toBe("neutro");
    expect(sotaqueDaPersona("sotaque paulistano")).toBe("paulistano");
    expect(sotaqueDaPersona("Português de São Paulo")).toBe("paulistano");
    expect(sotaqueDaPersona("carioca, bem malandro")).toBe("carioca");
    expect(sotaqueDaPersona("do Rio de Janeiro")).toBe("carioca");
  });
  it("pronúncia brasileira ligada e vogais cheias", () => {
    const a = ajustesDaPersona(novaPersona());
    expect(a.brasileiro).toBe(1);
    expect(a.vogais).toBe(0);
  });
});

describe("ajustes manuais da voz local", () => {
  it("sobrepõem o automático e ignoram campos desconhecidos", () => {
    const p = novaPersona({ ajustesLocais: { tom: 1.6, nitidezS: 0.5, sotaque: "carioca", voz: "x", velocidade: 3 } });
    const a = ajustesDaPersona(p);
    expect(a.tom).toBe(1.6);
    expect(a.nitidezS).toBe(0.5);
    expect(a.sotaque).toBe("carioca");
    expect(a.voz).toBe("kokoro-santa");
    expect(a.velocidade).toBeLessThan(1.5);
  });
  it("vazio = automático", () => {
    expect(ajustesDaPersona(novaPersona({ ajustesLocais: {} }))).toEqual(ajustesDaPersona(novaPersona()));
  });
});

describe("voz Santa nas personas (ajustes de pergunta)", () => {
  it("a voz padrão do app é a mesma que os ajustes de pergunta usam", () => {
    expect(VOZ_LOCAL_PADRAO).toBe(VOZ_SANTA);
  });
  it("personas padrão com voz automática chegam ao motor com a Santa", () => {
    for (const p of PERSONAS_PADRAO.filter((x) => x.motor === "local" && !x.voz)) expect(ajustesDaPersona(p).voz).toBe(VOZ_SANTA);
  });
});
