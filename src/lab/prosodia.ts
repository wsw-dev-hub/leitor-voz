// Motor de prosódia: texto marcado → frases → motor de voz, com velocidade por trecho, tom,
// expressividade, pausas calculadas, volume por emoção e contagem alinhada ao pulso (BPM).
import { LISTA_ABRE, LISTA_FECHA, parseMarkup } from "../../shared/markup";
import { ehPerguntaAlternativa, ehPerguntaComPreposicao, ehPerguntaSimNao, exclamacaoDaSanta, perguntaDaSanta, textoDaExclamacao, virgulaAuxiliar, VOZ_SANTA } from "./entonacao";
import type { Ajustes } from "./ajustes";
import { aparar, concatenar, finalizar, nitidezS, reforcarFinal, silencio, timbre, volume } from "./audio";
import { aplicarRegras, desprezoDaSanta, lerPronuncias, ortografiaBrasileira, partesComEnfase, tracosDePortugal, trocarPalavras } from "./regras";
import type { Motor, ParamsFrase } from "./motores";
import type { MotorId } from "./catalogo";
import { blocoDeLista, PARTE_DE_LISTA, partirItens, semPartes } from "./lista";

interface EfeitoEstilo {
  vel?: number;
  ganho?: number;
  pausa?: number;
  tom?: number; // somado ao tom (Kokoro)
  peso?: number; // somado à expressividade (Kokoro) / variação de entonação (Piper)
  pont?: string;
  soprado?: boolean;
  contagem?: boolean;
  /** Suspense: a frase é dividida nas vírgulas, cada parte mais lenta, com pausa antes do desfecho. */
  rallentando?: boolean;
}

/** Como cada marcação do texto modifica a fala. */
export const ESTILOS: Record<string, EfeitoEstilo> = {
  animado: { vel: 1.06, ganho: 2.5, peso: 0.15, pont: "!" },
  calmo: { vel: 0.9, ganho: -2, pausa: 1.3, peso: -0.15 },
  serio: { vel: 0.95, ganho: 0.5, pont: ".", tom: 0.1 },
  triste: { vel: 0.86, ganho: -4, pausa: 1.4, tom: 0.2, peso: -0.2 },
  sussurrando: { vel: 0.92, ganho: -9, pausa: 1.2, soprado: true },
  gritando: { vel: 1.05, ganho: 5, pont: "!", peso: 0.2 },
  curioso: { vel: 0.97, pont: "?" },
  misterioso: { vel: 0.86, ganho: -3, pausa: 1.5, tom: 0.2 },
  sarcastico: { vel: 0.94, peso: 0.1 },
  suspense: { vel: 0.84, ganho: -3, pausa: 1.6, tom: 0.25, peso: -0.05, rallentando: true },
  contagem: { contagem: true, ganho: 2 },
};

const PAUSA_MS: Record<string, number> = { ".": 380, "!": 340, "?": 420, "…": 650 };
const NUMEROS = /(?<![\p{L}])(um|dois|tr[eê]s|quatro|cinco|seis|sete|oito|[1-8])(?![\p{L}])/giu;

export interface Trecho {
  texto: string;
  estilo: string;
  fonemas: string;
  vel: number;
  ganhoDb: number;
  detalhe: string;
}

function frases(texto: string): string[] {
  return juntarEnumeracoes([...comBlocosDeLista(texto).matchAll(/[^.!?…\n]+[.!?…]*|\n+/g)].map((m) => m[0]).filter((f) => f.trim() || f.includes("\n")));
}

/**
 * [lista] … [/lista] (marca LISTA_ABRE … LISTA_FECHA): o trecho vira uma frase só, item a item em
 * partes (blocoDeLista). Depois de uma linha terminada em ":", é lido junto com ela. A marca de começo
 * fica no texto (sai antes de gerar) para o trecho aparecer como "lista marcada no texto".
 */
export function comBlocosDeLista(texto: string): string {
  if (!texto.includes(LISTA_ABRE)) return texto.replaceAll(LISTA_FECHA, "");
  return texto
    .replace(new RegExp(`:\\s*${LISTA_ABRE}`, "gu"), `:${PARTE_DE_LISTA} ${LISTA_ABRE}`)
    .replace(new RegExp(`${LISTA_ABRE}([^${LISTA_FECHA}]*)(?:${LISTA_FECHA}|$)`, "gu"), (_m, corpo: string) => {
      const b = blocoDeLista(corpo);
      return b ? `${LISTA_ABRE}${b}` : "";
    })
    .replaceAll(LISTA_FECHA, "");
}

/** Marca (invisível) da frase que recebeu a enumeração seguinte; sai antes de gerar. */
const JUNTOU = "\u2060";

/** Formas de verbo frequentes que não terminam como verbo (ver ehEnumeracaoSolta). */
const VERBOS_CURTOS = new Set(
  "é são foi foram era eram está estão estava estavam esteve tem têm tinha tinham teve há havia houve vai vão pode podem deve devem faz fazem fez diz dizem fica ficam parece parecem sei sabe sabem quer querem vê veem dá dão põe sou somos seja sejam ser estar ter ir".split(" "),
);

/** Palavras comuns em listas que terminam como verbo e não são. */
const NAO_VERBOS = new Set("e ou nem em sem também bem bens quem além porém mesmo até aqui ali lá".split(" "));

/**
 * Enumeração solta: frase que é só uma lista introduzida por "Como" / "Tais como", sem verbo ("Como a
 * reputação, os bens, os cargos e até mesmo o corpo."). Lida sozinha, depois de um ponto, a voz usa o
 * tom de lista e ela destoa da frase anterior: no app, 123 Hz e 7,4 semitons de variação depois de
 * 118 Hz e 10,6 em "Do outro, situa… sob nosso domínio.". Lida junto com a anterior (vírgula no lugar
 * do ponto), as duas metades saem com a mesma melodia (123/121 Hz, 8,8/9,6 semitons). Na dúvida,
 * não junta: qualquer palavra com cara de verbo (terminação -ou, -ava, -ia, -am, -em, -ar, -er, -ir,
 * -ando… ou uma forma curta como "é", "tem", "foi") deixa a frase como está.
 */
export function ehEnumeracaoSolta(frase: string): boolean {
  const t = frase.trim();
  const m = /^(?:como|tais como)\s+(.+)\.$/iu.exec(t);
  if (!m || /[?!…:;]/u.test(t)) return false;
  if (!/,|\s(?:e|ou)\s/u.test(m[1])) return false;
  return semVerbo(m[1]);
}

/** Nenhuma palavra com cara de verbo (ver ehEnumeracaoSolta). */
function semVerbo(texto: string): boolean {
  const palavras = texto.toLowerCase().replace(/[^\p{L}\s-]/gu, " ").split(/\s+/u).filter(Boolean);
  return palavras.length > 0 && !palavras.some((w, i) => {
    if (NAO_VERBOS.has(w)) return false;
    if (VERBOS_CURTOS.has(w)) return true;
    // acento antes de -ia/-io no fim é substantivo ou adjetivo ("paciência", "família", "história");
    // o -ia de verbo não tem acento antes ("fazia", "sabia")
    if (/[áéíóúâêô][^aeiouáéíóúâêô\s]*i[ao]s?$/u.test(w)) return false;
    // -agem / -ugem longos são substantivos ("coragem", "viagem", "ferrugem"; "agem" é verbo)
    if (/(?:agem|ugem)$/u.test(w) && w.length > 5) return false;
    // depois de artigo ou determinante, -ar/-er/-ir é substantivo ("o açúcar", "a mulher", "um lugar")
    if (/(?:ar|er|ir)$/u.test(w) && i > 0 && DETERMINANTES.test(`${palavras[i - 1]} `)) return false;
    return /(?:ou|ava|avam|ia|iam|ara|aram|era|eram|ira|iram|ará|erá|irá|ando|endo|indo|ar|er|ir|am|em|ei|i)$/u.test(w);
  });
}

/** Marcador de item no começo da linha ("- ", "– ", "• "). */
const MARCADOR = /^\s*[-–—•]\s+/u;

/**
 * Item de lista numa linha depois de uma linha terminada em ":": sem verbo, sem pergunta nem
 * exclamação ("os julgamentos, os impulsos e os desejos.", "- os bens;", "• o corpo").
 */
function ehItemDeLista(linha: string): boolean {
  const t = linha.replace(MARCADOR, "").trim();
  if (!t || /[?!…:]/u.test(t) || !semVerbo(t)) return false;
  // cara de item: marcador, começo com artigo/determinante, ou várias coisas separadas por vírgula/"e"/"ou"
  // ("Não saia de casa." e "Depois ele explica." depois de ":" não são lista)
  return MARCADOR.test(linha) || DETERMINANTES.test(t) || /,|\s(?:e|ou)\s/u.test(t);
}

const DETERMINANTES = /^(?:o|a|os|as|um|uma|uns|umas|meu|minha|meus|minhas|teu|tua|teus|tuas|seu|sua|seus|suas|nosso|nossa|nossos|nossas|este|esta|estes|estas|esse|essa|esses|essas|aquele|aquela|aqueles|aquelas|todo|toda|todos|todas|cada|dois|duas|três|quatro|cinco)\s/iu;

/**
 * Junta a enumeração solta à frase anterior do mesmo parágrafo (o ponto vira vírgula) e a lista que
 * vem nas linhas de baixo de uma linha terminada em ":" (a quebra de linha separava as duas: pausa
 * de parágrafo e a lista com tom de frase solta). Na lista em linhas, um item por linha (com ou sem
 * "- ", "– ", "• "): os itens sem pontuação ganham vírgula entre eles; para numa linha em branco, numa
 * linha com verbo, pergunta ou exclamação, ou depois do item que termina em ponto.
 */
export function juntarEnumeracoes(lista: string[]): string[] {
  const out: string[] = [];
  for (let i = 0; i < lista.length; i++) {
    const f = lista[i];
    const ant = out[out.length - 1];
    if (ant !== undefined && ant.trim() && /\.\s*$/u.test(ant) && !/[!?…]\s*$/u.test(ant) && ehEnumeracaoSolta(f)) {
      const t = f.trim();
      out[out.length - 1] = ant.replace(/\.\s*$/u, `,${JUNTOU}${PARTE_DE_LISTA} `) + partirItens(t[0].toLowerCase() + t.slice(1));
      continue;
    }
    if (/:\s*$/u.test(f) && f.trim() && lista[i + 1] === "\n" && lista[i + 2] !== undefined && ehItemDeLista(lista[i + 2])) {
      let frase = f.trimEnd() + JUNTOU + PARTE_DE_LISTA;
      let j = i + 1;
      let primeiro = true;
      while (lista[j] === "\n" && lista[j + 1] !== undefined && ehItemDeLista(lista[j + 1])) {
        const item = partirItens(lista[j + 1].replace(MARCADOR, "").trim());
        if (!primeiro) {
          if (!/[,;]$/u.test(frase)) frase += ",";
          frase += PARTE_DE_LISTA;
        }
        frase += " " + item;
        primeiro = false;
        j += 2;
        if (/\.$/u.test(item)) break;
      }
      out.push(frase);
      i = j - 1;
      continue;
    }
    out.push(listaNaLinha(f));
  }
  return out;
}

/**
 * Lista na mesma linha depois de ":" ("Precisamos de quatro coisas: paciência, disciplina, coragem e
 * humildade."): os itens viram partes (ver lista.ts). Só com pelo menos uma vírgula entre os itens,
 * sem verbo, pergunta nem exclamação depois dos dois-pontos.
 */
export function listaNaLinha(f: string): string {
  if (f.includes(PARTE_DE_LISTA) || f.includes(LISTA_ABRE)) return f;
  const m = /^([^:]*\p{L}[^:]*):\s+([^:]+)$/u.exec(f);
  if (!m) return f;
  const resto = m[2].trim();
  if (/[?!…]/u.test(resto) || !/,/u.test(resto) || !semVerbo(resto.replace(/[.;]\s*$/u, ""))) return f;
  return `${m[1]}:${PARTE_DE_LISTA} ${partirItens(resto)}${f.endsWith("\n") ? "\n" : ""}`;
}

export async function falar(
  texto: string,
  a: Ajustes,
  motor: Motor,
  /** Kokoro tem os ajustes de fonemas e de tom próprios; Piper lê fonemas; Phonon lê o texto direto. */
  tipo: MotorId,
  aoAvancar?: (i: number, n: number) => void,
  /** Recebe o áudio de cada frase assim que fica pronto (para tocar enquanto o resto é gerado). */
  aoParte?: (audio: Float32Array) => void,
) {
  const sr = motor.sampleRate;
  const kokoro = tipo === "kokoro";
  const partes: Float32Array[] = [];
  let emitidas = 0;
  const emitir = () => {
    if (!aoParte || partes.length <= emitidas) return;
    aoParte(concatenar(partes.slice(emitidas)));
    emitidas = partes.length;
  };
  const trechos: Trecho[] = [];
  const segmentos = a.usarMarcacoes
    ? parseMarkup(texto)
    : [{ style: null, freeStyle: false, rawStyle: null, pieces: [{ kind: "text" as const, text: texto.replace(/\[[^\]]*\]/g, "") }] }];

  const totalFrases = segmentos.reduce((n, s) => n + s.pieces.filter((p) => p.kind === "text").reduce((m, p) => m + frases((p as { text: string }).text).length, 0), 0);
  let feitas = 0;

  const clamp = (v: number, min: number, max: number) => Math.min(max, Math.max(min, v));
  // traços do português de Portugal corrigidos em cada frase (aparecem na lista de trechos)
  const corrigidos = new Set<string>();
  const brasileiro = Math.round(a.brasileiro ?? 0);
  const pessoais = lerPronuncias(a.pronuncias ?? "").mapa;
  const temPessoais = Object.keys(pessoais).length > 0;
  const escrita = brasileiro >= 1 || temPessoais ? (t: string) => {
    // primeiro as pronúncias da pessoa (valem mais que a lista do projeto), depois a lista
    const p = trocarPalavras(t, pessoais);
    if (p !== t) corrigidos.add("pronúncia personalizada");
    const e = brasileiro >= 1 ? ortografiaBrasileira(a.voz === VOZ_SANTA ? desprezoDaSanta(p) : p) : p;
    if (e !== p) corrigidos.add("vogal tônica de Portugal");
    return e;
  } : undefined;
  // Phonon lê o texto: só as pronúncias da pessoa valem (a lista do projeto é para o espeak, que
  // por exemplo troca a conjunção "e" por "i")
  const escritaTexto = temPessoais ? (t: string) => {
    const p = trocarPalavras(t, pessoais);
    if (p !== t) corrigidos.add("pronúncia personalizada");
    return p;
  } : undefined;

  for (const seg of segmentos) {
    const st: EfeitoEstilo = (seg.style && !seg.freeStyle && ESTILOS[seg.style]) || {};
    const ganho = (st.ganho ?? 0) * a.contraste;
    const regras = (ipa: string, texto?: string, voz?: string) => {
      if (brasileiro >= 1) for (const t of tracosDePortugal(ipa)) corrigidos.add(t.traco.replace(/ \(.*$/, ""));
      return aplicarRegras(ipa, { vogais: a.vogais, sotaque: a.sotaque, brasileiro, kokoro, fimLongo: kokoro && a.doador === "em_santa" && a.expressividade + (st.peso ?? 0) > 0.05, voz }, texto);
    };
    const params: ParamsFrase = tipo === "phonon"
      ? {
          escrita: escritaTexto,
          vel: a.velocidade * (st.vel ?? 1),
          temperatura: clamp((a.variacaoPhonon ?? 0.3) + (st.peso ?? 0) * 0.5, 0.05, 1),
        }
      : tipo === "piper"
      ? {
          regras,
          escrita,
          vel: a.velocidade * (st.vel ?? 1),
          ruido: clamp(a.variacaoEntonacao + (st.peso ?? 0) * 1.2, 0.1, 1.4),
          ruidoW: a.variacaoRitmo,
        }
      : {
          regras,
          escrita,
          vel: a.velocidade * (st.vel ?? 1),
          tom: a.tom + (st.tom ?? 0),
          duracaoSom: (a.duracaoL ?? 1) !== 1 ? { l: a.duracaoL } : undefined,
          soproT: a.soproT ?? 0,
          chiadoFinal: a.chiadoFinal ?? 0,
          doador: a.doador,
          peso: clamp(a.expressividade + (st.peso ?? 0), 0, 0.8),
        };
    const fatorPausa = (a.pausas * (st.pausa ?? 1)) / Math.sqrt(a.velocidade);
    const detalhe = tipo === "phonon"
      ? `variação ${params.temperatura!.toFixed(2)}`
      : tipo === "piper"
      ? `entonação ${params.ruido!.toFixed(2)}, ritmo ${params.ruidoW!.toFixed(2)}`
      : `tom ${params.tom!.toFixed(2)}, expressividade ${params.peso!.toFixed(2)}`;

    for (const peca of seg.pieces) {
      if (peca.kind === "event") {
        const ms = peca.key === "pausa" ? 450 : peca.key === "pausa longa" ? 1000 : 220;
        partes.push(silencio(ms * fatorPausa, sr));
        continue;
      }
      const nums = peca.text.match(NUMEROS);
      if (st.contagem && nums && nums.length >= 3) {
        // Contagem no pulso: cada número começa exatamente num tempo
        const beat = (60 / a.bpm) * sr;
        const trilha = new Float32Array(Math.round(beat * (nums.length + 0.5)));
        const fon: string[] = [];
        for (let i = 0; i < nums.length; i++) {
          const { audio, fonemas } = await motor.gerar(`${nums[i]}!`, { ...params, vel: Math.min(1.3, params.vel * 1.1), contexto: false });
          fon.push(fonemas);
          const v = volume(aparar(audio, sr), sr, ganho + (i === nums.length - 1 ? 1.5 : 0));
          const ini = Math.round(i * beat);
          trilha.set(v.subarray(0, Math.max(0, Math.min(v.length, trilha.length - ini))), ini);
        }
        partes.push(trilha);
        trechos.push({ texto: nums.join(", "), estilo: "contagem", fonemas: fon.join(" | "), vel: params.vel, ganhoDb: ganho, detalhe: `${a.bpm} BPM` });
        feitas += frases(peca.text).length;
        aoAvancar?.(feitas, totalFrases);
        emitir();
        continue;
      }
      for (let f of frases(peca.text)) {
        if (!f.trim()) {
          partes.push(silencio(600 * fatorPausa, sr));
          continue;
        }
        f = f.trim();
        corrigidos.clear();
        if (f.includes(JUNTOU)) {
          f = f.replaceAll(JUNTOU, "");
          corrigidos.add("lista lida junto com a frase anterior");
        }
        if (f.includes(LISTA_ABRE)) {
          f = f.replaceAll(LISTA_ABRE, "");
          corrigidos.add("lista marcada no texto");
        }
        // lista em partes (lista.ts): cada parte gerada com a anterior e a seguinte; no suspense as
        // vírgulas já dividem a frase, e a voz Piper lê inteiro
        if (f.includes(PARTE_DE_LISTA)) {
          if (!kokoro || st.rallentando) f = semPartes(f);
          else corrigidos.add("lista lida em partes, com o mesmo volume");
        }
        if (st.pont && /[.!?]$/.test(f)) f = f.replace(/[.!?]+$/, st.pont);
        const fim = f.replace(/\*/g, "").slice(-1);
        // pergunta de sim/não: o tom sobe na última tônica (só no último pedaço, que tem o "?")
        // voz Santa: "Por qual meio?", "Para quem?", "Até quando?" são perguntas abertas e descem no fim
        const abertaDaSanta = a.voz === VOZ_SANTA && ehPerguntaComPreposicao(f);
        const pergunta = kokoro && (a.subidaPergunta ?? 0) > 0 && !abertaDaSanta && ehPerguntaSimNao(f) ? a.subidaPergunta : 0;
        if (pergunta) corrigidos.add("entonação de pergunta");
        // voz Santa: acento na última palavra, tempo da tônica e pergunta alternativa (sobe na 1ª opção)
        const perguntaSanta = !!pergunta && perguntaDaSanta(a.voz, pergunta);
        const alternativa = perguntaSanta && ehPerguntaAlternativa(f);
        if (alternativa) corrigidos.add("pergunta alternativa");
        // voz Santa, exclamação ("!" sem "?", trecho sem estilo marcado): fim enérgico, +2 dB × contraste,
        // reticências com o "!" lidas como "!" e a interjeição "ô" como "oh" (só no texto lido)
        const exclamacao = kokoro && !pergunta && (!seg.style || seg.freeStyle) && exclamacaoDaSanta(a.voz, f);
        if (exclamacao) corrigidos.add("exclamação com fim enérgico");
        // voz Santa, pergunta longa: vírgula auxiliar antes do adjunto de tempo do fim (só no texto lido;
        // no suspense as vírgulas dividem a frase, então fica sem)
        const lido = exclamacao ? textoDaExclamacao(f) : perguntaSanta && !alternativa && !st.rallentando ? virgulaAuxiliar(f) : f;
        if (lido !== f) corrigidos.add(exclamacao ? "pontuação ou interjeição da exclamação" : "vírgula auxiliar na pergunta longa");
        // Pedaços da frase: palavras com *ênfase* e, no suspense, as partes entre vírgulas
        const pedacos: { texto: string; vel: number; ganho: number; pausaAntes: number }[] = [];
        for (const parte of partesComEnfase(lido)) {
          if (!/[\p{L}\p{N}]/u.test(parte.texto)) continue;
          if (parte.enfase) {
            pedacos.push({ texto: parte.texto, vel: 1 - 0.12 * a.enfase, ganho: 2.5 * a.enfase, pausaAntes: 140 * a.enfase });
            continue;
          }
          const sub = st.rallentando ? parte.texto.split(/(?<=,)\s+/).filter((t) => t.trim()) : [parte.texto];
          sub.forEach((t, i) => {
            const ultimo = i === sub.length - 1 && sub.length > 1;
            pedacos.push({ texto: t, vel: st.rallentando ? 1 - 0.07 * i : 1, ganho: 0, pausaAntes: st.rallentando && i > 0 ? (ultimo ? 450 : 250) : 0 });
          });
        }
        let dividida = false;
        if (exclamacao && pedacos.length) {
          // a palavra em *ênfase* no fim deixava o "!" num pedaço sem letra, que não é lido: o "!" volta para ela
          const ult = pedacos[pedacos.length - 1];
          if (!/![»"”’)\]]*$/u.test(ult.texto)) ult.texto = ult.texto.replace(/[,.;:…]+$/u, "") + "!";
          // a última oração (depois da última vírgula, 4 palavras ou mais) é gerada à parte, depois de uma
          // pausa: na frase inteira, o fim enérgico não acontecia em toda frase longa
          const t = pedacos[0].texto, i = t.lastIndexOf(", ");
          if (pedacos.length === 1 && i > 0 && (t.slice(i + 2).match(/[\p{L}\p{N}]+/gu) ?? []).length >= 4) {
            pedacos.splice(0, 1, { texto: t.slice(0, i + 1), vel: 1, ganho: 0, pausaAntes: 0 }, { texto: t.slice(i + 2), vel: 1, ganho: 0, pausaAntes: 200 });
            dividida = true;
          }
        }
        // +2 dB × contraste na exclamação; a curta (gerada entre duas frases de contexto) já sai 2–5 dB mais
        // forte que antes só pela geração, e o ganho a mais a deixava até 7 dB acima da afirmação
        const ultimaCurta = exclamacao && (motor.curta?.(pedacos[pedacos.length - 1].texto, { ...params, ...(dividida ? { contexto: false } : {}) }) ?? false);
        const ganhoExclamacao = exclamacao && !ultimaCurta ? 2 * a.contraste : 0;
        const fons: string[] = [];
        for (const [ip, pd] of pedacos.entries()) {
          if (pd.pausaAntes) partes.push(silencio(pd.pausaAntes * fatorPausa, sr));
          const ultimo = ip === pedacos.length - 1;
          // afirmação (".") que não desce no fim, como as enumerações: o tom fecha na última tônica
          const fechar = kokoro && ultimo && !pergunta && !exclamacao && (fim === "." || /[\p{L}\p{N}]/u.test(fim));
          // exclamação dividida na última vírgula: a última oração vai sem o contexto antes (só o de depois)
          const fimEnergico = exclamacao && ultimo;
          const { audio, fonemas, fechou } = await motor.gerar(pd.texto, { ...params, vel: params.vel * pd.vel, pergunta: ultimo ? pergunta : 0, perguntaSanta, alternativa, fechar, fimEnergico, ...(fimEnergico && dividida ? { contexto: false } : {}) });
          if (fechou) corrigidos.add("fim de afirmação fechado");
          fons.push(fonemas);
          // o "s" do Kokoro puxa para "ch"; as vozes Piper (locutores brasileiros) não precisam
          const limpo = kokoro && (a.nitidezS ?? 0) > 0 ? nitidezS(audio, sr, a.nitidezS) : audio;
          partes.push(volume(aparar(limpo, sr), sr, ganho + pd.ganho + ganhoExclamacao, st.soprado));
        }
        // a última vogal da frase não fica sussurrada demais
        if (pedacos.length && (a.reforcoFinal ?? 0) > 0) partes[partes.length - 1] = reforcarFinal(partes[partes.length - 1], sr, a.reforcoFinal);
        partes.push(silencio((PAUSA_MS[fim] ?? 300) * fatorPausa, sr));
        const extras = pedacos.length > 1 ? `, ${pedacos.length} partes${pedacos.some((x) => x.ganho) ? " com ênfase" : ""}` : "";
        const pron = corrigidos.size ? `; pronúncia brasileira: ${[...corrigidos].join(", ")}` : "";
        trechos.push({ texto: semPartes(f).replace(/\*/g, ""), estilo: seg.style ?? "base", fonemas: fons.join(" | "), vel: params.vel, ganhoDb: ganho, detalhe: detalhe + extras + pron });
        aoAvancar?.(++feitas, totalFrases);
        emitir();
      }
    }
  }
  emitir();
  return { audio: finalizar(timbre(concatenar(partes), sr, a.timbre)), sampleRate: sr, trechos };
}
