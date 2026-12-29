// Regras de pronúncia aplicadas nos fonemas (IPA do espeak-ng pt-br) antes de virarem voz.
//
// Escala de vogais (nos termos do projeto):
//   lado "fechado"  → vogais átonas tendendo a  á é í ó ú  ([a] [ɛ] [i] [ɔ] [u])
//   lado "aberto"   → vogais átonas tendendo a  â ê î ô û  ([ɐ] [e] [ɪ] [o] [ʊ])
// (A gramática usa os nomes ao contrário: "é" é chamada de vogal aberta.)
// A sílaba tônica nunca muda, para não trocar uma palavra por outra.

export type Sotaque = "neutro" | "paulistano" | "carioca";

const VOGAL = "aeiouɐɛɔæyʊɪ";
const NASAL_SEG = "mnŋ";

const FECHADO: Record<string, string> = { e: "ɛ", o: "ɔ", ɐ: "a", ɪ: "i", ʊ: "u" };
const ABERTO: Record<string, string> = { ɛ: "e", ɔ: "o", a: "ɐ", i: "ɪ", u: "ʊ" };
const FINAL_FECHADO: Record<string, string> = { æ: "a", ɐ: "a", y: "i", ɪ: "i", ʊ: "u" };
const FINAL_ABERTO: Record<string, string> = { æ: "ɐ", a: "ɐ", y: "ɪ", i: "ɪ", u: "ʊ" };

/**
 * nivel: -2 a +2. Negativo = lado á/é/ó; positivo = lado â/ê/ô.
 * |1| mexe nas pretônicas (antes da tônica); |2| também nas vogais finais átonas.
 */
export function ajustarVogais(ipa: string, nivel: number): string {
  if (!nivel) return ipa;
  const troca = nivel < 0 ? FECHADO : ABERTO;
  const trocaFinal = nivel < 0 ? FINAL_FECHADO : FINAL_ABERTO;
  return ipa
    .split(" ")
    .map((palavra) => {
      const tonica = palavra.indexOf("ˈ");
      if (tonica < 0) return palavra; // monossílabo átono: não mexe
      const cs = [...palavra];
      // índice em caracteres (o spread separa diacríticos combinantes)
      const limite = [...palavra.slice(0, tonica)].length;
      for (let i = 0; i < limite; i++) {
        const c = cs[i];
        if (!VOGAL.includes(c)) continue;
        const prox = cs[i + 1] ?? "";
        const prox2 = cs[i + 2] ?? "";
        if (prox === "̃") continue; // vogal nasal
        if (NASAL_SEG.includes(prox) && prox && !(VOGAL + "ˈˌ").includes(prox2 || "#")) continue; // vogal + m/n + consoante
        if ("ɪʊjwIWA".includes(prox) && prox) continue; // ditongo
        if (troca[c]) cs[i] = troca[c];
      }
      if (Math.abs(nivel) >= 2) {
        // última vogal da palavra, se vier depois da tônica (vogal final átona)
        const ultimaTonica = cs.lastIndexOf("ˈ");
        for (let i = cs.length - 1; i > ultimaTonica + 1; i--) {
          if ("ˈˌ".includes(cs[i])) break;
          if (VOGAL.includes(cs[i])) {
            const prox = cs[i + 1] ?? "";
            if (prox !== "̃" && !"ɪʊjw".includes(prox || "#") && trocaFinal[cs[i]]) cs[i] = trocaFinal[cs[i]];
            break;
          }
        }
      }
      return cs.join("");
    })
    .join(" ");
}

/** r no fim da palavra, sem pausa, antes de palavra que começa por vogal ("dar o", "por uma", "falar é"). */
const R_ANTES_DE_VOGAL = /[rɾ](?= [ˈˌ]?[aeiouãẽĩõũɐɛɔæyʊɪAIOWYQ])/gu;

/**
 * Traços de sotaque nas consoantes. `ligarR` (carioca, só na voz Santa): o r do fim da palavra se liga à
 * vogal da palavra seguinte e sai batido ("dar o passo" [ˈdaɾ u]); antes de pausa ou consoante, aspirado.
 */
export function aplicarSotaque(ipa: string, sotaque: Sotaque, ligarR = false): string {
  if (sotaque === "neutro") return ipa;
  let f = ipa;
  if (sotaque === "carioca") {
    // s/z em fim de sílaba viram chiado: "mesmo" [ˈmeʒmu], "vocês" [voˈseʃ]
    // s/z no fim da palavra: chiado [ʃ] antes de pausa ou consoante surda, [ʒ] antes de consoante
    // sonora ("as visões" [aʒ viˈzõjʃ]) e [z] antes de vogal ("os amigos" [uz aˈmiɡuʃ])
    f = f.replace(/[sz](?=([ ,.!?;:…]|$))( ?)([ˈˌ]?)(.?)/g, (_m, _fim, espaco: string, marca: string, prox: string) => {
      const som = !espaco || !prox ? "ʃ" : /[aeiouɐɛɔæyʊɪAIOWYQ]/.test(prox) ? "z" : /[bdɡvmnlʒɾrxʎɲjw]/.test(prox) ? "ʒ" : "ʃ";
      return som + espaco + marca + prox;
    });
    f = f.replace(/s(?=[ptkfʃ])/g, "ʃ");
    f = f.replace(/[sz](?=[bdɡvmnlʒ])/g, "ʒ");
    // r em fim de sílaba aspirado: "porta" [ˈpɔχtɐ], "falar" [faˈlaχ]
    f = f.replace(/ɾə(?=[^aeiouɐɛɔæyʊɪAIOWỸˈˌ ])/g, "χ");
    // "\u0000" guarda o r ligado enquanto os outros são aspirados
    if (ligarR) f = f.replace(R_ANTES_DE_VOGAL, "\u0000");
    f = f.replace(/[rɾ](?=[ ,.!?;:…]|$)/g, "χ").replaceAll("\u0000", "ɾ");
  } else if (sotaque === "paulistano") {
    // r em fim de sílaba batido, sem a vogal de apoio: "porta" [ˈpɔɾtɐ], "falar" [faˈlaɾ]
    f = f.replace(/ɾə(?=[^aeiouɐɛɔæyʊɪAIOWỸˈˌ ])/g, "ɾ");
    f = f.replace(/r(?=[ ,.!?;:…]|$)/g, "ɾ");
  }
  return f;
}

// ------------------------------------------------------------------ pronúncia brasileira

const MARCA = "ˈˌ";
const OCLUSIVA = "pbtdkɡfv"; // consoantes que, no Brasil, ganham um [i] de apoio quando ficam sem vogal
const LIQUIDA = "ɾrljw"; // "pr", "bl", "tr", "qu"… são encontros normais: não ganham [i]
const FIM = " ,.!?;:…";
const ehVogal = (c: string | undefined) => !!c && VOGAL.includes(c);

/** Próximo caractere que não é marca de acento. */
function proximoSom(cs: string[], i: number): string | undefined {
  let k = i + 1;
  // marcas de acento e de duração não são sons
  while (k < cs.length && (MARCA.includes(cs[k]) || cs[k] === EXTRACURTO || cs[k] === MEIO_LONGO || cs[k] === MEIO_CURTO || cs[k] === DOBRO || cs[k] === DURACAO_NORMAL)) k++;
  return cs[k];
}

export interface TracoPortugal {
  traco: string;
  exemplos: string[];
}

/** Aponta, nos fonemas, os traços que puxam a fala para o português de Portugal. */
export function tracosDePortugal(ipa: string): TracoPortugal[] {
  const achados: Record<string, Set<string>> = {};
  const marcar = (t: string, ex: string) => (achados[t] ??= new Set()).add(ex);
  for (const palavra of ipa.split(" ")) {
    const p = palavra.replace(/[,.!?;:…]+$/, "");
    if (/ɾə[^aeiouɐɛɔæyʊɪˈˌ]/.test(p)) marcar("vogal escura de apoio depois do r (\"pɔɾəta\")", p);
    if (/ɨ/.test(p)) marcar("vogal reduzida [ɨ]", p);
    const cs = [...p];
    cs.forEach((c, i) => {
      if (!OCLUSIVA.includes(c)) return;
      const prox = proximoSom(cs, i);
      if (c === "t" && prox === "ʃ") return;
      if (c === "d" && prox === "ʒ") return;
      if (prox === undefined || (!ehVogal(prox) && !LIQUIDA.includes(prox) && prox !== "̃")) marcar("consoante sem vogal de apoio (\"ritmo\", \"pneu\")", p);
    });
    if (/l(?=$|[^aeiouɐɛɔæyʊɪjˈˌ])/.test(p)) marcar("l velar em fim de sílaba (\"sol\")", p);
    const t = p.indexOf("ˈ");
    if (t > 0 && /ɐ(?!̃)/.test(p.slice(0, t))) marcar("vogal reduzida antes da tônica (\"ɐcɐbar\")", p);
  }
  return Object.entries(achados).map(([traco, ex]) => ({ traco, exemplos: [...ex].slice(0, 4) }));
}

/**
 * Tira os traços do português de Portugal e define melhor as sílabas, como no Brasil.
 * nivel 1: sem vogal escura depois do r, [i] de apoio nas consoantes soltas ("ritmo" → "hitʃimu"),
 *          l de fim de sílaba como [ʊ], vogais pretônicas plenas.
 * nivel 2: além disso, marca cada sílaba antes da tônica com acento secundário (fala mais silabada).
 */
/**
 * Índices das palavras (nos fonemas) que vêm de uma palavra escrita com "lh".
 * O gerador escreve o lh como "l" + "j" (duas consoantes, ~175 ms) — o mesmo que "li" de "família".
 * Só dá para separar os dois olhando a escrita. Se as palavras não se alinharem uma a uma
 * (números por extenso, hífens), nada é marcado.
 */
function palavrasEscritas(fonemas: string[], texto?: string): Map<number, string> {
  const mapa = new Map<number, string>();
  if (!texto) return mapa;
  const escritas = texto.trim().split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w));
  const idx = fonemas.map((f, i) => (/[^\s,.!?;:…]/u.test(f) ? i : -1)).filter((i) => i >= 0);
  if (escritas.length !== idx.length) return mapa;
  escritas.forEach((w, k) => mapa.set(idx[k], w));
  return mapa;
}

/** Acentos secundários antes da tônica, conforme o tamanho da palavra (ver pronunciaBrasileira). */
export function ritmoPretonicas(p: string): string {
  const t = p.indexOf("ˈ");
  if (t <= 0) return p;
  const semMarcas = [...p.slice(0, t).replace(/ˌ/g, "")];
  const antes = semMarcas;
  const nucleos: number[] = [];
  for (let i = 0; i < antes.length; i++) {
    let k = i - 1;
    while (k >= 0 && antes[k] === "\u0303") k--;
    if (ehVogal(antes[i]) && !ehVogal(antes[k])) nucleos.push(i);
  }
  // Palavra curta: fica como o gerador fez. Sem o acento secundário a 1ª vogal saía abafada
  // ("li-mites" com o l parecendo prolongado, "de-cisiva" sem o ê), então ele foi mantido.
  if (nucleos.length < 3) return p;
  for (const i of nucleos.slice(0, -1).reverse()) antes.splice(i, 0, "ˌ");
  return antes.join("") + p.slice(t);
}

/**
 * "i" antes de "z" e antes da tônica (visão, visita, decisão, decisiva): o Kokoro o faz abafado, entre
 * "i" e "é" ("vésão"). Seguido da semivogal [j] ele sai como "i" claro: no envelope espectral, comparado
 * com as tônicas i/ê/é da mesma voz, "visão" vai de neutro (−0,01) para o lado do i (+0,16 a +0,19).
 * - Quando o "i" não é a 1ª sílaba, ele leva também o acento secundário: o modelo encurta o s e o i e a
 *   sílaba volta ao tamanho original ("de-ci-são": "ci" 225 → 200 ms, como sem a correção; palavra 507 ms).
 * - A semivogal sai marcada como extracurta ([j̆]): o motor a reduz a 25 ms (era 75–91 ms, e o "i" + [j]
 *   ficava 2 a 3 vezes mais longo que a vogal tônica: "deciii-são", "viii-são"). O i continua claro
 *   (+0,10 a +0,24) e a sílaba fica do tamanho que tinha sem a correção, ou menor.
 * - Palavra longa (3 ou mais sílabas antes da tônica: civilização, visibilidade): fica sem a semivogal.
 *   Ali as sílabas do meio já são curtas e por igual ("ci" 125, "vi" 125, "li" 125 ms); com o [j] o "li"
 *   ia a 150 ms e se destacava.
 */
/**
 * "che" átono de "cheg-" (chegou, chegar, chegada, chegamos, chegaram, cheguei): na sílaba átona a Santa
 * faz o mesmo som para "e" e "é", e no fim da frase ele sai aberto ("ché-gou", como no Nordeste): F1
 * 585–618 Hz, no nível do é tônico (569–584) e acima do ê tônico (525–552). Em São Paulo e no Rio é
 * "chê" (ou "chi" na fala rápida). Com um i extracurto depois do e (como em "extremo" → "trê") o F1
 * cai para 512 Hz, abaixo do ê de referência, sem soar "chei". O e tônico ("chego", "chega") não muda.
 */
export function cheFechado(p: string, escrita = ""): string {
  const w = escrita.toLowerCase().replace(/[^\p{L}]/gu, "");
  if (!/^cheg/u.test(w)) return p;
  return p.replace(/^(ʃˌ?)e(?=ɡ)/u, `$1e${SEM_FUSAO}ɪ${EXTRACURTO}`);
}

/**
 * Prefixo "auto-" (autodomínio, autocontrole, autoridade, autoconhecimento): no Brasil só o "au" leva o
 * acento secundário ("àu-to-do-MÍ-nio"). O ritmo das pretônicas marcava também o "to", e ele virava o
 * pico de tom da palavra (+5,7 semitons, acima do "au" com +4,7): "AU-TÔ-domínio", como duas palavras.
 * Sem a marca o "to" fica abaixo do "au" (+3,1) e o tom segue para a tônica. "autônomo" (tônica no
 * "tô") não muda.
 */
export function autoSoNoAu(p: string, escrita = ""): string {
  if (!/^auto/iu.test(escrita.replace(/^[^\p{L}]+/u, ""))) return p;
  return p.replace(/^(ˌ?aʊt)ˌ(o)/u, "$1$2");
}

/**
 * "-vel"/"-el" átono no fim da palavra (automóvel, possível, nível, incrível, túnel): no Brasil é
 * "veu", com e fechado ([ˈmɔ.vew]); em Portugal é "vél", aberto e com l escuro ([ˈmɔ.vɛɫ]). O gerador
 * dá o "é" de Portugal. Na voz Santa o e fechado baixa o F1 em 40–60 Hz. A tônica fica aberta
 * ("papel", "hotel": pɐpˈɛʊ).
 */
export function elAtonoFechado(p: string): string {
  const m = /([^ˈˌ\u0303])ɛʊ([szʃʒ]?[,.!?;:…]*)$/u.exec(p);
  if (!m || p.lastIndexOf("ˈ") < 0 || p.lastIndexOf("ˈ") > m.index) return p;
  return p.slice(0, m.index) + m[1] + "eʊ" + m[2];
}

/**
 * "a" final átono depois de d ou t (ligada, chegada, tomada, nada, vida, lata, festa, curtidas): a Santa
 * fazia um [ə] fechado (F1 365–400 Hz no meio da frase, perto do [ɨ]) e, no fim da frase, o som
 * quase sumia (15–30 ms de vogal). O ouvido brasileiro completa um d ou t solto com "i": "ligadi",
 * "chegadi", "lati". Com o [a] do modelo o F1 sobe para 450–650 Hz (o "a" fraco de São Paulo e do Rio,
 * ainda abaixo do á tônico) e, no fim da frase ("." ou "!"), a vogal e o ponto 50% mais longos deixam
 * a vogal soar 45–210 ms (110 ms na mediana; antes 25–60 ms). O ponto com o dobro sozinho rendia pouco
 * (25–40 ms em "ligada"), e vogal com o dobro passava de 300 ms ("ligadaa"). A tônica não muda ("está", "até"); "da" e "ta" sem acento ficam como estão;
 * na pergunta só a vogal muda (o fim da pergunta tem a subida própria).
 */
export function aFinalDepoisDeDental(p: string, longo: string = MEIO_LONGO): string {
  const m = /([dt])[æɐ](?!\u0303)([szʃʒ]?)([,.!?;:…]*)$/u.exec(p);
  if (!m) return p;
  const tonica = p.lastIndexOf("ˈ");
  if (tonica < 0 || tonica > m.index) return p;
  if (!m[2] && /^[.!]+$/u.test(m[3])) return p.slice(0, m.index) + m[1] + "a" + longo + m[3] + longo;
  return p.slice(0, m.index) + m[1] + "a" + m[2] + m[3];
}

/** Sinal de som extracurto do alfabeto fonético; o motor do Kokoro encurta o som anterior. */
export const EXTRACURTO = "\u0306";
/** Sinal de som meio longo do alfabeto fonético; o motor do Kokoro alonga o som anterior em 50%. */
export const MEIO_LONGO = "\u02D1";
/** Marca interna (sinal de "menos"): o motor do Kokoro reduz o som anterior à metade. */
export const MEIO_CURTO = "\u02D7";
/** Marca interna (dois-pontos elevado): o motor do Kokoro dobra a duração do som anterior. */
export const DOBRO = "\u02F8";
/** Marca interna: o som anterior fica com a duração do modelo, sem os controles (ex.: "Duração do l"). */
export const DURACAO_NORMAL = "\u02ED";

/** Separa dois sons para o Kokoro não juntá-los num ditongo (não vai para o modelo). */
export const SEM_FUSAO = "\u200C";

/**
 * "ê" fechado onde a voz abria (pedido para São Paulo e Rio). Medido com o Praat (F1 baixo e F2 alto = ê;
 * F1 alto e F2 baixo = é), média de 3 frases × 4 personas; referências da mesma voz: ê de "medo"
 * F1 377 / F2 1675, é de "pedra" 488 / 1565.
 * - "extremo(s)", "extrema(s)": o "trẽ" ficava no meio (421 / 1596, F2 do lado do é: "tré"). Com um "i"
 *   extracurto depois do e ("trêmo"): 380 / 1696, igual ao ê de referência.
 * - "expectativa(s)": o "pec" começava aberto (ataque 492 / 1616, "péc"). Sem o acento secundário
 *   ele começa e fica fechado (460 / 1665, média 369 / 1756).
 *   Ainda soava "expéctativas": com o k fechando a sílaba, a voz abre o "e" (como no inglês "expect").
 *   Entre o e fechado de "resultado" (0) e o é de "eram" (1) ele ficava em 0,69; nas vozes do Phonon,
 *   treinadas no Brasil, 0,15 a 0,44. Um apoio extracurto depois do k tira o k do fim da sílaba: 0,16,
 *   com o k solto como antes (32 dB acima do silêncio, nas 4 ocorrências medidas) e sem vogal entre o
 *   k e o t. Com [ɪ] no lugar do e, ou acento secundário em "pec", o k ficava preso em parte das vezes
 *   (1–3 dB: "expe-tativas"). Em "expectante" o k prendeu numa das ocorrências e a palavra fica como está.
 */
export function eFechadoPedido(p: string, escrita: string): string {
  const w = escrita.toLowerCase().replace(/[^\p{L}]/gu, "");
  if (/^extrem[oa]s?$/u.test(w)) return p.replace(/ˈe\u0303?(?=m)/u, `ˈe${SEM_FUSAO}ɪ${EXTRACURTO}`);
  if (/^expectativas?$/u.test(w)) return p.replace("pˌek", "pek").replace("pekt", `peky${EXTRACURTO}t`);
  return p;
}

/**
 * Voz Santa, pedido de 29/12/2026:
 * - "grego", "gregos": o fonema já é [e], mas em "entre gregos e romanos" a voz abria ("grégos", F1 540 Hz
 *   no meio da vogal; o ê da mesma voz fica perto de 380 e o é perto de 500). Com o "i" extracurto depois
 *   do e, como em "extremo", o F1 cai para 434–462 Hz, sem soar "grei".
 * - "voz": sem o "i" antes do s final ("vóiz"). O "ó" fica aberto e estável até o s (F1 500–536 Hz).
 */
export function gregosEVozDaSanta(p: string, escrita: string): string {
  const w = escrita.toLowerCase().replace(/[^\p{L}]/gu, "");
  if (/^gregos?$/u.test(w)) return p.replace(/ˈe(?=ɡ)/u, `ˈe${SEM_FUSAO}ɪ${EXTRACURTO}`);
  if (w === "voz") return p.replace(/ˈɔɪ(?=[szʃʒ])/u, "ˈɔ");
  return p;
}

/**
 * "sozinho" com o "ó" aberto de "só", como em São Paulo e no Rio ("sòzinho"). O gerador escreve o "o"
 * fechado com acento secundário, que o modelo faz quase "u" ("suzinho"): F1 398 Hz, entre o u de
 * "tudo" (261–307) e o ô de "todos"/"corpo" (469–504). Aberto e sem o secundário: F1 524 Hz, o ó de
 * "só" (546). Escrever "sòzinho" não muda nada no gerador, e "sózinho" muda a sílaba forte.
 */
export function oAbertoDeSozinho(p: string, escrita: string): string {
  const w = escrita.toLowerCase().replace(/[^\p{L}]/gu, "");
  if (/^s[oò]zinh[oa]s?$/u.test(w)) return p.replace(/^sˌ?o(?=z)/u, "sɔ");
  return p;
}

/**
 * lh no Kokoro: o som de lh do modelo ([ʎ]) soa como "i" ("escôias", "trabaio"). Pedido: l audível + i
 * ("escôlias", "trabalio"). Fica [l] + semivogal [j], com o l na duração do modelo: o controle
 * "Duração do l" (curto, 25 ms) o deixaria inaudível. As outras regras trabalham com o [ʎ] e a troca é
 * feita no fim. Na Piper o [ʎ] fica como está.
 */
export function lhComLAudivel(p: string): string {
  return p.replace(/ʎ/gu, `l${DURACAO_NORMAL}j`);
}

/**
 * "vol" da sílaba forte fica aberto ("vól") quando a sílaba seguinte da mesma palavra tem vogal aberta
 * (a, é, ó): "revolta", "revoltas", "envolta", "volta". Nos outros casos fica como estava ("revolto",
 * "envolto"). Também sempre aberto, a pedido: "volto", "volte(s)", "voltem", "revolve(m)". Pedido para São Paulo e Rio.
 * O "ó" seguido do "u" (o l do fim da sílaba) ora abre, ora fecha, conforme a frase (abertura do o de
 * 347 a 540 Hz em 5 frases × 4 personas). Com um "á" de fundo extracurto entre eles e o "u" pela metade,
 * fica aberto em todas (média 478, contra 368 do "ô") e a sílaba não cresce (220 ms; antes 229).
 */
const VOL_SEMPRE_ABERTO = /^(volto|volte|voltes|voltem|revolve|revolvem)$/u;

export function volAberto(p: string, escrita = ""): string {
  const aberto = `vˈɔɑ${EXTRACURTO}ʊ${MEIO_CURTO}`;
  const w = escrita.toLowerCase().replace(/[^\p{L}]/gu, "");
  if (VOL_SEMPRE_ABERTO.test(w)) return p.replace(/vˈ[oɔ][ʊl](?=[^aeiouɐɛɔæyʊɪAIOWYQ\u0303ˈˌ,.!?;:…])/u, aberto);
  return p.replace(/vˈ[oɔ][ʊl](?=[^aeiouɐɛɔæyʊɪAIOWYQ\u0303ˈˌ,.!?;:…]+[aæɐɛɔ])/u, aberto);
}

/**
 * "ói" da sílaba forte (estoico, heroico, joia, herói): o ditongo vira um som só do modelo, e a abertura
 * do "ó" muda com a persona. No laboratório ele soava aberto; nas personas do app, quase como o "ôi"
 * fechado (comparando o início da vogal com "ó" e "ô" da mesma voz: +0,15 no laboratório, +0,08 a +0,11
 * nas personas, +0,08 a +0,10 no "ôi"). Escrito como "ó" meio longo + "i", ele fica aberto em todas:
 * +0,17 a +0,29.
 * Antes de consoante ("estoico", "heroico") isso ainda não bastava: o som de cada símbolo sai um símbolo
 * antes, então o "ó" toca no lugar do acento e o tempo dado ao "ó" vai quase todo para a passagem até o
 * "i". Em "conteúdos estoicos" o ditongo durava 130 ms, começava com a boca no nível do "o" fechado de
 * "você" e só ficava 80 ms aberto (Phonon: 215–230 ms, 115–170 ms aberto) — soava "estôico". Um "á" de
 * fundo extracurto entre o "ó" e o "i" (extracurto) segura a boca aberta: 170 ms, 125 ms aberto, pico
 * 578 Hz contra 541 do "ó" de "nosso" (sem chegar ao "á": o "á" inteiro levava a 691 Hz).
 * Só no Kokoro; "estoicismo" (sem força no "oi") não muda.
 */
export function oiAbertoTonico(p: string): string {
  return p
    .replace(/ˈɔɪ(?=[^aeiouɐɛɔæyʊɪAIOWYQ\u0303ˈˌ,.!?;:…])/u, `ˈɔ${MEIO_LONGO}ɑ${EXTRACURTO}ɪ${EXTRACURTO}`)
    .replace(/ˈɔɪ/u, `ˈɔ${MEIO_LONGO}ɪ`);
}

export function iAntesDeZ(p: string): string {
  const t = p.indexOf("ˈ");
  if (t <= 0) return p;
  const antes = [...p.slice(0, t)];
  const nucleos: number[] = [];
  for (let i = 0; i < antes.length; i++) {
    let k = i - 1;
    while (k >= 0 && antes[k] === "\u0303") k--;
    if (ehVogal(antes[i]) && !ehVogal(antes[k])) nucleos.push(i);
  }
  if (nucleos.length >= 3) return p;
  const out: string[] = [];
  for (let i = 0; i < antes.length; i++) {
    if (antes[i] === "i" && antes[i + 1] === "z" && nucleos.includes(i)) {
      if (i !== nucleos[0] && out[out.length - 1] !== "ˌ") out.push("ˌ");
      out.push("i", "j", EXTRACURTO);
      continue;
    }
    out.push(antes[i]);
  }
  return out.join("") + p.slice(t);
}

/**
 * "a" final engolido antes de crase (à, às, àquele, àquela, àquilo): o gerador junta as duas vogais e
 * tira o "a" da palavra ("ligada à" → "ligad àː", "casa à" → "kaz àː", "porta à" → "port àː"). Com a
 * palavra terminando em consoante, a vogal de apoio do Brasil entra no lugar ("ligadji à", "portchi à",
 * "nunqui à"): medido em "A ação está ligada à responsabilidade", 90 ms de [i] (F1 ~300 Hz, F2 ~1940 Hz)
 * entre o d e o à. A vogal volta ("ligada à") e, na voz Kokoro, o à perde o acento secundário: com ele
 * a segunda vogal sumia quase toda (10 ms de [a]); sem ele são 110 ms de [a] (F1 ~600 Hz). Em São Paulo
 * e no Rio as duas vogais se fundem num "a" só, um pouco mais longo ("ligadá responsabilidade").
 */
function vogalAntesDeCrase(palavras: string[], escritas: Map<number, string>, kokoro: boolean): void {
  for (let i = 0; i + 1 < palavras.length; i++) {
    const e = (escritas.get(i) ?? "").toLowerCase().replace(/[^\p{L}]/gu, "");
    const crase = /^à/iu.test((escritas.get(i + 1) ?? "").replace(/^[^\p{L}]+/u, "")) || /^ˌ?aː/u.test(palavras[i + 1]);
    if (!/a$/u.test(e) || !crase) continue;
    if (/[aeiouɐɛɔæyʊɪ\u0303][,.!?;:…]*$/u.test(palavras[i].normalize("NFD"))) continue;
    palavras[i] = palavras[i].replace(/([,.!?;:…]*)$/u, "æ$1");
    if (kokoro) palavras[i + 1] = palavras[i + 1].replace(/^ˌ/u, "");
  }
}

/**
 * "por que" (pergunta, "pelo qual"): no Brasil o "que" é átono e fechado em [i], "purki" / "porki".
 * O gerador fazia [ke] ("por kê" sem força, F1 380–430 Hz); com [i] o F1 fica em 300–380 Hz e o F2 sobe
 * 250–300 Hz. "por quê" (com acento, força no "quê") continua [ke] tônico.
 */
function queDoPorQue(palavras: string[], escritas: Map<number, string>, kokoro: boolean, longo: string = MEIO_LONGO): void {
  for (let i = 0; i < palavras.length; i++) {
    const e = (escritas.get(i) ?? "").toLowerCase().replace(/[^\p{L}]/gu, "");
    const a = (escritas.get(i - 1) ?? "").toLowerCase().replace(/[^\p{L}]/gu, "");
    if (e === "que" && a === "por") palavras[i] = palavras[i].replace(/^ke(?=[,.!?;:…]*$)/u, "ki");
    // "por quê" / "porquê" no fim da frase: o "quê" caía na descida final e ficava 9–15 dB mais fraco
    // que o "por" ("PÓR-que"); com a vogal e a pontuação 50% mais longas, 1–4 dB (como em "ligada.")
    if (kokoro && ((e === "quê" && a === "por") || e === "porquê"))
      palavras[i] = palavras[i].replace(/kˈe([.!?…]+)$/u, `kˈe${longo}$1${longo}`);
  }
}

export function pronunciaBrasileira(ipa: string, nivel: number, texto?: string, opcoes: { kokoro?: boolean; fimLongo?: boolean; voz?: string } = {}): string {
  if (nivel < 1) return ipa;
  const palavras = ipa.split(" ");
  const escritas = palavrasEscritas(palavras, texto);
  vogalAntesDeCrase(palavras, escritas, !!opcoes.kokoro);
  queDoPorQue(palavras, escritas, !!opcoes.kokoro, opcoes.fimLongo ? DOBRO : MEIO_LONGO);
  return palavras
    .map((palavra, i) => {
      const escrita = escritas.get(i) ?? "";
      // lh: uma consoante só ([ʎ], ~110 ms), e não "l" + "j" ("fil-lio"), como em São Paulo e no Rio
      if (/lh/i.test(escrita)) palavra = palavra.replace(/lj/g, "ʎ");
      let p = palavra.replace(/ɾə(?=[^aeiouɐɛɔæyʊɪAIOWˈˌ ,.!?;:…])/g, "ɾ").replace(/ɨ/g, "i");
      // Vogal final antes de palavra que começa com vogal: o gerador a transforma em semivogal
      // ("processo econômico" → "processw econômico"), o que soa como a vogal engolida de Portugal.
      // No Brasil ela continua sendo vogal: "processu econômico", "duranchi o".
      // preposição "de": em São Paulo e no Rio soa mais perto de "dê" do que de "dji" ("de repente")
      if (/^dʒ[yj]([,.!?;:…]*)$/u.test(p)) p = p.replace(/^dʒ[yj]/u, "de");
      // a conjunção "e" (escrita "i" pelas exceções) não leva acento: "álcool e, numa frase"
      if (/^ˈi[,.!?;:…]*$/u.test(p)) p = p.slice(1);
      p = p.replace(/([^aeiouɐɛɔæyʊɪAIOWYQ̃ˈˌjw])w([,.!?;:…]*)$/u, "$1ʊ$2").replace(/([^aeiouɐɛɔæyʊɪAIOWYQ̃ˈˌjw])j([,.!?;:…]*)$/u, "$1y$2");
      // vogais antes da tônica: plenas ([ɐ] e [æ] sem nasal viram [a]: "anexo", "jamais", "Amazônia")
      const t = p.indexOf("ˈ");
      if (t > 0) p = p.slice(0, t).replace(/[ɐæ](?!̃)/g, "a") + p.slice(t);
      // Tônica antes de m, n ou nh fica anasalada, como em São Paulo e no Rio ("cẽna", "sõnu", "econõmico").
      // Em Portugal ela é oral. O [a] o gerador já anasala ("cama").
      p = p.replace(/ˈ([eiou])(?=(?:[mnɲ])(?:j)?[aeiouɐɛɔæyʊɪ])/u, "ˈ$1\u0303");
      // Hiato antes da tônica: "ci-ên-cia", "pa-ci-ên-cia", "ex-pe-ri-ên-cia" (o gerador junta "ciên-cia",
      // como em Portugal). O "lj" (som de lh) fica como está.
      p = p.replace(/([^aeiouɐɛɔæyʊɪlˈˌ])jˈ/gu, "$1iˈ");
      // antes do "i" de "nós" → "nóis" (abaixo), que fica como já estava
      // vale também para "estoico(s)"/"estoica(s)" na voz Santa: com o som único do modelo (exceção de
      // 14/12/2026, retirada em 19/12/2026) o "ói" saía quase sempre "ôi" (ver README, "estoico")
      if (opcoes.kokoro) p = oiAbertoTonico(p);
      // "i" antes do s final da sílaba forte: "três" → "treis", "nós" → "nóis", "faz" → "faiz";
      // "mas" → "mais". Em Portugal não existe esse "i".
      p = p.replace(/ˈ([aeɛoɔu])([szʃʒ])([,.!?;:…]*)$/u, "ˈ$1ɪ$2$3").replace(/^ma([szʃʒ])([,.!?;:…]*)$/u, "maɪ$1$2");
      // Ritmo das sílabas antes da tônica (medido nas durações do modelo):
      // - palavra curta (até 2 sílabas antes da tônica): o acento secundário do gerador deixava a
      //   1ª sílaba mais longa que a tônica ("DE-cisiva" 1,25×, "LI-mite" 0,88×); sem ele, 1,00× e 0,67×.
      // - palavra longa (3 ou mais): o meio era espremido ("responsab'lidade", 0,29× da tônica);
      //   marcando as pretônicas, menos a vizinha da tônica, o mínimo sobe para 0,43×.
      // - advérbio em -mente: o gerador já põe o secundário na sílaba forte da base ("RA-pida-MEN-te");
      //   marcar todas as pretônicas fazia "ra-PI-da-mente".
      const advMente = /mente[,.!?;:…]*$/iu.test(escrita);
      if (nivel === 1 && t > 0 && !advMente) p = ritmoPretonicas(p);
      p = autoSoNoAu(p, escrita);
      if (opcoes.kokoro && t > 0) p = iAntesDeZ(p);
      // depois do ritmo das pretônicas, que é quem põe o acento secundário em "pec"
      if (opcoes.kokoro) p = eFechadoPedido(p, escrita);
      if (opcoes.kokoro) p = oAbertoDeSozinho(p, escrita);
      if (opcoes.kokoro) p = cheFechado(p, escrita);
      if (opcoes.voz === "pm_santa") p = gregosEVozDaSanta(p, escrita);
      if (opcoes.kokoro) p = lhComLAudivel(p);
      if (opcoes.kokoro) p = volAberto(p, escrita);
      if (opcoes.kokoro) p = elAtonoFechado(p);
      if (nivel >= 2 && t > 0) {
        const xs = [...p];
        const tonica = xs.indexOf("ˈ");
        const res: string[] = [];
        for (let i = 0; i < xs.length; i++) {
          const c = xs[i];
          if (ehVogal(c) && i < tonica && !MARCA.includes(xs[i - 1] ?? "") && !ehVogal(xs[i - 1]) && !"ɪʊ".includes(c)) res.push("ˌ");
          res.push(c);
        }
        p = res.join("");
      }
      const cs = [...p];
      const out: string[] = [];
      for (let i = 0; i < cs.length; i++) {
        const c = cs[i];
        const prox = proximoSom(cs, i);
        // l de fim de sílaba → [ʊ] ("sol" [sɔʊ])
        if (c === "l" && ehVogal(cs[i - 1]) && (prox === undefined || FIM.includes(prox) || (!ehVogal(prox) && prox !== "j" && prox !== "̃"))) {
          out.push("ʊ");
          continue;
        }
        out.push(c);
        if (!OCLUSIVA.includes(c)) continue;
        if ((c === "t" && prox === "ʃ") || (c === "d" && prox === "ʒ")) continue;
        const solta = prox === undefined || FIM.includes(prox) || (!ehVogal(prox) && !LIQUIDA.includes(prox) && prox !== "̃");
        if (!solta) continue;
        // c mudo antes de t: "intelec-to", "aspec-to", "pac-to" (sem o "ki" de apoio, que soava "intelé-qui-to")
        if (c === "k" && prox === "t") continue;
        // x de "ks" sem vogal de apoio: "fixar" virava "fi-ki-sar". Antes da tônica, ou depois de um i,
        // o modelo estica o [y] curto até uma sílaba inteira (50–68 ms de [i] em "fixar", "fixo", "axila");
        // sem ele o k continua audível (explosão antes do s) e "táxi"/"boxe" quase não mudam (já eram 20–28 ms).
        if (c === "k" && prox === "s") continue;
        // [i] de apoio; t e d viram [tʃ] [dʒ] antes dele, como em "ritmo" e "advogado".
        // Depois das outras consoantes o apoio é curto ("táxi" → "ták(i)si", "pneu" → "p(i)neu"):
        // com o [i] cheio a palavra ganhava uma sílaba inteira (+105 ms, "tá-qui-ssi").
        if (c === "t") out.push("ʃ");
        if (c === "d") out.push("ʒ");
        out.push(c === "t" || c === "d" ? "i" : "y");
      }
      p = out.join("");
      // e final átono como [i] cheio ("deles" → "delis", "naquele" → "naqueli"). Com o [y] reduzido
      // a vogal quase some e o l fica sobrando ("del-les"), como no português de Portugal.
      if (/[ˈˌ]/u.test(p)) p = p.replace(/y([szʃʒ]?)([,.!?;:…]*)$/u, "i$1$2");
      if (opcoes.kokoro) p = aFinalDepoisDeDental(p, opcoes.fimLongo ? DOBRO : MEIO_LONGO);
      return p;
    })
    .join(" ");
}

// ------------------------------------------------------------------ exceções de pronúncia

/**
 * Palavras que o gerador de fonemas pronuncia como em Portugal (vogal tônica aberta/fechada trocada).
 * A correção é feita na escrita, antes dos fonemas: o acento força a vogal do Brasil.
 * Para incluir uma palavra, acrescente aqui a forma escrita com o acento da pronúncia brasileira.
 */
export const EXCECOES_BR: Record<string, string> = {
  controle: "contrôle",
  controles: "contrôles",
  autocontrole: "autocontrôle",
  autocontroles: "autocontrôles",
  descontrole: "descontrôle",
  descontroles: "descontrôles",
  molho: "môlho",
  olho: "ôlho",
  zelo: "zêlo",
  zelos: "zêlos",
  seca: "sêca",
  secas: "sêcas",
  // sem acento o gerador põe a força no fim ("ta-XI")
  taxi: "táxi",
  taxis: "táxis",
  // o gerador tira a força de "tenho" e "tinha" ("tenhu", sem o "e" nasal de São Paulo e do Rio;
  // em Portugal é "tânhu"); com o acento a sílaba forte volta e fica nasal: "tẽnhu", "tĩnha"
  tenho: "tênho",
  tinha: "tínha",
  tinham: "tínham",
  // "torre" tem o fechado (no Brasil e em Portugal); no começo da frase o gerador abria ("Tórre alta").
  // "topo" fica de fora: depois de artigo o gerador já fecha ("o tôpo"), e o verbo é aberto ("eu tópo").
  torre: "tôrre",
  // a conjunção "e" é sempre [i]; antes de vírgula o gerador lia "é"
  e: "i",
  // "porque" no Brasil tem a força no "que" ("por-QUÊ", como "porquê" e "por quê"); o gerador fazia
  // "PÓR-ki", a forma de Portugal (1ª sílaba 4–12 dB mais forte, "que" em [i])
  porque: "porquê",
};

/**
 * Verbos escritos como substantivos da lista: no Brasil o substantivo é fechado ("o ôlho", "a sêca") e o
 * verbo é aberto ("eu ólho", "ele séca"). Só depois de pronome ou de "não", onde a palavra é verbo.
 */
const VERBOS_ABERTOS: Record<string, string> = { controle: "contróle", molho: "mólho", olho: "ólho", seca: "séca", zelo: "zélo" };
const ANTES_DE_VERBO = /(?<![\p{L}])((?:eu|ele|ela|você|quem|não|me|te|se|lhe)\s+)(controle|molho|olho|seca|zelo)(?![\p{L}])/giu;

/** Troca as palavras da lista de exceções, mantendo maiúsculas. */
export function ortografiaBrasileira(texto: string): string {
  const t = porqueDePergunta(texto).replace(ANTES_DE_VERBO, (_m, antes: string, verbo: string) => antes + trocarPalavras(verbo, VERBOS_ABERTOS));
  return trocarPalavras(t, EXCECOES_BR);
}

/**
 * Voz Santa: o substantivo "desprezo" é fechado ("desprêzo") e o verbo é aberto ("eu desprézo"). O gerador
 * só fecha depois de artigo; em "foi desprezo" ele lia o verbo. Fecha a palavra, menos onde ela é ou pode
 * ser verbo: depois de "eu" (também "eu o desprezo", "eu não desprezo"), "não" e "que", e no começo da
 * frase com complemento ("Desprezo a mentira."). Nesses casos fica o que o gerador já fazia.
 */
export function desprezoDaSanta(texto: string): string {
  return texto.replace(/(?<![\p{L}])desprezo(?![\p{L}])/giu, (w, pos: number) => {
    const antes = texto.slice(0, pos);
    if (/(?<![\p{L}])(?:eu(?:\s+(?:não|também|já|só|nunca|sempre))?(?:\s+(?:o|a|os|as|te|me|lhe))?|não|que)\s+$/iu.test(antes)) return w;
    if (/(?:^|[.!?…]\s+|\n\s*)$/u.test(antes) && /^\s+\p{L}/u.test(texto.slice(pos + w.length))) return w;
    return trocarPalavras(w, { desprezo: "desprêzo" });
  });
}

/**
 * "Porque você foi?" escrito junto no começo de uma pergunta é o "por que" da pergunta ("porki"),
 * não o "porque" da resposta ("porquê"). Só no começo da frase, com mais palavras até o "?"
 * ("Porque?" sozinho é o "por quê?").
 */
function porqueDePergunta(texto: string): string {
  return texto.replace(/(^|[.!?…]\s+|\n\s*)(P|p)orque(?=\s+[^.!?…\n]*\?)/gu, "$1$2or que");
}

/**
 * Pronúncias personalizadas, escritas pela pessoa: uma por linha, "palavra = como falar".
 * O acento escolhe a vogal e a sílaba forte (ó/é abertas, ô/ê fechadas): "estoico = estóico".
 * Linhas sem "=", vazias ou começadas por # são ignoradas.
 */
export function lerPronuncias(texto: string): { mapa: Record<string, string>; invalidas: string[] } {
  const mapa: Record<string, string> = {};
  const invalidas: string[] = [];
  for (const bruta of (texto ?? "").split(/\r?\n/)) {
    const linha = bruta.trim();
    if (!linha || linha.startsWith("#")) continue;
    const m = linha.match(/^([\p{L}]+)\s*=\s*([\p{L}\p{M}][\p{L}\p{M}'-]*)$/u);
    if (!m) invalidas.push(linha);
    else mapa[m[1].toLowerCase()] = m[2];
  }
  return { mapa, invalidas };
}

/** Troca as palavras do texto pelas do mapa (chave em minúsculas), mantendo maiúsculas. */
export function trocarPalavras(texto: string, mapa: Record<string, string>): string {
  if (!Object.keys(mapa).length) return texto;
  return texto.replace(/[\p{L}]+/gu, (w) => {
    const e = mapa[w.toLowerCase()];
    if (!e) return w;
    if (w.length === 1) return w === w.toUpperCase() ? e.toUpperCase() : e;
    if (w === w.toUpperCase()) return e.toUpperCase();
    return w[0] === w[0].toUpperCase() ? e[0].toUpperCase() + e.slice(1) : e;
  });
}

export interface RegrasPronuncia {
  vogais: number;
  sotaque: Sotaque;
  brasileiro?: number;
  /** Ajustes que só valem para o Kokoro. */
  kokoro?: boolean;
  /**
   * Kokoro: a entonação vem de uma voz que encurta a última vogal da frase (Santa espanhola, em_santa:
   * Locução, Conversa, Dramática, Lúdica). O alongamento do fim da frase ("ligada.", "por quê.") dobra
   * em vez de crescer 50%. Medido com a Santa: com 50%, "ligada." ficava com 35 ms de vogal final
   * (mediana; 110 ms com Michael) e o "quê" de "por quê." 10–11 dB abaixo do "por" (3 dB com Michael);
   * com o dobro, 65 ms e 3–7 dB, sem passar do que já se ouve com Michael.
   */
  fimLongo?: boolean;
  /** Kokoro: arquivo da voz que fala (ex.: "pm_santa"). Só o r carioca ligado à vogal seguinte depende da voz (Santa). */
  voz?: string;
}

export function aplicarRegras(ipa: string, r: RegrasPronuncia, texto?: string): string {
  return pronunciaBrasileira(aplicarSotaque(ajustarVogais(ipa, Math.round(r.vogais)), r.sotaque, r.voz === "pm_santa"), Math.round(r.brasileiro ?? 0), texto, { kokoro: r.kokoro, fimLongo: r.fimLongo, voz: r.voz });
}

/** Divide uma frase em partes normais e partes com *ênfase* (marcadas com asteriscos). */
export function partesComEnfase(frase: string): { texto: string; enfase: boolean }[] {
  const out: { texto: string; enfase: boolean }[] = [];
  const re = /\*([^*]+)\*/g;
  let ultimo = 0;
  for (const m of frase.matchAll(re)) {
    const antes = frase.slice(ultimo, m.index).trim();
    if (antes) out.push({ texto: antes, enfase: false });
    out.push({ texto: m[1].trim(), enfase: true });
    ultimo = (m.index ?? 0) + m[0].length;
  }
  const resto = frase.slice(ultimo).trim();
  if (resto) out.push({ texto: resto, enfase: false });
  if (!out.length) return [{ texto: frase, enfase: false }];
  // Artigos e preposições curtas ficam junto da palavra destacada ("que a *precisão*" → "a precisão")
  for (let i = 1; i < out.length; i++) {
    if (!out[i].enfase || out[i - 1].enfase) continue;
    const m = out[i - 1].texto.match(/^(.*?)(?:^|\s+)((?:a|o|as|os|um|uma|de|da|do|das|dos|na|no|nas|nos|em|com|pela|pelo)(?:\s+(?:a|o|as|os|um|uma))?)$/iu);
    if (m) {
      out[i - 1].texto = m[1].trim();
      out[i].texto = `${m[2]} ${out[i].texto}`;
    }
  }
  const limpo = out.filter((p) => p.texto);
  // Pedaços intermediários terminam em vírgula: a entonação continua em vez de cair como fim de frase
  return limpo.map((p, i) => {
    const temLetraDepois = limpo.slice(i + 1).some((q) => /[\p{L}\p{N}]/u.test(q.texto));
    return temLetraDepois && !/[,.;:!?…]$/.test(p.texto) ? { ...p, texto: `${p.texto},` } : p;
  });
}
