import { beforeAll, describe, expect, it } from "vitest";
import { iniciarFonemas, ipa, kokoroDeIpa } from "./fonemas";
import { aplicarRegras, desprezoDaSanta, lerPronuncias, ortografiaBrasileira, trocarPalavras } from "./regras";

/** Sons que vão para a voz Kokoro (como no app), por sotaque. */
function sons(texto: string, sotaque: "neutro" | "paulistano" | "carioca" = "neutro", pessoais = ""): string {
  const t = ortografiaBrasileira(trocarPalavras(texto, lerPronuncias(pessoais).mapa));
  return kokoroDeIpa(aplicarRegras(ipa(t).replace(/\.$/, ""), { vogais: 0, sotaque, brasileiro: 1, kokoro: true }, t)).normalize("NFD");
}
const nfd = (s: string) => s.normalize("NFD");

beforeAll(async () => {
  await iniciarFonemas();
});

// Pronúncias conferidas na voz Santa e aprovadas; estes testes avisam se uma mudança futura as alterar.
describe("conferidas: extremo, prudência e -ência", () => {
  it("ex-/es- antes de consoante: es- (SP), esh- (RJ); nunca o aish- de Lisboa", () => {
    // "trê" fechado (pedido para SP/RJ): e + "i" extracurto, sem virar ditongo
    expect(sons("extremo")).toBe(nfd("ˌestrˈe\u200Cɪ\u0306mʊ"));
    expect(sons("extremo", "paulistano")).toBe(nfd("ˌestrˈe\u200Cɪ\u0306mʊ"));
    expect(sons("extremo", "carioca")).toBe(nfd("ˌeʃtrˈe\u200Cɪ\u0306mʊ"));
    expect(sons("extremas")).toBe(nfd("ˌestrˈe\u200Cɪ\u0306mæs"));
    // "extremamente" (força em "men") não muda
    expect(sons("extremamente")).toBe(nfd("ˌestremamˈAŋʧi"));
    expect(sons("experiência")).toBe(nfd("ˌespˌeɾiˈAŋsjæ"));
    expect(sons("sexta")).toBe(nfd("sˈesta"));
  });
  it("expectativa(s): \"pêc\" fechado, sem o acento secundário e com apoio extracurto depois do c (c solto)", () => {
    expect(sons("expectativa")).toBe(nfd("ˌespeky\u0306taʧˈivæ"));
    expect(sons("expectativas", "carioca")).toBe(nfd("ˌeʃpeky\u0306taʧˈivæʃ"));
    expect(sons("expectante")).toBe(nfd("ˌespektˈɐ̃ŋʧi"));
  });
  it("escolha(s) com ô fechado (pedido: \"escôlhas\"); escolhe aberto; folha e olho fechados", () => {
    // l audível + i ("escôlias"); o [ʎ] soava "i" ("escôias")
    expect(sons("escolha")).toBe(nfd("ˌeskˈol\u02EDjæ"));
    expect(sons("escolhas", "carioca")).toBe(nfd("ˌeʃkˈol\u02EDjæʃ"));
    expect(sons("escolho")).toBe(nfd("ˌeskˈol\u02EDjʊ"));
    expect(sons("folha")).toBe(nfd("fˈol\u02EDjæ"));
  });
  it("todo lh vira l audível + i no Kokoro (\"trabalio\", \"filio\"); família e coda l não mudam", () => {
    expect(sons("trabalho")).toBe(nfd("trˌabˈal\u02EDjʊ"));
    expect(sons("mulher", "carioca")).toBe(nfd("mul\u02EDjˈɛχ"));
    expect(sons("filhinho")).toBe(nfd("fˌil\u02EDjˈĩɲʊ"));
    expect(sons("família")).toBe(nfd("fˌamˈiljæ"));
    expect(sons("Brasil")).toBe(nfd("brazˈiʊ"));
  });
  it("vol aberto quando a sílaba seguinte é aberta (revolta, volta, envolta); senão como estava", () => {
    const ABERTO = "vˈɔɑ\u0306ʊ\u02D7";
    expect(sons("revolta")).toBe(nfd(`xˌe${ABERTO}ta`));
    expect(sons("O povo em revolta")).toBe(nfd(`ʊ pˈovʊ ˈAŋ xˌe${ABERTO}ta`));
    expect(sons("revoltas", "carioca")).toBe(nfd(`xˌe${ABERTO}taʃ`));
    expect(sons("volta")).toBe(nfd(`${ABERTO}ta`));
    expect(sons("envolta")).toBe(nfd(`ˌAŋ${ABERTO}ta`));
    // sempre abertos, a pedido
    expect(sons("volto")).toBe(nfd(`${ABERTO}tʊ`));
    expect(sons("Eu volto amanhã")).toBe(nfd(`eʊ ${ABERTO}tʊ ˌamɐ̃ɲˈɐ̃`));
    expect(sons("volte")).toBe(nfd(`${ABERTO}ʧi`));
    expect(sons("revolve")).toBe(nfd(`xˌe${ABERTO}vi`));
    expect(sons("voltem")).toMatch(new RegExp(`^${nfd(ABERTO)}`));
    expect(sons("voltes")).toMatch(new RegExp(`^${nfd(ABERTO)}`));
    expect(sons("revolvem")).toContain(nfd(ABERTO));
    // sílaba seguinte fechada: fica como estava
    expect(sons("revolto")).toBe(nfd("xˌevˈɔʊtʊ"));
    expect(sons("envolto")).toBe(nfd("ˌAŋvˈOtʊ"));
    // "vol" sem força: não muda
    expect(sons("revoltado")).toBe(nfd("xˌevowtˈadʊ"));
  });
  it("-ência: d firme, ê fechado com leve i, final -ssia", () => {
    expect(sons("prudência")).toBe(nfd("prˌudˈAŋsjæ"));
    expect(sons("ciência")).toBe(nfd("siˈAŋsjæ"));
    expect(sons("emergência")).toBe(nfd("ˌemeɾʒˈAŋsjæ"));
  });
  it("is- na fala corrida, só quando pedido em Pronúncias personalizadas", () => {
    expect(sons("extremo", "neutro", "extremo = istremo")).not.toBe(sons("extremo"));
    expect(sons("extremo", "neutro", "extremo = istremo")).toMatch(/^ˌ?is/);
  });
});

describe("auto-: autocontrole com \"contrôle\" e \"-vel\" átono fechado", () => {
  it("autocontrole/descontrole fechados; automóvel/possível com \"veu\"; papel/hotel abertos", async () => {
    await iniciarFonemas();
    const k = (w: string) => nfd(kokoroDeIpa(aplicarRegras(ipa(ortografiaBrasileira(w)), { vogais: 0, sotaque: "neutro", brasileiro: 1, kokoro: true }, ortografiaBrasileira(w))));
    for (const w of ["autocontrole", "descontrole", "autocontroles"]) expect(k(w)).toMatch(nfd("trˈo"));
    for (const w of ["automóvel", "possível", "nível", "incrível", "túnel"]) expect(k(w)).toMatch(/veʊ\.?$|neʊ\.?$/u);
    for (const w of ["papel", "hotel"]) expect(k(w)).toMatch(/ˈɛʊ\.?$/u);
    expect(k("automóveis")).toMatch(/ˈɔvA/u); // "eis" (ditongo fundido), como já era
  });
});

describe("auto-: acento secundário só no \"au\"", () => {
  it("autodomínio, autoridade, autocontrole, autoconhecimento sem o acento no \"to\"; autônomo mantém a tônica", async () => {
    await iniciarFonemas();
    const k = (w: string) => nfd(kokoroDeIpa(aplicarRegras(ipa(ortografiaBrasileira(w)), { vogais: 0, sotaque: "neutro", brasileiro: 1, kokoro: true }, ortografiaBrasileira(w))));
    expect(k("autodomínio")).toMatch(/^ˌWtodomˈ/u);
    expect(k("Autoridade")).toMatch(/^ˌWtoɾidˈ/u);
    expect(k("autocontrole")).toMatch(/^ˌWtokoŋtrˈo/u);
    expect(k("autoconhecimento")).toMatch(/^ˌWtokˌoɲ/u);
    expect(k("autônomo")).toMatch(new RegExp(nfd("^ˌWtˈõ"), "u"));
    expect(k("automático")).toMatch(/^ˌWtomˈa/u);
  });
});

describe("\"che\" átono de \"cheg-\" fechado (chêgou, não chégou)", () => {
  it("chegou/chegar/chegada/cheguei com e + i extracurto; chego/chega (e tônico) e cheiro não mudam", async () => {
    await iniciarFonemas();
    const k = (w: string) => nfd(kokoroDeIpa(aplicarRegras(ipa(ortografiaBrasileira(w)), { vogais: 0, sotaque: "neutro", brasileiro: 1, kokoro: true }, ortografiaBrasileira(w))));
    for (const w of ["chegou", "Chegou?", "chegar", "chegada", "chegamos", "cheguei"]) expect(k(w), w).toMatch(/^ʃˌ?e‌ɪ̆ɡ/u);
    for (const w of ["chego", "chega"]) expect(k(w), w).toMatch(/^ʃˈeɡ/u);
    expect(k("cheiro")).not.toMatch(/̆/u);
  });
});

describe("\"a\" final átono depois de d/t (ligada, não \"ligadi\")", () => {
  const k = (frase: string, kokoro = true) => {
    const t = ortografiaBrasileira(frase);
    return nfd(kokoroDeIpa(aplicarRegras(ipa(t), { vogais: 0, sotaque: "neutro", brasileiro: 1, kokoro }, t)));
  };
  it("vira [a]; no fim da frase a vogal e o ponto ficam 50% mais longos (a vogal soa); plural e meio da frase só trocam a vogal", () => {
    expect(k("A luz está ligada.")).toMatch(/ɡˈadaˑ\.ˑ$/u);
    expect(k("Que festa!")).toMatch(/ˈɛstaˑ!ˑ$/u);
    expect(k("Ela está ligada, mas não acende.")).toMatch(/ɡˈada, /u);
    expect(k("As luzes estão ligadas.")).toMatch(/ɡˈadas\.$/u);
    expect(k("Ela é dedicada?")).toMatch(/kˈada\?$/u);
    for (const w of ["chegada", "tomada", "nada", "vida", "lata", "estrada"]) expect(k(`${w} boa`), w).toMatch(/[dt]a b/u);
  });
  it("não mexe na tônica, em monossílabos, em -ga/-sa/-ca, nem na voz Piper", () => {
    expect(k("Ele está.")).toMatch(/estˌa\.$/u);
    expect(k("A casa da Maria.")).toMatch(/ kˈazæ da /u);
    expect(k("Ele chega.")).toMatch(/ɡæ\.$/u);
    expect(k("A luz está ligada.", false)).not.toMatch(/ˑ/u);
  });
});

describe("\"a\" final antes de crase (ligada à, não \"ligadji à\")", () => {
  const k = (frase: string, kokoro = true) => {
    const t = ortografiaBrasileira(frase);
    return nfd(kokoroDeIpa(aplicarRegras(ipa(t), { vogais: 0, sotaque: "neutro", brasileiro: 1, kokoro }, t)));
  };
  it("a vogal volta e o à fica sem acento secundário (só Kokoro)", () => {
    expect(k("A ação está ligada à responsabilidade do indivíduo.")).toContain(nfd("lˌiɡˈada aː xˌesp"));
    expect(k("Está ligada às regras.")).toContain(nfd("lˌiɡˈada aːz"));
    expect(k("Ligada àquele tema.")).toMatch(/^lˌiɡˈada akˈeli/u);
    expect(k("A porta à direita.")).toContain(nfd("pˈɔɾta aː "));
    expect(k("Nunca à noite.")).toContain(nfd("nˌũŋkæ aː "));
    expect(k("Foi à casa à tarde.")).toContain(nfd("kˈazæ aː tˈaɾ"));
    expect(k("A ação está ligada à responsabilidade.", false)).toContain(nfd("lˌiɡˈadæ ˌaː"));
    expect(k("A ação está ligada à responsabilidade.")).not.toMatch(/ʤi aː/u);
  });
  it("não mexe quando a vogal não foi engolida (vai à, ligado à, casas à, verdade à)", () => {
    expect(k("Ela vai à praia.")).toContain(nfd("vI ˌaː"));
    expect(k("Ligado à rede.")).toContain(nfd("lˌiɡˈadʊ ˌaː"));
    expect(k("As casas à venda.")).toContain(nfd("kˈazæz ˌaː"));
    expect(k("A verdade à vista.")).toContain(nfd("dˈaʤi ˌaː"));
  });
});

describe("porque / por quê / porquê / por que", () => {
  const k = (frase: string, kokoro = true) => {
    const t = ortografiaBrasileira(frase);
    return nfd(kokoroDeIpa(aplicarRegras(ipa(t), { vogais: 0, sotaque: "neutro", brasileiro: 1, kokoro }, t)));
  };
  it("porque, porquê e por quê com a força no \"quê\" (fechado)", () => {
    expect(k("Eu fui porque quis.")).toContain(nfd("poɾkˈe kˈis"));
    expect(k("Porque eu quis.")).toMatch(/^poɾkˈe /u);
    expect(k("Ninguém entendeu o porquê da decisão.")).toContain(nfd("poɾkˈe da"));
    expect(k("Não sei por quê.")).toMatch(/ kˈeˑ\.ˑ$/u);
    expect(k("Por quê?")).toMatch(/ kˈeˑ\?ˑ$/u);
    expect(k("Eu quero saber o porquê.")).toMatch(/poɾkˈeˑ\.ˑ$/u);
    expect(k("Ninguém entendeu o porquê da decisão.")).toContain(nfd("poɾkˈe da"));
    expect(k("Não sei por quê.", false)).not.toMatch(/ˑ/u);
    expect(k("Eu fui porque quis.", false)).toContain(nfd("poɾkˈe"));
  });
  it("por que (pergunta) com o \"que\" átono em [i]; \"Porque você foi?\" no começo da pergunta também", () => {
    expect(k("Por que você foi?")).toMatch(/^po[ɾr] ki /u);
    expect(k("Não sei por que ele saiu.")).toMatch(/ po[ɾr] ki /u);
    expect(k("Por que, afinal?")).toMatch(/^po[ɾr] ki, /u);
    expect(k("Porque você não veio?")).toMatch(/^po[ɾr] ki /u);
    expect(k("Porque?")).toMatch(/^poɾkˈeˑ\?ˑ$/u);
    expect(k("Ele saiu porque estava cansado.")).toContain(nfd("poɾkˈe"));
  });
});

describe("fim da frase mais longo quando a entonação vem da Santa espanhola", () => {
  const k = (frase: string, fimLongo: boolean) => {
    const t = ortografiaBrasileira(frase);
    return nfd(kokoroDeIpa(aplicarRegras(ipa(t), { vogais: 0, sotaque: "neutro", brasileiro: 1, kokoro: true, fimLongo }, t)));
  };
  it("dobra a vogal e a pontuação em \"ligada.\" e \"por quê.\"; sem a opção, 50%", () => {
    expect(k("A luz está ligada.", true)).toMatch(/ɡˈada˸\.˸$/u);
    expect(k("Não sei por quê.", true)).toMatch(/kˈe˸\.˸$/u);
    expect(k("A luz está ligada.", false)).toMatch(/ɡˈadaˑ\.ˑ$/u);
    expect(k("Eu fui porque quis.", true)).toContain(nfd("poɾkˈe kˈis."));
  });
});

describe("\"sozinho\" com o ó aberto de \"só\"", () => {
  const k = (frase: string) => {
    const t = ortografiaBrasileira(frase);
    return nfd(kokoroDeIpa(aplicarRegras(ipa(t), { vogais: 0, sotaque: "neutro", brasileiro: 1, kokoro: true }, t)));
  };
  it("sozinho, sozinha, sozinhos, sozinhas: sɔz, sem acento secundário; outras palavras com soz-, não", () => {
    for (const w of ["sozinho", "sozinha", "sozinhos", "sozinhas", "Sozinho"]) expect(k(`Ele ficou ${w}.`)).toContain(nfd("sɔzˈĩɲ"));
    expect(k("Você está sozinho?")).toContain(nfd("sɔzˈĩɲʊ?"));
    expect(k("Ele é um homem sozinho e calmo.")).toContain(nfd("sɔzˈĩɲʊ"));
    expect(k("A sozinheira chegou.")).not.toContain("sɔ");
  });
});


describe("expectativas: só a palavra pedida muda", () => {
  it("aspecto, espectador, perspectiva, respectivo e detectar continuam como antes", () => {
    for (const p of ["aspecto", "espectador", "perspectiva", "respectivo", "detectar", "expectante"]) expect(sons(p)).not.toContain("\u0306");
  });
});

describe("\"estoico\" na voz Santa brasileira: \"ói\" aberto, como nas outras vozes (aprovado de ouvido em 19/12/2026)", () => {
  const k = (frase: string, voz?: string, sotaque: "neutro" | "paulistano" | "carioca" = "neutro", brasileiro = 1, pessoais = "") => {
    const t = ortografiaBrasileira(trocarPalavras(frase, lerPronuncias(pessoais).mapa));
    return nfd(kokoroDeIpa(aplicarRegras(ipa(t), { vogais: 0, sotaque, brasileiro, kokoro: true, voz }, t)));
  };
  it("pm_santa: estoico/estoica/estoicos/estoicas com a montagem aberta (ó meio longo + á e i extracurtos)", () => {
    for (const w of ["estoico", "Estoica", "estoicos", "ESTOICAS"]) expect(k(`Ele é ${w}.`, "pm_santa"), w).toMatch(/[sʃ]tˈɔˑɑ̆ɪ̆k/u);
    expect(k("Ele é estoico.", "pm_santa", "carioca")).toContain(nfd("ˌeʃtˈɔˑɑ̆ɪ̆kʊ"));
    expect(k("Ele é estoico.", "pm_santa", "neutro", 2)).toContain(nfd("tˈɔˑɑ̆ɪ̆kʊ"));
    // pronúncia personalizada "estóico" também
    expect(k("Ele é estoico.", "pm_santa", "neutro", 1, "estoico = estóico")).toContain(nfd("ˌestˈɔˑɑ̆ɪ̆kʊ"));
    // com a pronúncia brasileira desligada a regra não roda (como em heroico e joia): som único do modelo
    expect(k("Ele é estoico.", "pm_santa", "neutro", 0)).toContain(nfd("ˌestˈYkʊ"));
  });
  it("pm_santa sai igual às outras vozes (e sem voz)", () => {
    for (const f of ["Ele é estoico.", "Os estoicos ensinavam a virtude.", "As estoicas resistiram.", "O estoicismo ensina.", "Ele disse heroico agora."])
      for (const v of [undefined, "pm_alex", "pf_dora", "em_santa"]) expect(k(f, "pm_santa"), `${f} ${v}`).toBe(k(f, v));
  });
  it("estoicismo (sem força no \"oi\") continua com o \"oi\" fechado", () => {
    expect(k("O estoicismo.", "pm_santa")).toContain(nfd("ˌestoɪsˈizmʊ"));
  });
});

describe("\"desprezo\" na voz Santa: substantivo fechado, verbo como estava", () => {
  it("fecha o substantivo também sem artigo, nos três sotaques", () => {
    for (const s of ["neutro", "paulistano", "carioca"] as const)
      for (const f of ["Foi desprezo.", "Desprezo.", "Isso é desprezo puro.", "O desprezo dói."]) expect(sons(desprezoDaSanta(f), s), f).toContain("prˈezʊ");
  });
  it("não muda o verbo nem outras palavras da família", () => {
    for (const f of ["Eu desprezo a mentira.", "Eu não desprezo ninguém.", "Eu o desprezo.", "Não desprezo ninguém.", "Desprezo a mentira.", "Ele despreza o erro.", "É desprezível."]) expect(desprezoDaSanta(f)).toBe(f);
  });
});

describe("r carioca ligado à vogal seguinte (só na voz Santa)", () => {
  const rio = (t: string, voz?: string) => kokoroDeIpa(aplicarRegras(ipa(t), { vogais: 0, sotaque: "carioca", brasileiro: 1, kokoro: true, voz }, t)).normalize("NFD");
  it("batido antes de vogal", () => {
    for (const f of ["Dar o passo.", "Falar é fácil.", "Pegar um livro.", "Falar antes.", "O mar azul."]) {
      expect(rio(f, "pm_santa"), f).toMatch(/ɾ /);
      expect(rio(f, "pm_santa"), f).not.toMatch(/χ /);
    }
  });
  it("aspirado antes de pausa e de consoante", () => {
    expect(rio("Vou falar.", "pm_santa")).toMatch(/χ\.?$/);
    expect(rio("Se falar, eu ouço.", "pm_santa")).toContain("χ,");
    expect(rio("Falar com ele.", "pm_santa")).toMatch(/χ k/);
  });
  it("as outras vozes não mudam", () => {
    expect(rio("Dar o passo.", "pm_alex")).toContain("χ ");
    expect(rio("Dar o passo.")).toContain("χ ");
  });
});
