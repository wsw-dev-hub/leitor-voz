import { describe, expect, it } from "vitest";
import { alturas, ehPerguntaAlternativa, ehPerguntaComPreposicao, ehPerguntaSimNao, entonarPergunta, exclamacaoDaSanta, perguntaDaSanta, textoDaExclamacao, virgulaAuxiliar, VOZ_SANTA, fimAudivel, marcasDePeriodo, mudarTom, pesoDaCopia, regiaoDaTonica, tonicaNaUltima, transferirTom } from "./entonacao";

describe("pergunta de sim/não", () => {
  it("reconhece sim/não e deixa de fora o que/quem/onde/quando/como/por que/qual/quanto", () => {
    for (const f of ["Ele chegou?", "Você gosta de música?", "Será que ele vem?", "Isso é verdade?\"", "*Mesmo*?", "Você sabe onde ele mora?", "E você, vem?"])
      expect(ehPerguntaSimNao(f), f).toBe(true);
    for (const f of ["Onde você mora?", "O que aconteceu?", "Quem fez isso?", "Por que não?", "Qual é o seu nome?", "Quanto custa?", "E quando ele volta?", "Mas como assim?", "Cadê ele?", "Ele chegou.", "Ele chegou!"])
      expect(ehPerguntaSimNao(f), f).toBe(false);
  });
  it("frases curtas, médias e longas (introdução com vírgula, \"?!\", oração com \"quando/como/se\")", () => {
    const sobe = [
      "Vem?", "Sério?", "Né?", "Será?", "Ele já chegou do trabalho?", "Isso é verdade, não é?", "— Você vem com a gente?", "Você quer chá ou café?",
      "Ele chegou?!", "Ele chegou!?", "Ele chegou...?", "Você vem (ou não)?", "Quando ele chegar, você me avisa?", "Como foi, gostou?", "Se ele ligar, você atende?",
      "Que bom, né?", "Você quer saber o que aconteceu?",
      "Depois de tudo o que aconteceu naquela reunião tão longa e cansativa, você ainda acha que vale a pena continuar no projeto?",
      "Se a chuva continuar assim até o fim da tarde e o trânsito não melhorar, você acha mesmo que vamos conseguir chegar a tempo para o jantar?",
      "Você já parou para pensar em quantas pessoas passam por essa praça todos os dias sem perceber a história que ela guarda?",
    ];
    const desce = [
      "Quem?", "Onde?", "Por quê?", "Qual?", "Quanto?", "Que horas são?", "Onde você estava, ontem à noite?", "E aí, quem vai pagar a conta?", "Mas, afinal, o que aconteceu?",
      "Depois de tudo o que aconteceu naquela reunião tão longa e cansativa, o que você pretende fazer agora com o projeto?",
      "Considerando os prazos, o orçamento e a equipe disponível, quando vocês acham que a primeira versão fica pronta?",
      "Na sua opinião, depois de tantos anos morando fora, qual foi a coisa de que você mais sentiu falta aqui no Brasil?",
    ];
    for (const f of sobe) expect(ehPerguntaSimNao(f), f).toBe(true);
    for (const f of desce) expect(ehPerguntaSimNao(f), f).toBe(false);
  });
  it("acha a tônica e se há sílaba depois dela", () => {
    const ini = (n: number) => Array.from({ length: n }, (_, i) => i * 1000);
    const t1 = [..."ˈeli ʃeɡˈow?"];
    expect(regiaoDaTonica(t1, ini(t1.length))).toMatchObject({ tA: 8000, tP: null }); // oxítona
    const t2 = [..."ʤi mˈuzikæ?"];
    expect(regiaoDaTonica(t2, ini(t2.length))).toMatchObject({ tA: 4000, tP: 6000 }); // "mú" + "si-ca"
  });
});

describe("tom da pergunta no áudio", () => {
  const sr = 24000;
  // vogal sintética de 1 s com o tom caindo de 140 para 90 Hz (como o fim de frase do modelo)
  const x = new Float32Array(sr);
  let fase = 0;
  for (let i = 0; i < sr; i++) {
    const f = 140 - (50 * i) / sr;
    fase += (2 * Math.PI * f) / sr;
    x[i] = 0.3 * Math.sin(fase) + 0.15 * Math.sin(2 * fase) + 0.08 * Math.sin(3 * fase);
  }
  it("mede o tom", () => {
    const f0 = alturas(x, sr, 120);
    expect(f0[20]).toBeGreaterThan(125);
    expect(f0[20]).toBeLessThan(140);
    expect(f0[180]).toBeGreaterThan(88);
    expect(f0[180]).toBeLessThan(102);
  });
  it("desfaz a descida antes da tônica, sobe da tônica em diante e o fim fica acima do começo", () => {
    const tokens = [..."ʃeɡˈow?"], inicio = [0, 3000, 6000, 12000, 15000, 18000, 23000];
    const y = entonarPergunta(x, sr, tokens, inicio, 6);
    const fx = alturas(x, sr, 120), fy = alturas(y, sr, 120);
    expect(fy[20]).toBeGreaterThan(fx[20] * 0.97); // começo praticamente igual
    expect(fy[90]).toBeGreaterThan(fx[90] * 1.03); // antes da tônica parte da descida é desfeita (só sobe)
    expect(fy[180]).toBeGreaterThan(fx[180] * 1.4); // fim bem mais alto que o original
    expect(fy[180]).toBeGreaterThan(fy[20]); // e acima do começo
    expect(y.length).toBe(x.length); // mesma duração
    expect(entonarPergunta(x, sr, tokens, inicio, 0)).toBe(x);
  });
});

describe("contorno da frase sozinha levado para a frase com contexto", () => {
  const sr = 24000;
  const voz = (n: number, f: (i: number) => number) => {
    const x = new Float32Array(n);
    let fase = 0;
    for (let i = 0; i < n; i++) {
      fase += (2 * Math.PI * f(i)) / sr;
      x[i] = 0.3 * Math.sin(fase) + 0.15 * Math.sin(2 * fase) + 0.08 * Math.sin(3 * fase);
    }
    return x;
  };
  it("segue o tom da fonte som a som (mesmo com durações diferentes), sem mudar a duração", () => {
    const x = voz(sr, (i) => 140 - (50 * i) / sr); // com contexto: desce de 140 a 90 Hz
    const fonte = voz(1.2 * sr, (i) => 100 + (40 * i) / (1.2 * sr)); // sozinha: sobe de 100 a 140 Hz, 20% mais longa
    const inicioX = [0, 6000, 12000, 18000], inicioF = [0, 7200, 14400, 21600];
    const y = transferirTom(x, sr, inicioX, fonte, inicioF);
    const fy = alturas(y, sr, 120);
    expect(y.length).toBe(x.length);
    expect(fy[30]).toBeGreaterThan(97);
    expect(fy[30]).toBeLessThan(112); // começo no tom da fonte (~106), não no de x (~132)
    // fim subindo como na fonte (~134), não descendo como x (~97), até o limite de 2 semitons acima de x
    expect(fy[170]).toBeGreaterThan(105);
    expect(fy[170]).toBeLessThan(112);
  });
  it("da tônica em diante a voz que oscila entre clara e rouca não fica pulando de tom", () => {
    // depois da tônica (0,3 s) a voz alterna trechos claros e roucos (ruído misturado) a cada 30 ms,
    // com a clareza oscilando em torno do limiar
    const x = voz(sr, () => 120);
    let s = 7;
    const ruido = () => (s = (s * 16807) % 2147483647) / 2147483647 - 0.5;
    for (let i = Math.round(0.4 * sr); i < sr; i++) if (Math.floor(i / 720) % 2) x[i] = 0.6 * x[i] + 1.2 * ruido();
    const fonte = voz(sr, () => 120 * Math.pow(2, 2 / 12)); // fonte 2 semitons acima (o limite da cópia)
    const tokens = [..."aˈaaa"], ini = [0, 6000, 7200, 12000, 18000];
    // como pergunta: na afirmação a cópia já para antes da última palavra forte
    const y = transferirTom(x, sr, ini, fonte, ini, tokens, true);
    const fy = alturas(y, sr, 120);
    expect(fy[40]).toBeGreaterThan(131); // antes da tônica: no tom da fonte (~135)
    // depois que a voz fica rouca, o tom não volta a subir e descer conforme a clareza (antes: 119 → 135 → 124 Hz)
    const resto = Array.from(fy.subarray(90, 160)).filter((v) => v > 0);
    expect(12 * Math.log2(Math.max(...resto) / Math.min(...resto))).toBeLessThan(1);
  });
});

describe("cópia de tom: rampa na saída da tônica", () => {
  it("a vogal tônica (que soa antes do acento) desce aos poucos até o trecho que não é refeito", () => {
    // acento no quadro 20; do quadro 22 em diante a voz não é refeita (voz rouca)
    const peso = pesoDaCopia(40, 20, (k) => k < 22);
    expect(peso[21]).toBeCloseTo(1 / 8);
    expect(peso[19]).toBeCloseTo(3 / 8); // antes do acento já está descendo
    expect(peso[13]).toBeCloseTo(1);
    for (let k = 14; k < 22; k++) expect(peso[k - 1] - peso[k]).toBeLessThan(0.13); // sem degrau
  });
  it("na pergunta a rampa fica da tônica em diante (a subida da pergunta refaz a tônica)", () => {
    const peso = pesoDaCopia(40, 20, (k) => k < 22, false);
    expect(peso[19]).toBeCloseTo(1);
    expect(peso[21]).toBeCloseTo(1 / 8);
  });
  it("consoante antes da tônica não pede rampa", () => {
    const peso = pesoDaCopia(40, 30, (k) => k !== 10 && k !== 11);
    expect(peso[9]).toBeCloseTo(1);
    expect(peso[12]).toBeCloseTo(1);
  });
});

describe("cópia de tom: limite e fim da afirmação", () => {
  const sr = 24000;
  const voz = (n: number, f: (i: number) => number) => {
    const x = new Float32Array(n);
    let fase = 0;
    for (let i = 0; i < n; i++) { fase += (2 * Math.PI * f(i)) / sr; x[i] = 0.3 * Math.sin(fase) + 0.15 * Math.sin(2 * fase) + 0.08 * Math.sin(3 * fase); }
    return x;
  };
  // uma consoante surda (silêncio) em 0,55–0,6 s, antes do acento em 0,62 s
  const comSurda = (x: Float32Array) => { x.fill(0, Math.round(0.55 * sr), Math.round(0.6 * sr)); return x; };
  const tokens = [..."aaaaaˈaa"], ini = [0, 3000, 6000, 9000, 12000, 14880, 16000, 20000];
  const st = (a: number, b: number) => 12 * Math.log2(a / b);
  it("sobe no máximo 2 semitons, mesmo com a frase sozinha 5 semitons acima", () => {
    const x = comSurda(voz(sr, () => 120)), fonte = comSurda(voz(sr, () => 120 * Math.pow(2, 5 / 12)));
    const fy = alturas(transferirTom(x, sr, ini, fonte, ini, tokens), sr, 120);
    expect(st(fy[60], 120)).toBeGreaterThan(1.5);
    expect(st(fy[60], 120)).toBeLessThan(2.4);
  });
  it("afirmação: da última palavra forte em diante fica o tom da frase com contexto; pergunta continua copiando", () => {
    const x = comSurda(voz(sr, () => 120)), fonte = comSurda(voz(sr, () => 120 * Math.pow(2, -4 / 12)));
    const fy = alturas(transferirTom(x, sr, ini, fonte, ini, tokens), sr, 120);
    expect(st(fy[60], 120)).toBeLessThan(-3); // antes: copia (4 semitons abaixo)
    expect(Math.abs(st(fy[150], 120))).toBeLessThan(0.5); // depois da surda: o tom de x
    const fp = alturas(transferirTom(x, sr, ini, fonte, ini, tokens, true), sr, 120);
    expect(st(fp[150], 120)).toBeLessThan(-3);
  });
});

describe("tom refeito (PSOLA)", () => {
  const sr = 24000;
  // pulsos da voz: um pulso por ciclo com ressonância (como a glote + o trato), rico em harmônicos
  const pulsos = (n: number, f0: number) => {
    const x = new Float32Array(n);
    for (let t0 = 0; t0 < n; t0 += sr / f0) for (let k = 0; k < 200 && t0 + k < n; k++) x[Math.floor(t0) + k] += Math.exp(-k / 40) * Math.sin((2 * Math.PI * 700 * k) / sr);
    return x;
  };
  it("descendo o tom, sai o tom pedido", () => {
    const x = pulsos(sr / 2, 126);
    const f0 = alturas(x, sr, 120);
    const y = mudarTom(x, sr, marcasDePeriodo(x, sr, f0, 120), () => 106, 0);
    const fy = Array.from(alturas(y, sr, 120)).slice(10, 90).filter((v) => v > 0).sort((a, b) => a - b);
    expect(fy[fy.length >> 1]).toBeGreaterThan(100);
    expect(fy[fy.length >> 1]).toBeLessThan(112);
  });
});

describe("tom do fim que se ouve", () => {
  const sr = 24000;
  const voz = (n: number, f: (i: number) => number) => {
    const x = new Float32Array(n);
    let fase = 0;
    for (let i = 0; i < n; i++) {
      fase += (2 * Math.PI * f(i)) / sr;
      x[i] = 0.3 * Math.sin(fase) + 0.15 * Math.sin(2 * fase) + 0.08 * Math.sin(3 * fase);
    }
    return x;
  };
  it("fim alto (lista que continua) fica perto da mediana; fim grave fica bem abaixo", () => {
    expect(fimAudivel(voz(sr, (i) => (i < 0.8 * sr ? 120 : 125)), sr)!).toBeGreaterThan(-1);
    expect(fimAudivel(voz(sr, (i) => (i < 0.8 * sr ? 120 : 70)), sr)!).toBeLessThan(-8);
  });
});

describe("tonicaNaUltima (pergunta)", () => {
  it.each([
    ["ˌeli estˌa?", "ˌeli estˈa?"],
    ["ˈisʊ ɛ?", "ˈisʊ ˈɛ?"],
    ["ˌeli foɪ?", "ˌeli fˈoɪ?"],
    ["tAŋ?", "tˈAŋ?"],
    ["ˌelis sɐ̃ʊ̃?", "ˌelis sˈɐ̃ʊ̃?"],
    ["seɾˌa?", "seɾˈa?"],
    ["ɛ ˈisʊ, nˌɐ̃ʊ̃ ɛ?", "ɛ ˈisʊ, nˌɐ̃ʊ̃ ˈɛ?"],
    ["i vosˈe?", "i vosˈe?"],
    ["mIs por kˈeˑ?ˑ", "mIs por kˈeˑ?ˑ"],
    ["vosˌe vˈAŋ ˌamɐ̃ɲˈɐ̃, nˈɛ?", "vosˌe vˈAŋ ˌamɐ̃ɲˈɐ̃, nˈɛ?"],
  ])("%s → %s", (de, para) => expect(tonicaNaUltima(de)).toBe(para));
});

describe("ehPerguntaAlternativa", () => {
  it.each([
    ["Você quer café ou chá?", true],
    ["A aula é hoje ou amanhã?", true],
    ["Você vai, ou fica?", true],
    ["Você vem ou não?", false],
    ["Ou você vem?", false],
    ["Você vem amanhã?", false],
    ["Onde fica a sala, a primeira ou a segunda?", false],
    ["Café ou chá.", false],
  ])("%s → %s", (f, esperado) => expect(ehPerguntaAlternativa(f as string)).toBe(esperado));
});

describe("ajustes de pergunta só na voz Santa", () => {
  it("Santa com a subida ligada: sim; outra voz ou subida desligada: não", () => {
    expect(perguntaDaSanta(VOZ_SANTA, 8)).toBe(true);
    expect(perguntaDaSanta("kokoro-alex", 8)).toBe(false);
    expect(perguntaDaSanta("piper-cadu", 8)).toBe(false);
    expect(perguntaDaSanta(VOZ_SANTA, 0)).toBe(false);
    expect(perguntaDaSanta(undefined, 8)).toBe(false);
  });
  it("o id existe no catálogo de vozes", async () => {
    const { VOZES } = await import("./catalogo");
    expect(VOZES.some((v) => v.id === VOZ_SANTA)).toBe(true);
  });
});

describe("pergunta aberta com preposição (só na voz Santa)", () => {
  it("reconhece as que começam por preposição, também depois de uma introdução", () => {
    for (const f of ["Por qual meio?", "E por qual meio?", "Para quem?", "Em qual dia?", "Com que direito?", "A que horas?", "Até quando?", "Desde quando você dança?", "Sobre o que falamos?", "Em quanto tempo fica pronto?", "Afinal, por quem você luta?"])
      expect(ehPerguntaComPreposicao(f), f).toBe(true);
  });
  it("não pega a de sim ou não", () => {
    for (const f of ["Para quem chegou agora, está claro?", "Até que enfim você veio?", "Por isso você foi?", "Com calma dá certo?", "Você sabe por qual meio?", "A quinta é livre?"])
      expect(ehPerguntaComPreposicao(f), f).toBe(false);
  });
});

describe("virgulaAuxiliar (pergunta longa)", () => {
  it.each([
    ["Você acha que a gente consegue terminar a coreografia inteira antes da apresentação de sábado?", "Você acha que a gente consegue terminar a coreografia inteira, antes da apresentação de sábado?"],
    ["Vocês conseguiram praticar a sequência completa em casa durante a semana?", "Vocês conseguiram praticar a sequência completa em casa, durante a semana?"],
    ["Será que a gente consegue ensaiar mais uma vez antes do intervalo?", "Será que a gente consegue ensaiar mais uma vez, antes do intervalo?"],
    ["Alguém pode me ajudar a guardar os colchonetes depois da aula?", "Alguém pode me ajudar a guardar os colchonetes, depois da aula?"],
    ["Você acha que a gente consegue terminar antes do fim?", "Você acha que a gente consegue terminar, antes do fim?"],
    ["Alguém pode me ajudar a guardar os colchonetes *depois da aula*?", "Alguém pode me ajudar a guardar os colchonetes, *depois da aula*?"],
    // ficam como estão
    ["Vocês sabem se o teatro vai estar aberto para o ensaio geral de sexta-feira?", null],
    ["Você prefere fazer o aquecimento agora ou depois da explicação dela?", null],
    ["Você chegou antes da aula?", null],
    ["Depois de tudo isso, você ainda quer ensaiar antes da apresentação?", null],
    ["Você consegue terminar a sequência antes da aula?", null],
    ["Vocês querem ensaiar a coreografia inteira de novo durante?", null],
  ])("%s", (de, para) => expect(virgulaAuxiliar(de as string)).toBe((para ?? de) as string));
});

describe("exclamação da voz Santa", () => {
  it.each([
    ["Que lindo!", true],
    ["Depois de identificar o acontecimento, e examinar sua interpretação, determine a conduta que melhor se adequar!", true],
    ["Que pena!…", true],
    ["Que pena...!", true],
    ["A apresentação foi *boa*!", true],
    ["A apresentação foi *boa!*", true],
    ['Ele gritou: "Socorro!"', true],
    ["Que lindo.", false],
    ["Ele veio?!", false],
    ["Ele veio!?", false],
    ["Você vai?", false],
    ["Que lindo", false],
    ["Que pena…", false],
  ])("%s → %s", (frase, sim) => expect(exclamacaoDaSanta(VOZ_SANTA, frase as string)).toBe(sim));
  it("outra voz ou voz não definida: não", () => {
    expect(exclamacaoDaSanta("kokoro-alex", "Que lindo!")).toBe(false);
    expect(exclamacaoDaSanta("piper-cadu", "Que lindo!")).toBe(false);
    expect(exclamacaoDaSanta(undefined, "Que lindo!")).toBe(false);
  });
});

describe("textoDaExclamacao (texto lido)", () => {
  it.each([
    ["Que pena…!", "Que pena!"],
    ["Que pena...!", "Que pena!"],
    ["Que pena!…", "Que pena!"],
    ["Que pena!...", "Que pena!"],
    ["Que *pena…*!", "Que *pena*!"],
    ["Ô José, venha cá!", "Oh José, venha cá!"],
    ["Ô de casa!", "Oh de casa!"],
    ["Ô, que beleza!", "Oh, que beleza!"],
    ["Venha cá, ô José!", "Venha cá, oh José!"],
    // ficam como estão
    ["Que lindo!", "Que lindo!"],
    ["Óculos novos!", "Óculos novos!"],
    ["Ônibus lotado!", "Ônibus lotado!"],
  ])("%s", (de, para) => expect(textoDaExclamacao(de)).toBe(para));
});
