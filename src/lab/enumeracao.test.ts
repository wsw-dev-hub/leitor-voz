import { describe, expect, it } from "vitest";
import { comBlocosDeLista, ehEnumeracaoSolta, juntarEnumeracoes, listaNaLinha } from "./prosodia";
import { blocoDeLista, GANHO_MAX_SOBE, igualarVolumes, nivelDaFala, PARTE_DE_LISTA, partirItens, semPartes } from "./lista";
import { LISTA_ABRE, LISTA_FECHA, parseMarkup, plainText } from "../../shared/markup";

describe("enumeração solta lida junto com a frase anterior", () => {
  it("reconhece só listas sem verbo introduzidas por \"Como\" / \"Tais como\"", () => {
    expect(ehEnumeracaoSolta(" Como a reputação, os bens, os cargos e até mesmo o corpo.")).toBe(true);
    expect(ehEnumeracaoSolta("Tais como o medo, a raiva ou a inveja.")).toBe(true);
    expect(ehEnumeracaoSolta("Como em casa, na rua e no trabalho.")).toBe(true);
    expect(ehEnumeracaoSolta("Como a vida é bela.")).toBe(false); // verbo
    expect(ehEnumeracaoSolta("Como o professor disse, a aula acabou.")).toBe(false); // verbo
    expect(ehEnumeracaoSolta("Como eles chegaram cedo, saímos.")).toBe(false); // verbo
    expect(ehEnumeracaoSolta("Como a reputação.")).toBe(false); // não é lista
    expect(ehEnumeracaoSolta("Como a reputação, os bens?")).toBe(false); // pergunta
    expect(ehEnumeracaoSolta("A reputação, os bens e o corpo.")).toBe(false); // sem "como"
  });
  it("junta à frase anterior do mesmo parágrafo (ponto → vírgula); depois de linha nova, não", () => {
    const j = juntarEnumeracoes(["Do outro, situa acontecimentos que não estão sob nosso domínio.", " Como a reputação, os bens e o corpo."]);
    expect(j.length).toBe(1);
    expect(semPartes(j[0]).replace(/⁠/gu, "")).toBe("Do outro, situa acontecimentos que não estão sob nosso domínio, como a reputação, os bens e o corpo.");
    expect(juntarEnumeracoes(["Fim do parágrafo.", "\n", "Como a reputação, os bens e o corpo."]).length).toBe(3);
    expect(juntarEnumeracoes(["Que dia lindo!", " Como a reputação, os bens e o corpo."]).length).toBe(2);
  });
});

describe("lista nas linhas de baixo de uma linha terminada em \":\"", () => {
  const j = (t: string) => juntarEnumeracoes([...t.matchAll(/[^.!?…\n]+[.!?…]*|\n+/g)].map((m) => m[0])).map((f) => semPartes(f).replace(/\u2060/gu, ""));
  it("lista numa linha só vira parte da frase", () => {
    expect(j("Epicteto distingue duas coisas:\nos julgamentos, os impulsos e os desejos.\n\nOutra frase.")).toEqual(["Epicteto distingue duas coisas: os julgamentos, os impulsos e os desejos.", "\n\n", "Outra frase."]);
  });
  it("um item por linha (com ou sem marcador): vírgula entre itens sem pontuação; para no item com ponto", () => {
    expect(j("Epicteto distingue:\n- os julgamentos;\n- os impulsos;\n- os desejos.\nDepois ele explica.")).toEqual(["Epicteto distingue: os julgamentos; os impulsos; os desejos.", "\n", "Depois ele explica."]);
    expect(j("Ingredientes:\n• a farinha\n• o açúcar\n• os ovos")).toEqual(["Ingredientes: a farinha, o açúcar, os ovos"]);
  });
  it("não junta frase com verbo, pergunta, ordem ou linha em branco depois dos dois-pontos", () => {
    expect(j("Ele disse:\nVou embora amanhã.").length).toBe(3);
    expect(j("Ele perguntou:\nVocê vem amanhã?").length).toBe(3);
    expect(j("Atenção:\nNão saia de casa.").length).toBe(3);
    expect(j("Lista:\n\nos julgamentos, os impulsos.").length).toBe(3);
  });
});

describe("lista em partes (janela deslizante)", () => {
  const P = PARTE_DE_LISTA;
  it("a lista solta vira partes, a frase anterior não é dividida", () => {
    const j = juntarEnumeracoes(["Do outro, situa acontecimentos.", " Como a reputação, os bens e o corpo."]);
    expect(j[0].replace(/\u2060/gu, "")).toBe(`Do outro, situa acontecimentos,${P} como a reputação,${P} os bens e o corpo.`);
  });
  it("lista em linhas depois de ':' vira partes, item a item", () => {
    const j = juntarEnumeracoes([..."Epicteto distingue:\n- os julgamentos;\n- os impulsos;\n- os desejos.".matchAll(/[^.!?…\n]+[.!?…]*|\n+/g)].map((m) => m[0]));
    expect(j[0].replace(/\u2060/gu, "")).toBe(`Epicteto distingue:${P} os julgamentos;${P} os impulsos;${P} os desejos.`);
  });
  it("lista na mesma linha depois de ':' vira partes; frase com verbo não", () => {
    expect(listaNaLinha("Precisamos de quatro coisas: paciência, disciplina, coragem e humildade.")).toBe(`Precisamos de quatro coisas:${P} paciência,${P} disciplina,${P} coragem e humildade.`);
    expect(listaNaLinha("Ele disse: vou embora, amanhã cedo.")).toBe("Ele disse: vou embora, amanhã cedo.");
    expect(listaNaLinha("Horário: das 8h às 10h.")).toBe("Horário: das 8h às 10h."); // sem vírgula: não é lista
    expect(listaNaLinha("Às 10:30, saímos.")).toBe("Às 10:30, saímos.");
  });
  it("partirItens não marca duas vezes", () => {
    expect(partirItens(partirItens("a, b; c"))).toBe(`a,${P} b;${P} c`);
  });
});

describe("marcação [lista]", () => {
  it("vira marcas invisíveis no texto e some para os outros motores", () => {
    const seg = parseMarkup("Precisamos de: [lista] pão; leite; ovos [/lista] Fim.");
    const texto = (seg[0].pieces[0] as { text: string }).text;
    expect(texto.includes(LISTA_ABRE) && texto.includes(LISTA_FECHA)).toBe(true);
    expect(plainText(seg)).toBe("Precisamos de: pão; leite; ovos Fim.");
  });
  it("o bloco vira uma frase em partes; depois de ':' junta com a linha", () => {
    expect(blocoDeLista("\n- pão;\n- leite\n1. ovos\n")).toBe(`pão,${PARTE_DE_LISTA} leite,${PARTE_DE_LISTA} ovos.`);
    const t = comBlocosDeLista(`Compre:\n${LISTA_ABRE}\n- pão\n- leite\n${LISTA_FECHA}\nDepois volte.`);
    expect(t).toBe(`Compre:${PARTE_DE_LISTA} ${LISTA_ABRE}pão,${PARTE_DE_LISTA} leite.\nDepois volte.`);
  });
});

describe("volume igual entre as partes", () => {
  const sr = 24000;
  const tom = (amp: number) => Float32Array.from({ length: sr / 2 }, (_, i) => amp * Math.sin((2 * Math.PI * 150 * i) / sr));
  it("sobe o item baixo até o nível mediano, com limite", () => {
    const [a, , c] = igualarVolumes([tom(0.3), tom(0.3), tom(0.15)], sr);
    expect(nivelDaFala(a, sr)).toBeCloseTo(nivelDaFala(tom(0.3), sr), 1);
    // 6 dB abaixo: sobe só até o limite (GANHO_MAX_SOBE)
    expect(nivelDaFala(c, sr) - nivelDaFala(tom(0.15), sr)).toBeCloseTo(GANHO_MAX_SOBE, 1);
    const [d] = igualarVolumes([tom(0.2), tom(0.204)], sr); // diferença pequena (0,2 dB): fica como está
    expect(nivelDaFala(d, sr)).toBeCloseTo(nivelDaFala(tom(0.2), sr), 2);
  });
});
