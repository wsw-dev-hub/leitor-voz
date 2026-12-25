import { describe, expect, it } from "vitest";
import { ajustarVogais, aplicarSotaque, partesComEnfase } from "./regras";

describe("vogais (escala á/é/ó ↔ â/ê/ô)", () => {
  const menino = "mˌenˈinʊ";
  const colocar = "kˌolokˈar";
  it("lado á/é/ó abre as pretônicas e mantém a tônica", () => {
    expect(ajustarVogais(menino, -1)).toBe("mˌɛnˈinʊ");
    expect(ajustarVogais(colocar, -1)).toBe("kˌɔlɔkˈar");
  });
  it("nível 2 também muda a vogal final átona", () => {
    expect(ajustarVogais(menino, -2)).toBe("mˌɛnˈinu");
    expect(ajustarVogais("pˈɔɾətæ", 2)).toBe("pˈɔɾətɐ");
    expect(ajustarVogais("nˈoɪʧy", 2)).toBe("nˈoɪʧɪ");
  });
  it("lado â/ê/ô fecha pretônicas abertas e reduz o a átono", () => {
    expect(ajustarVogais("kˌɔlˈɛʒjʊ", 1)).toBe("kˌolˈɛʒjʊ");
    expect(ajustarVogais("kˌadˈɛɾənʊ", 1)).toBe("kˌɐdˈɛɾənʊ");
  });
  it("não mexe em nasais, ditongos nem monossílabos", () => {
    expect(ajustarVogais("vˌɐ̃mʊz", -1)).toBe("vˌɐ̃mʊz");
    expect(ajustarVogais("ˌateɪŋsˈɐ̃ʊ̃", 1)).toBe("ˌɐteɪŋsˈɐ̃ʊ̃");
    expect(ajustarVogais("ky", -2)).toBe("ky");
  });
});

describe("sotaque", () => {
  it("carioca: chiado no s e r aspirado no fim da sílaba", () => {
    expect(aplicarSotaque("mˈezmʊ vosˈes. pˈɔɾətæ falˈar.", "carioca")).toBe("mˈeʒmʊ vosˈeʃ. pˈɔχtæ falˈaχ.");
  });
  it("paulistano: r batido sem vogal de apoio", () => {
    expect(aplicarSotaque("pˈɔɾətæ falˈar.", "paulistano")).toBe("pˈɔɾtæ falˈaɾ.");
  });
});

describe("ênfase", () => {
  it("separa as palavras marcadas com asteriscos", () => {
    expect(partesComEnfase("O palco estava *vazio*.")).toEqual([
      { texto: "O palco estava,", enfase: false },
      { texto: "vazio", enfase: true },
      { texto: ".", enfase: false },
    ]);
  });
  it("leva o artigo junto da palavra destacada e mantém a entonação contínua", () => {
    expect(partesComEnfase("Aprende que a *precisão* nasce da calma.")).toEqual([
      { texto: "Aprende que,", enfase: false },
      { texto: "a precisão,", enfase: true },
      { texto: "nasce da calma.", enfase: false },
    ]);
  });
});

describe("pronúncia brasileira", async () => {
  const { pronunciaBrasileira, tracosDePortugal } = await import("./regras");
  it("tira a vogal escura depois do r", () => {
    expect(pronunciaBrasileira("kˈuɾətæ", 1)).toBe("kˈuɾtæ");
  });
  it("põe o [i] de apoio em consoantes soltas, com t e d africados", () => {
    expect(pronunciaBrasileira("xˈitmʊ", 1)).toBe("xˈitʃimʊ");
    expect(pronunciaBrasileira("ˌadvoɡˈadʊ", 1)).toBe("ˌadʒivoɡˈadʊ");
    expect(pronunciaBrasileira("pnˈeʊ", 1)).toBe("pynˈeʊ");
    expect(pronunciaBrasileira("ˈafta", 1)).toBe("ˈafyta");
  });
  it("não mexe em encontros normais nem em africadas", () => {
    expect(pronunciaBrasileira("sˈeɪmpry", 1)).toBe("sˈeɪmpri");
    expect(pronunciaBrasileira("kwˈɐ̃ŋdʊ", 1)).toBe("kwˈɐ̃ŋdʊ");
    expect(pronunciaBrasileira("nˈoɪtʃy", 1)).toBe("nˈoɪtʃi");
    expect(pronunciaBrasileira("pˈɔdʒy", 1)).toBe("pˈɔdʒi");
  });
  it("l de fim de sílaba vira [ʊ]; lh continua", () => {
    expect(pronunciaBrasileira("sˈɔl", 1)).toBe("sˈɔʊ");
    expect(pronunciaBrasileira("muljˈɛr", 1)).toBe("muljˈɛr");
  });
  it("vogal antes da tônica fica plena", () => {
    expect(pronunciaBrasileira("ˌɐkɐbˈar", 1)).toBe("ˌakabˈar");
    expect(pronunciaBrasileira("tɐ̃mbˈeɪŋ", 1)).toBe("tɐ̃mbˈeɪŋ");
  });
  it("nível 2 marca as sílabas antes da tônica", () => {
    expect(pronunciaBrasileira("dˌevaɡˈar", 2)).toBe("dˌevˌaɡˈar");
  });
  it("aponta os traços de Portugal", () => {
    const t = tracosDePortugal("kˈuɾətæ xˈitmʊ sˈɔl").map((x) => x.traco).join(" | ");
    expect(t).toMatch(/vogal escura/);
    expect(t).toMatch(/consoante sem vogal/);
    expect(t).toMatch(/l velar/);
  });
});

describe("exceções de pronúncia", async () => {
  const { ortografiaBrasileira } = await import("./regras");
  it("força a vogal do Brasil e mantém maiúsculas", () => {
    expect(ortografiaBrasileira("O controle do molho.")).toBe("O contrôle do môlho.");
    expect(ortografiaBrasileira("Controle")).toBe("Contrôle");
    expect(ortografiaBrasileira("olhos e controlei")).toBe("olhos i controlei");
  });
  it("abre a vogal do verbo escrito como o substantivo, só depois de pronome ou de não", () => {
    expect(ortografiaBrasileira("Ele seca a roupa.")).toBe("Ele séca a roupa.");
    expect(ortografiaBrasileira("Eu olho e eu molho.")).toBe("Eu ólho i eu mólho.");
    expect(ortografiaBrasileira("Espero que ele controle.")).toBe("Espero que ele contróle.");
    expect(ortografiaBrasileira("Eu zelo, e não olho.")).toBe("Eu zélo, i não ólho.");
    expect(ortografiaBrasileira("A seca, o olho dela e o molho.")).toBe("A sêca, o ôlho dela i o môlho.");
    expect(ortografiaBrasileira("Ele perdeu o controle.")).toBe("Ele perdeu o contrôle.");
  });
  it("deixa cebola com o o fechado do gerador", () => {
    expect(ortografiaBrasileira("A cebola e as cebolas")).toBe("A cebola i as cebolas");
  });
});

describe("vogal final e conjunção", async () => {
  const { pronunciaBrasileira, ortografiaBrasileira } = await import("./regras");
  it("mantém a vogal final antes de vogal", () => {
    expect(pronunciaBrasileira("ʊ prˌosˈɛsw ˌekonˈomikʊ", 1)).toBe("ʊ prˌosˈɛsʊ ˌekonˈo\u0303mikʊ");
    expect(pronunciaBrasileira("dˌuɾˈɐ̃ŋtʃj u", 1)).toBe("dˌuɾˈɐ̃ŋtʃi u");
  });
  it("não mexe em ditongos de verdade", () => {
    expect(pronunciaBrasileira("mudˈow", 1)).toBe("mudˈow");
    expect(pronunciaBrasileira("brazˈiʊ", 1)).toBe("brazˈiʊ");
    expect(pronunciaBrasileira("mˈaɪs", 1)).toBe("mˈaɪs");
  });
  it("conjunção não vira sílaba tônica", () => {
    expect(pronunciaBrasileira("ˈWkow ˈi, nˌumæ", 1)).toBe("ˈWkow i, nˌumæ");
  });
  it("zelo fechado e conjunção e como [i]", () => {
    expect(ortografiaBrasileira("Com zelo e cuidado")).toBe("Com zêlo i cuidado");
    expect(ortografiaBrasileira("E é isso")).toBe("I é isso");
  });
});

describe("sílabas tônicas e s final (Brasil)", async () => {
  const { pronunciaBrasileira, ortografiaBrasileira } = await import("./regras");
  it("i antes do s final da sílaba forte", () => {
    expect(pronunciaBrasileira("trˈes", 1)).toBe("trˈeɪs");
    expect(pronunciaBrasileira("nˈɔs,", 1)).toBe("nˈɔɪs,");
    expect(pronunciaBrasileira("mas", 1)).toBe("maɪs");
    expect(pronunciaBrasileira("maz", 1)).toBe("maɪz");
    expect(pronunciaBrasileira("dˈoɪs", 1)).toBe("dˈoɪs");
    expect(pronunciaBrasileira("felˈis", 1)).toBe("felˈis");
    expect(pronunciaBrasileira("kˈazæs", 1)).toBe("kˈazæs");
  });
  it("tônica anasalada antes de m, n e nh", () => {
    expect(pronunciaBrasileira("sˈenæ", 1)).toBe("sˈẽnæ");
    expect(pronunciaBrasileira("ˌekonˈomikʊ", 1)).toBe("ˌekonˈõmikʊ");
    expect(pronunciaBrasileira("sˈoɲʊ", 1)).toBe("sˈõɲʊ");
    expect(pronunciaBrasileira("kˈɐ̃mæ", 1)).toBe("kˈɐ̃mæ");
    expect(pronunciaBrasileira("mˈedʊ", 1)).toBe("mˈedʊ");
  });
  it("hiato antes da tônica, sem mexer no lh", () => {
    expect(pronunciaBrasileira("sjˈeɪŋsjæ", 1)).toBe("siˈeɪŋsjæ");
    expect(pronunciaBrasileira("muljˈɛr", 1)).toBe("muljˈɛr");
  });
  it("a pretônico cheio e novas exceções", () => {
    expect(pronunciaBrasileira("ʒæmˈaɪs", 1)).toBe("ʒamˈaɪs");
    expect(ortografiaBrasileira("A seca e a sintaxe")).toBe("A sêca i a sintaxe");
  });
});

describe("táxi e sintaxe", async () => {
  const { ortografiaBrasileira } = await import("./regras");
  it("acento de taxi; sintaxe fica com x de táxi (ks)", () => {
    expect(ortografiaBrasileira("O taxi e os taxis")).toBe("O táxi i os táxis");
    expect(ortografiaBrasileira("sintaxes")).toBe("sintaxes");
  });
});

describe("sintaxe como táxi", async () => {
  const { pronunciaBrasileira } = await import("./regras");
  it("ks sem vogal de apoio, igual a táxi", () => {
    expect(pronunciaBrasileira("sˌiŋtˈaksy", 1)).toBe("sˌiŋtˈaksi");
    expect(pronunciaBrasileira("tˈaksi", 1)).toBe("tˈaksi");
  });
});

describe("de, e final e l", async () => {
  const { pronunciaBrasileira } = await import("./regras");
  it("preposição de como dê, sem africada", () => {
    expect(pronunciaBrasileira("dʒy xˌepˈeɪŋtʃy", 1)).toBe("de xˌepˈeɪŋtʃi");
    expect(pronunciaBrasileira("dʒy,", 1)).toBe("de,");
  });
  it("e final átono cheio depois da tônica", () => {
    expect(pronunciaBrasileira("dˈelys", 1)).toBe("dˈelis");
    expect(pronunciaBrasileira("lˌimˈitʃyz", 1)).toBe("lˌimˈitʃiz");
    expect(pronunciaBrasileira("lˌimˈitʃyʃ", 1)).toBe("lˌimˈitʃiʃ");
    expect(pronunciaBrasileira("nˌakˈely.", 1)).toBe("nˌakˈeli.");
    expect(pronunciaBrasileira("ky", 1)).toBe("ky");
  });
});

describe("lh como uma consoante só", async () => {
  const { pronunciaBrasileira } = await import("./regras");
  it("troca l+j por ʎ só nas palavras com lh", () => {
    expect(pronunciaBrasileira("ʊ fˈiljʊ dˈa fˌamˈiljæ", 1, "O filho da família")).toBe("ʊ fˈiʎʊ dˈa fˌamˈiljæ");
    expect(pronunciaBrasileira("muljˈɛr", 1, "mulher")).toBe("muʎˈɛr");
  });
  it("sem o texto, ou sem alinhamento, não mexe", () => {
    expect(pronunciaBrasileira("fˈiljʊ", 1)).toBe("fˈiljʊ");
    expect(pronunciaBrasileira("fˈiljʊ dˈoɪs", 1, "filho 2 3")).toBe("fˈiljʊ dˈoɪs");
  });
});

describe("ritmo das sílabas antes da tônica", async () => {
  const { ritmoPretonicas } = await import("./regras");
  it("palavra curta: fica como o gerador fez", () => {
    expect(ritmoPretonicas("dˌesizˈivæ")).toBe("dˌesizˈivæ");
    expect(ritmoPretonicas("lˌimˈiʧi")).toBe("lˌimˈiʧi");
    expect(ritmoPretonicas("vizˈɐ̃ʊ̃")).toBe("vizˈɐ̃ʊ̃");
  });
  it("palavra longa: pretônicas marcadas, menos a vizinha da tônica", () => {
    expect(ritmoPretonicas("xˌespoŋsˌabilidˈaʤi")).toBe("xˌespˌoŋsˌabˌilidˈaʤi");
  });
});

describe("i antes de z (Kokoro)", async () => {
  const { iAntesDeZ, pronunciaBrasileira } = await import("./regras");
  it("i + semivogal antes de z, antes da tônica", () => {
    expect(iAntesDeZ("vizˈɐ̃ʊ̃")).toBe("vij̆zˈɐ̃ʊ̃");
    expect(iAntesDeZ("dˌesizˈɐ̃ʊ̃")).toBe("dˌesˌij̆zˈɐ̃ʊ̃");
    expect(iAntesDeZ("vˌizˈivAs")).toBe("vˌij̆zˈivAs");
    // palavra longa: sem semivogal (o "li" de civilização ficava mais longo que o "ci" e o "vi")
    expect(iAntesDeZ("sˌivˌilˌizasˈɐ̃ʊ̃")).toBe("sˌivˌilˌizasˈɐ̃ʊ̃");
    expect(iAntesDeZ("sinˈẽmæ")).toBe("sinˈẽmæ");
    expect(iAntesDeZ("kˈazæ")).toBe("kˈazæ");
  });
  it("só no Kokoro", () => {
    expect(pronunciaBrasileira("vizˈɐ̃ʊ̃", 1)).toBe("vizˈɐ̃ʊ̃");
    expect(pronunciaBrasileira("vizˈɐ̃ʊ̃", 1, undefined, { kokoro: true })).toBe("vij̆zˈɐ̃ʊ̃");
  });
});

describe("e final cheio com acento só secundário", async () => {
  const { pronunciaBrasileira } = await import("./regras");
  it("deles no meio da frase", () => {
    expect(pronunciaBrasileira("dˌelys", 1)).toBe("dˌelis");
  });
});

describe("c mudo e advérbios em -mente", async () => {
  const { pronunciaBrasileira } = await import("./regras");
  it("k antes de t sem vogal de apoio", () => {
    expect(pronunciaBrasileira("ˌiŋtelˈɛktʊ", 1)).toBe("ˌiŋtelˈɛktʊ");
    expect(pronunciaBrasileira("pˈaktʊ", 1)).toBe("pˈaktʊ");
    // outras consoantes continuam com o apoio curto
    expect(pronunciaBrasileira("ˈaptʊ", 1)).toBe("ˈapytʊ");
  });
  it("x de ks sem vogal de apoio (\"fixar\" não vira \"fi-ki-sar\")", () => {
    expect(pronunciaBrasileira("fiksˈaɾ", 1)).toBe("fiksˈaɾ");
    expect(pronunciaBrasileira("fˈiksʊ", 1)).toBe("fˈiksʊ");
    expect(pronunciaBrasileira("aksˈilæ", 1)).toBe("aksˈilæ");
    expect(pronunciaBrasileira("kˌoŋviksˈɐ̃ʊ̃", 1)).toBe("kˌoŋviksˈɐ̃ʊ̃");
    // k antes de outra consoante continua com o apoio
    expect(pronunciaBrasileira("tˈɛknikæ", 1)).toBe("tˈɛkynikæ");
  });
  it("-mente mantém o secundário da base", () => {
    expect(pronunciaBrasileira("xˌapidæmˈeɪŋtʃy", 1, "rapidamente")).toBe("xˌapidamˈeɪŋtʃi");
    expect(pronunciaBrasileira("xˌapidæmˈeɪŋtʃy", 1)).toBe("xˌapˌidamˈeɪŋtʃi");
  });
});

describe("carioca: s final conforme o som seguinte", async () => {
  const { aplicarSotaque } = await import("./regras");
  it("ʃ na pausa, ʒ antes de sonora, z antes de vogal", () => {
    expect(aplicarSotaque("az vizˈõjz dˌe", "carioca")).toBe("aʒ vizˈõjʒ dˌe");
    expect(aplicarSotaque("ʊz ˌamˈiɡʊs.", "carioca")).toBe("ʊz ˌamˈiɡʊʃ.");
    expect(aplicarSotaque("trˈes kˈazæs", "carioca")).toBe("trˈeʃ kˈazæʃ");
  });
});

describe("modelo Kokoro: velocidade por som", async () => {
  const { liberarVelocidadePorSom, fatoresDeDuracao } = await import("./motores");
  it("semivogal extracurta: só ela é encurtada; o l segue o controle", () => {
    expect(fatoresDeDuracao("vij\u0306zˈɐ̃ʊ̃")).toEqual([1, 1, 0.33, 1, 1, 1, 1, 1, 1]);
    expect(fatoresDeDuracao("lˈeis", { l: 0.5 })).toEqual([0.5, 1, 1, 1, 1]);
    expect(fatoresDeDuracao("kˈazæ")).toEqual([1, 1, 1, 1, 1]);
    expect(fatoresDeDuracao("vˈɔɑ\u0306ʊ\u02D7t")).toEqual([1, 1, 1, 0.33, 0.5, 1]);
    expect(fatoresDeDuracao("kˈ\u02D7oʎ\u02F8æ")).toEqual([1, 0.5, 1, 2, 1]);
    // l com duração do modelo mesmo com "Duração do l" curto
    expect(fatoresDeDuracao("ˈol\u02EDjæ", { l: 0.5 })).toEqual([1, 1, 1, 1, 1]);
    expect(fatoresDeDuracao("ˈɔ\u02D1ɪ\u0306k")).toEqual([1, 1.5, 0.33, 1]);
  });
  it("só altera o arquivo esperado, e só 2 bytes", () => {
    const b = new Uint8Array(92361116);
    const decl = [0x0a, 0x05, 0x73, 0x70, 0x65, 0x65, 0x64, 0x12, 0x0a, 0x0a, 0x08, 0x08, 0x01, 0x12, 0x04, 0x0a, 0x02, 0x08, 0x01];
    b.set(decl, 92000199);
    const antes = b.slice();
    expect(liberarVelocidadePorSom(b)).toBe(true);
    const dif: number[] = [];
    for (let i = 0; i < b.length; i++) if (b[i] !== antes[i]) dif.push(i);
    expect(dif).toEqual([92000216, 92000217]);
    expect(liberarVelocidadePorSom(new Uint8Array(1000))).toBe(false);
    expect(liberarVelocidadePorSom(b)).toBe(false); // já alterado
  }, 30000);
});

describe("ói aberto da sílaba forte (Kokoro)", async () => {
  const { oiAbertoTonico, pronunciaBrasileira } = await import("./regras");
  it("ó meio longo + i; antes de consoante, á de fundo e i extracurtos", () => {
    expect(oiAbertoTonico("ˌestˈɔɪkʊ")).toBe("ˌestˈɔˑɑ̆ɪ̆kʊ");
    expect(oiAbertoTonico("eɾˈɔɪkʊ")).toBe("eɾˈɔˑɑ̆ɪ̆kʊ");
    expect(oiAbertoTonico("eɾˈɔɪ")).toBe("eɾˈɔˑɪ");
    expect(oiAbertoTonico("ʒˈɔɪæ")).toBe("ʒˈɔˑɪæ");
  });
  it("estoicismo e o ôi fechado não mudam; Piper não muda", () => {
    expect(oiAbertoTonico("ˌestoɪsˈizmʊ")).toBe("ˌestoɪsˈizmʊ");
    expect(oiAbertoTonico("ˌapˈoɪʊ")).toBe("ˌapˈoɪʊ");
    // "nós" → "nóis" (regra do i antes do s final) continua como antes
    expect(pronunciaBrasileira("nˈɔs", 1, undefined, { kokoro: true })).toBe("nˈɔɪs");
    expect(pronunciaBrasileira("ˌestˈɔɪkʊ", 1)).toBe("ˌestˈɔɪkʊ");
    expect(pronunciaBrasileira("ˌestˈɔɪkʊ", 1, undefined, { kokoro: true })).toBe("ˌestˈɔˑɑ̆ɪ̆kʊ");
  });
});

describe("pronúncias personalizadas", async () => {
  const { lerPronuncias, trocarPalavras } = await import("./regras");
  it("lê 'palavra = como falar' e aponta linhas inválidas", () => {
    const r = lerPronuncias("estoico = estóico\n# comentário\n\nRoraima=Rorâima\nisso não vale");
    expect(r.mapa).toEqual({ estoico: "estóico", roraima: "Rorâima" });
    expect(r.invalidas).toEqual(["isso não vale"]);
  });
  it("troca a palavra inteira mantendo maiúsculas", () => {
    const m = { estoico: "estóico" };
    expect(trocarPalavras("Estoico e estoicismo. ESTOICO", m)).toBe("Estóico e estoicismo. ESTÓICO");
    expect(trocarPalavras("nada aqui", {})).toBe("nada aqui");
  });
});

describe("palavras com t inicial", async () => {
  const { ortografiaBrasileira } = await import("./regras");
  it("tenho/tinha com acento; torre com o fechado", () => {
    expect(ortografiaBrasileira("Eu tenho o que ele tinha na torre, no topo.")).toBe("Eu tênho o que ele tínha na tôrre, no topo.");
    expect(ortografiaBrasileira("Tenho tempo")).toBe("Tênho tempo");
  });
});

describe("sopro do t", async () => {
  const { suavizarSoproT } = await import("./audio");
  const { comDuracoes } = await import("./motores");
  const ruido = () => { let r = 1; return Float32Array.from({ length: 24000 }, () => ((r = (r * 16807) % 2147483647) / 2147483647 - 0.5) * 0.2); };
  const inicio = [0, 4800, 6000, 7200, 9600, 12000];
  it("mexe só em volta do t antes de u/o/ó", () => {
    const x = ruido();
    const y = suavizarSoproT(x, 24000, ["a", "t", "ˈ", "u", "d"], inicio, 10);
    const mudou: number[] = [];
    for (let i = 0; i < x.length; i++) if (Math.abs(y[i] - x[i]) > 1e-7) mudou.push(i);
    expect(mudou[0]).toBeGreaterThanOrEqual(4800 - 600);
    expect(mudou[mudou.length - 1]).toBeLessThan(7200 + 1200);
  });
  it("não mexe em ta/te/ti, nem com 0 dB", () => {
    const x = ruido();
    expect(suavizarSoproT(x, 24000, ["a", "t", "ˈ", "a", "d"], inicio, 10)).toBe(x);
    expect(suavizarSoproT(x, 24000, ["a", "t", "ˈ", "u", "d"], inicio, 0)).toBe(x);
  });
  it("acréscimo das durações: 34 bytes no fim, resto igual", () => {
    const b = Uint8Array.from([1, 2, 3]);
    const m = comDuracoes(b);
    expect(m.length).toBe(37);
    expect(Array.from(m.slice(0, 3))).toEqual([1, 2, 3]);
  });
});

describe("contexto das frases curtas: ponto de corte", () => {
  it("cai no silêncio entre o contexto e a frase, sem cortar o começo da frase", async () => {
    const { pontoDeCorte } = await import("./motores");
    const sr = 24000, x = new Float32Array(sr);
    // contexto até 0,40 s, silêncio até 0,46 s, frase depois
    for (let i = 0; i < x.length; i++) if (i < 0.4 * sr || i > 0.46 * sr) x[i] = 0.5 * Math.sin(i / 7);
    const c = pontoDeCorte(x, 0.39 * sr, 0.45 * sr);
    expect(c).toBeGreaterThan(0.4 * sr);
    expect(c).toBeLessThan(0.46 * sr);
  });
});

describe("fim alongado onde o chiado é procurado (Kokoro)", async () => {
  const { vogalFinalAlongada } = await import("./motores");
  const toks = (f: string) => [...f].filter((c) => !"ˑ˸̆ˈˌ".includes(c));
  it("vogal alongada depois de t/d, ou ponto final alongado: devolve a última vogal", () => {
    expect(vogalFinalAlongada("kˌanˈetaˑ.ˑ", toks("kˌanˈetaˑ.ˑ"))).toBe(toks("kˌanˈetaˑ.ˑ").lastIndexOf("a"));
    expect(vogalFinalAlongada("pˈɛɡi a mˈezæ.ˑ", toks("pˈɛɡi a mˈezæ.ˑ"))).toBe(toks("pˈɛɡi a mˈezæ.ˑ").lastIndexOf("æ"));
    expect(vogalFinalAlongada("foɪ a vˈidaˑ.˸", toks("foɪ a vˈidaˑ.˸"))).not.toBeNull();
  });
  it("fim normal, consoante no fim ou pergunta: null", () => {
    expect(vogalFinalAlongada("pˈɛɡi a mˈezæ.", toks("pˈɛɡi a mˈezæ."))).toBeNull();
    expect(vogalFinalAlongada("kõteˈudʊs.ˑ", toks("kõteˈudʊs.ˑ"))).toBeNull();
    expect(vogalFinalAlongada("kɐ̃nˈW.ˑ", toks("kɐ̃nˈW.ˑ"))).not.toBeNull();
    expect(vogalFinalAlongada("ˈɛla vˈeyo?", toks("ˈɛla vˈeyo?"))).toBeNull();
  });
});
