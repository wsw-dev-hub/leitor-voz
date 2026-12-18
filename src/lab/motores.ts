// Motores de voz que rodam no navegador: Kokoro e Piper (ambos ONNX, via onnxruntime-web).
import * as ort from "onnxruntime-web/wasm";
import { entonarPergunta, fimAudivel, tonicaNaUltima, transferirTom } from "./entonacao";
// Carregador e binário do onnxruntime como arquivos próprios: as threads extras precisam abrir o
// carregador do onnxruntime (e não o script deste worker, que é o que acontece com o pacote embutido).
import ortMjs from "onnxruntime-web/ort-wasm-simd-threaded.mjs?url";
import ortWasm from "onnxruntime-web/ort-wasm-simd-threaded.wasm?url";
import { KOKORO_MODELO, KOKORO_MODELO_MB, kokoroVozUrl, type VozCatalogo } from "./catalogo";
import { baixar, baixarPartes, type Progresso } from "./download";
import { idsKokoro, idsPiper, ipa, kokoroDeIpa } from "./fonemas";
import VOCAB from "./kokoro-vocab.json";
import { suavizarSoproT, tirarChiadoFinal } from "./audio";
import { DOBRO, DURACAO_NORMAL, EXTRACURTO, MEIO_CURTO, MEIO_LONGO } from "./regras";
import { igualarVolumes, PARTE_DE_LISTA, semPartes } from "./lista";

let ortPronto = false;
export function configurarOrt(): { threads: number; isolado: boolean } {
  const isolado = typeof crossOriginIsolated !== "undefined" && crossOriginIsolated;
  if (!ortPronto) {
    ort.env.wasm.wasmPaths = { mjs: new URL(ortMjs, self.location.href).href, wasm: new URL(ortWasm, self.location.href).href };
    const nucleos = navigator.hardwareConcurrency || 2;
    // deixa um núcleo livre para a interface quando há mais de dois
    ort.env.wasm.numThreads = isolado ? Math.min(4, nucleos > 2 ? nucleos - 1 : nucleos) : 1;
    ortPronto = true;
  }
  return { threads: ort.env.wasm.numThreads as number, isolado };
}

/** Parâmetros que o motor de prosódia passa para cada frase. */
export interface ParamsFrase {
  vel: number; // 1 = velocidade original
  /** Ajustes de pronúncia aplicados nos fonemas (vogais, sotaque). `voz`: arquivo da voz Kokoro que fala. */
  regras?: (ipa: string, texto?: string, voz?: string) => string;
  /** Ajuste na escrita antes dos fonemas (exceções de pronúncia). */
  escrita?: (texto: string) => string;
  /** Kokoro: dB a tirar do chiado agudo depois do t em "tu", "to", "tó" (0 = desligado). */
  soproT?: number;
  /** Kokoro: dB a tirar do chiado depois da última vogal quando o fim foi alongado ("canetax"; 0 = desligado). */
  chiadoFinal?: number;
  /** Kokoro: pergunta de sim/não — semitons que o tom sobe na última tônica (0 = como o modelo faz). */
  pergunta?: number;
  /** Kokoro, pergunta de sim/não (voz Santa): acento principal na última palavra, tempo da tônica
   * corrigido na proparoxítona e na confirmação ("…, né?"). */
  perguntaSanta?: boolean;
  /** Kokoro: pergunta alternativa ("café ou chá?") — sobe na tônica antes do último "ou". */
  alternativa?: boolean;
  /** Kokoro, exclamação (voz Santa): a frase é gerada com outra frase depois dela e cortada no "!", para
   * o fim não sair com a descida e o sussurro de fim de fala (ver `fimEnergico` em gerar). */
  fimEnergico?: boolean;
  /** Kokoro: afirmação; se o fim que se ouve ficar alto, gera de novo com o ponto final mais longo. */
  fechar?: boolean;
  /** Kokoro: pontuação final 50% mais longa (uso interno de `fechar`). */
  alongarFim?: boolean;
  /** Kokoro: frase curta gerada depois de uma frase fixa de contexto, que é cortada (padrão: ligado). */
  contexto?: boolean;
  /** Kokoro: multiplica a duração de sons específicos ({ l: 0.5 } = l pela metade). */
  duracaoSom?: Record<string, number>;
  // Kokoro
  tom?: number; // 1 = original; <1 mais leve/agudo, >1 mais grave
  doador?: string;
  peso?: number; // 0–0.7: quanto da entonação vem do doador
  // Piper
  ruido?: number; // noise_scale: variação de entonação
  ruidoW?: number; // noise_w: variação de ritmo
  // Phonon
  temperatura?: number; // variação da fala (0,3 = padrão do modelo)
}

export interface Motor {
  sampleRate: number;
  gerar(texto: string, p: ParamsFrase): Promise<{ audio: Float32Array; fonemas: string; fechou?: boolean }>;
  /** Kokoro: o texto vai pelo caminho da frase curta (gerada junto com a frase de contexto)? */
  curta?(texto: string, p: ParamsFrase): boolean;
}

// ------------------------------------------------------------------ Kokoro
let kokoroSessao: ort.InferenceSession | null = null;
/** true quando o modelo aceita uma velocidade por som (ver liberarVelocidadePorSom). */
let kokoroPorSom = false;

/**
 * O Kokoro calcula a duração de cada som como (previsão ÷ velocidade). A velocidade é declarada como
 * um número só, mas a conta aceita um valor por som. Trocando 2 bytes da declaração (tamanho fixo 1 →
 * tamanho livre) o modelo passa a aceitar a lista; com um número só, o áudio sai idêntico ao original.
 * A troca só é feita se o arquivo for exatamente o esperado; senão o modelo fica como veio.
 */
const KOKORO_TAMANHO = 92361116;
const KOKORO_DECL_SPEED = 92000199; // ValueInfo "speed": float, shape [1]
const DECL_ORIGINAL = [0x0a, 0x05, 0x73, 0x70, 0x65, 0x65, 0x64, 0x12, 0x0a, 0x0a, 0x08, 0x08, 0x01, 0x12, 0x04, 0x0a, 0x02, 0x08, 0x01];
/**
 * Acrescenta ao fim do arquivo uma declaração de saída para as durações de cada som (em quadros de
 * 600 amostras). O formato do arquivo junta o acréscimo ao grafo; nada do que já existe muda.
 */
const SAIDA_DURACOES = "/encoder/Clip_output_0";
const ACRESCIMO_DURACOES = "3a20621e0a162f656e636f6465722f436c69705f6f75747075745f3012040a020801";
export function comDuracoes(b: Uint8Array): Uint8Array {
  const extra = Uint8Array.from(ACRESCIMO_DURACOES.match(/../g)!.map((h) => parseInt(h, 16)));
  const m = new Uint8Array(b.length + extra.length);
  m.set(b);
  m.set(extra, b.length);
  return m;
}

export function liberarVelocidadePorSom(b: Uint8Array): boolean {
  if (b.length !== KOKORO_TAMANHO || DECL_ORIGINAL.some((x, i) => b[KOKORO_DECL_SPEED + i] !== x)) return false;
  const k = KOKORO_DECL_SPEED + DECL_ORIGINAL.length - 2;
  b[k] = 0x12; // dim_value: 1  →  dim_param: "" (tamanho livre)
  b[k + 1] = 0x00;
  return true;
}
const vozesKokoro = new Map<string, Float32Array>();
const REFERENCIA_PT = ["pf_dora", "pm_alex", "pm_santa"];

async function vozKokoro(nome: string): Promise<Float32Array> {
  let v = vozesKokoro.get(nome);
  if (!v) {
    v = new Float32Array(await baixar(kokoroVozUrl(nome)));
    vozesKokoro.set(nome, v);
  }
  return v;
}

export async function carregarKokoro(voz: VozCatalogo, progresso: Progresso): Promise<Motor> {
  if (!kokoroSessao) {
    const modelo = await baixarPartes(KOKORO_MODELO, progresso, KOKORO_MODELO_MB);
    const bytes = new Uint8Array(modelo);
    kokoroPorSom = liberarVelocidadePorSom(bytes);
    kokoroSessao = await ort.InferenceSession.create(kokoroPorSom ? comDuracoes(bytes) : bytes, { executionProviders: ["wasm"] });
  }
  await Promise.all([voz.arquivo, ...REFERENCIA_PT].map(vozKokoro));
  const sessao = kokoroSessao;
  const motor: Motor = {
    sampleRate: 24000,
    curta(texto, p) {
      if (p.contexto === false || !kokoroPorSom) return false;
      return idsKokoro(fonemasDe(semPartes(texto), p), VOCAB as Record<string, number>).length < CONTEXTO_MIN_SONS;
    },
    async gerar(texto, p) {
      if (texto.includes(PARTE_DE_LISTA)) {
        const partes = texto.split(PARTE_DE_LISTA).map((t) => t.trim()).filter((t) => /[\p{L}\p{N}]/u.test(t));
        if (partes.length >= 2 && kokoroPorSom && !((p.pergunta ?? 0) > 0)) {
          const r = await emPartes(partes, p);
          if (r) return r;
        }
        texto = semPartes(texto);
      }
      const escrito = p.escrita ? p.escrita(texto) : texto;
      const bruto = ipa(escrito);
      let fonemas = kokoroDeIpa(p.regras ? p.regras(bruto, escrito, voz.arquivo) : bruto);
      if (p.perguntaSanta && (p.pergunta ?? 0) > 0) fonemas = tonicaNaUltima(fonemas);
      if (p.alongarFim) fonemas = fonemas.replace(/([.!…])([ˑ˸]?)$/u, (_, a: string, b: string) => a + (b ? DOBRO : MEIO_LONGO));
      const nAlvo = idsKokoro(fonemas, VOCAB as Record<string, number>).length;
      const tokens = tokensKokoro(fonemas).slice(0, nAlvo);
      // Frase curta (ver CONTEXTO): os sons vêm da frase gerada depois do contexto (como numa frase
      // média) e o contorno de tom vem da frase gerada sozinha (a forma da frase, a pontuação).
      const curta = p.contexto !== false && kokoroPorSom && nAlvo < CONTEXTO_MIN_SONS;
      // Exclamação da voz Santa (fimEnergico): no fim de tudo o que gera, o modelo desce o tom e sussurra a
      // última sílaba, e o "!" saía igual ao ponto final. Gerada com a frase de contexto DEPOIS dela, a
      // exclamação deixa de ser o fim da fala e o fim fica com voz, agudo e forte; o áudio é cortado no
      // silêncio do "!" (pontoDeCorte) e o estilo é o da frase sozinha (nEstilo). Frase curta: o contexto
      // vai antes e depois, e o contorno de tom continua vindo da frase gerada sozinha.
      const n = tokens.length;
      const comDepois = p.fimEnergico && !curta && kokoroPorSom ? await sintetizar(`${fonemas} ${CONTEXTO}`, p, nAlvo) : null;
      const sozinha = comDepois?.inicio && comDepois.inicio[n] !== undefined
        ? { audio: saidaSuave(comDepois.audio.slice(0, pontoDeCorte(comDepois.audio, comDepois.inicio[n - 1], comDepois.inicio[n]))), inicio: comDepois.inicio.slice(0, n) }
        : await sintetizar(fonemas, p);
      let { audio } = sozinha;
      let inicio = sozinha.inicio;
      if (curta && sozinha.inicio) {
        const depois = p.fimEnergico ? ` ${CONTEXTO}` : "";
        const comCtx = await sintetizar(`${CONTEXTO} ${fonemas}${depois}`, p, depois ? idsKokoro(`${CONTEXTO} ${fonemas}`, VOCAB as Record<string, number>).length : undefined);
        const c = tokensKokoro(`${CONTEXTO} `).length;
        // (com o contexto depois, só se o modelo deu o tempo do som que vem depois do "!")
        if (comCtx.inicio && (!depois || comCtx.inicio[c + n] !== undefined)) {
          const corte = pontoDeCorte(comCtx.audio, comCtx.inicio[c - 2], comCtx.inicio[c - 1]);
          const fim = depois ? pontoDeCorte(comCtx.audio, comCtx.inicio[c + n - 1], comCtx.inicio[c + n]) : comCtx.audio.length;
          const ini = comCtx.inicio.slice(c, depois ? c + n : undefined).map((t) => t - corte);
          const trecho = entradaSuave(comCtx.audio.slice(corte, fim));
          audio = transferirTom(depois ? saidaSuave(trecho) : trecho, 24000, ini, sozinha.audio, sozinha.inicio, tokens, (p.pergunta ?? 0) > 0);
          inicio = ini;
        }
      }
      if (inicio) {
        if ((p.soproT ?? 0) > 0) audio = suavizarSoproT(audio, 24000, tokens, inicio, p.soproT!);
        if ((p.pergunta ?? 0) > 0) {
          const iou = p.alternativa ? fonemas.lastIndexOf(" ow ") : -1;
          const ate = iou > 0 ? tokensKokoro(fonemas.slice(0, iou)).length : undefined;
          audio = entonarPergunta(audio, 24000, tokens, inicio, p.pergunta!, { ate, corrigirTempo: p.perguntaSanta });
        }
        // (tokens cortados no limite do modelo: a última vogal não está neles)
        const kv = tokens.length === tokensKokoro(fonemas).length ? vogalFinalAlongada(fonemas, tokens) : null;
        if (kv !== null && (p.chiadoFinal ?? 0) > 0) audio = tirarChiadoFinal(audio, 24000, inicio[kv], p.chiadoFinal!);
      }
      // Afirmação que termina alta (ver FECHO_LIMIAR): gera de novo com o ponto final mais longo e fica
      // com a versão nova só se ela fechar de fato.
      if (p.fechar && !p.alongarFim && inicio) {
        const d0 = fimAudivel(audio, 24000);
        if (d0 !== null && d0 > -FECHO_LIMIAR) {
          const alt = await motor.gerar(texto, { ...p, alongarFim: true });
          const d1 = fimAudivel(alt.audio, 24000);
          if (d1 !== null && d1 <= d0 - FECHO_GANHO && d1 <= -FECHO_FECHADO) return { audio: alt.audio, fonemas: alt.fonemas, fechou: true };
        }
      }
      return { audio, fonemas };
    },
  };
  /** Fonemas do modelo para um texto (mesmo caminho de gerar). */
  function fonemasDe(texto: string, p: ParamsFrase): string {
    const escrito = p.escrita ? p.escrita(texto) : texto;
    const bruto = ipa(escrito);
    return kokoroDeIpa(p.regras ? p.regras(bruto, escrito, voz.arquivo) : bruto);
  }
  /**
   * Lista em partes (ver lista.ts): cada parte é gerada junto com a anterior e a seguinte (vizinhas
   * separadas por espaço, como na frase inteira) e só ela é recortada, no silêncio da pontuação que a
   * separa das vizinhas (pontoDeCorte). Os volumes das partes são igualados. Se a parte final não
   * fechar a afirmação, só a última janela é refeita com o ponto final mais longo (como `fechar`).
   * Devolve null se o modelo não der as durações (aí a frase é gerada inteira).
   */
  async function emPartes(partes: string[], p: ParamsFrase): Promise<{ audio: Float32Array; fonemas: string; fechou?: boolean } | null> {
    const vocab = VOCAB as Record<string, number>;
    const fon = partes.map((t) => fonemasDe(t, p));
    if (p.alongarFim) fon[fon.length - 1] = fon[fon.length - 1].replace(/([.!…])([ˑ˸]?)$/u, (_, a: string, b: string) => a + (b ? DOBRO : MEIO_LONGO));
    const janela = async (k: number, f: string[]): Promise<Float32Array | null> => {
      const viz = [k - 1, k, k + 1].filter((i) => i >= 0 && i < f.length);
      const entrada = viz.map((i) => f[i]).join(" ");
      if (idsKokoro(entrada, vocab).length >= 509) return null;
      const r = await sintetizar(entrada, p);
      if (!r.inicio) return null;
      let audio = r.audio;
      const toks = tokensKokoro(entrada);
      if ((p.soproT ?? 0) > 0) audio = suavizarSoproT(audio, 24000, toks, r.inicio, p.soproT!);
      const kv = k === f.length - 1 ? vogalFinalAlongada(f[k], toks) : null;
      if (kv !== null && (p.chiadoFinal ?? 0) > 0) audio = tirarChiadoFinal(audio, 24000, r.inicio[kv], p.chiadoFinal!);
      // símbolos antes da parte (vizinha anterior + espaço) e da parte
      const antes = k > 0 ? idsKokoro(f[k - 1], vocab).length + 1 : 0;
      const n = idsKokoro(f[k], vocab).length;
      const a = k > 0 ? pontoDeCorte(audio, r.inicio[antes - 2], r.inicio[antes - 1]) : 0;
      const b = k < f.length - 1 && r.inicio[antes + n] !== undefined ? pontoDeCorte(audio, r.inicio[antes + n - 1], r.inicio[antes + n]) : audio.length;
      if (!(b > a)) return null;
      return saidaSuave(entradaSuave(audio.slice(a, b)));
    };
    const segs: Float32Array[] = [];
    for (let k = 0; k < fon.length; k++) {
      const seg = await janela(k, fon);
      if (!seg) return null;
      segs.push(seg);
    }
    let fechou = false;
    if (p.fechar && !p.alongarFim) {
      const d0 = fimAudivel(segs[segs.length - 1], 24000);
      if (d0 !== null && d0 > -FECHO_LIMIAR) {
        const f2 = [...fon];
        f2[f2.length - 1] = f2[f2.length - 1].replace(/([.!…])([ˑ˸]?)$/u, (_, a: string, b: string) => a + (b ? DOBRO : MEIO_LONGO));
        const alt = await janela(f2.length - 1, f2);
        const d1 = alt ? fimAudivel(alt, 24000) : null;
        if (alt && d1 !== null && d1 <= d0 - FECHO_GANHO && d1 <= -FECHO_FECHADO) { segs[segs.length - 1] = alt; fechou = true; }
      }
    }
    const igual = igualarVolumes(segs, 24000);
    const total = igual.reduce((n, x) => n + x.length, 0);
    const audio = new Float32Array(total);
    let o = 0;
    for (const x of igual) { audio.set(x, o); o += x.length; }
    return { audio, fonemas: fon.join(" "), fechou };
  }
  /** Roda o modelo; `inicio` = início de cada som em amostras (null sem as durações ou se não fecham). */
  async function sintetizar(entrada: string, p: ParamsFrase, nEstilo?: number): Promise<{ audio: Float32Array; inicio: number[] | null }> {
    const ids = idsKokoro(entrada, VOCAB as Record<string, number>);
    // linha do vetor de estilo: pelo número de sons da entrada (ou de `nEstilo`, quando a entrada leva
    // uma frase de contexto que não deve mudar o estilo da frase)
    const n = Math.min(nEstilo ?? ids.length, 509);
    const base = await vozKokoro(voz.arquivo);
    const s = base.slice(n * 256, n * 256 + 256);
    // Metade 128–255 do vetor de estilo controla entonação e duração; 0–127 é o timbre (não mexemos).
    if (p.doador && (p.peso ?? 0) > 0) {
      const d = (await vozKokoro(p.doador)).subarray(n * 256, n * 256 + 256);
      for (let i = 128; i < 256; i++) s[i] = (1 - p.peso!) * s[i] + p.peso! * d[i];
    }
    const k = p.tom ?? 1;
    if (k !== 1) {
      const refs = await Promise.all(REFERENCIA_PT.map(vozKokoro));
      for (let i = 128; i < 256; i++) {
        const m = (refs[0][n * 256 + i] + refs[1][n * 256 + i] + refs[2][n * 256 + i]) / 3;
        s[i] = m + k * (s[i] - m);
      }
    }
    const out = await sessao.run({
      input_ids: new ort.Tensor("int64", BigInt64Array.from([0, ...ids, 0].map(BigInt)), [1, ids.length + 2]),
      style: new ort.Tensor("float32", s, [1, 256]),
      speed: velocidades(entrada, ids.length, p),
    });
    const audio = Float32Array.from(((out.waveform ?? Object.values(out)[0]) as ort.Tensor).data as Float32Array);
    const dur = out[SAIDA_DURACOES];
    if (!dur) return { audio, inicio: null };
    // início de cada som em amostras (o 1º quadro é a pausa de abertura)
    const q = Array.from(dur.data as Float32Array, Number);
    const inicio: number[] = [];
    let soma = q[0];
    for (let i = 1; i < q.length; i++) { inicio.push(soma * 600); soma += q[i]; }
    return { audio, inicio: Math.abs(soma * 600 - audio.length) < 600 ? inicio : null };
  }
  return motor;
}

/**
 * Fim de afirmação que não fecha. Em enumerações ("Como a reputação, os bens, os cargos e até mesmo o
 * corpo.") o "pʊ" final de "corpo" saía sussurrado e o último tom que se ouvia era o "COR" agudo
 * (+0,9 semitom sobre a mediana da frase): a frase soava inacabada, como lista que continua. As outras
 * afirmações terminam com a última sílaba grave (−2 a −12). Com o ponto final 50% mais longo a voz faz
 * essa sílaba com voz e grave (−11,8), sem mexer no resto (+80 ms). Mexer no tom depois (PSOLA) não
 * servia: o tom de lista não se separa do fim alto natural de outras frases ("expectaTIvas") e a
 * descida aplicada no fim rouco deixava saltos de tom.
 */
const FECHO_LIMIAR = 1.5;
/** A versão com o ponto mais longo só fica se o fim descer pelo menos isto (semitons)... */
const FECHO_GANHO = 3;
/** ...e terminar pelo menos isto abaixo da mediana. */
const FECHO_FECHADO = 5;

/**
 * Contexto das frases curtas. O Kokoro calcula cada som olhando a frase inteira, e em sequência curta
 * fala de outro jeito: com a mesma frase final ("…ele disse X."), as vogais de "mesmo", "você", "chegou"
 * e "sempre" abriam 100–150 Hz (F1 504/554/531/464 Hz contra 363/452/398/327 numa frase média: "mésmo",
 * "vocé") e a sílaba forte de "verdade" e "autodomínio" ficava 5–11 semitons mais alta que nas frases
 * médias e longas, que são estáveis entre si. A frase curta é gerada como a frase seguinte a esta (um
 * ponto as separa) e o áudio do contexto é cortado no silêncio do ponto (−45 a −65 dB): os sons ficam
 * como numa frase média (F1 dentro de 10–50 Hz). Só que depois de outra frase o tom vai descendo desde
 * a primeira palavra (pico em 19% da frase, a entonação de "desafio" corrigida antes); por isso o
 * contorno de tom vem da mesma frase gerada sozinha (transferirTom), e a pontuação dela continua
 * decidindo a entonação (pico em 49% da frase, como sem contexto: 44%). Sons do modelo já convertidos
 * (sotaque neutro: o contexto não é ouvido).
 */
const CONTEXTO = "ˈoŋtAŋ ˌaː tˈaɾʤi, depˈoɪz da ˈWlæ.";
/** Abaixo disto (em sons do modelo) a frase recebe o contexto; a partir de ~50 o modelo já é estável. */
export const CONTEXTO_MIN_SONS = 50;

/** Amostra de menor energia (janelas de 10 ms) no trecho do ponto que separa o contexto da frase. */
export function pontoDeCorte(x: Float32Array, iniPonto: number, iniEspaco: number): number {
  const a = Math.max(0, Math.round(iniPonto - 720)), b = Math.min(x.length, Math.round(iniEspaco + 480));
  const h = 240;
  let melhor = a, menor = Infinity;
  for (let i = a; i + h <= b; i += 60) {
    let e = 0;
    for (let j = i; j < i + h; j++) e += x[j] * x[j];
    if (e < menor) { menor = e; melhor = i + h / 2; }
  }
  return melhor;
}

/** Rampa de 5 ms no começo (o corte cai no silêncio, mas sem degrau). */
function entradaSuave(x: Float32Array): Float32Array {
  const r = Math.min(120, x.length);
  for (let i = 0; i < r; i++) x[i] *= i / r;
  return x;
}

/** Rampa de 5 ms no fim. */
function saidaSuave(x: Float32Array): Float32Array {
  const r = Math.min(120, x.length);
  for (let i = 0; i < r; i++) x[x.length - 1 - i] *= i / r;
  return x;
}

/** Som marcado com o sinal de extracurto: 1/3 da duração (na prática, o mínimo de 25 ms). */
const FATOR_EXTRACURTO = 0.33;
/** Som marcado com o sinal de meio longo: +50%. */
const FATOR_MEIO_LONGO = 1.5;

/** Sons do texto que viram entradas do modelo, na ordem. */
/**
 * Índice (em `tokens`) da última vogal da frase quando o fim foi alongado — a vogal ("aˑ.ˑ", depois de t/d)
 * ou o ponto final (".ˑ", fecho) — e nada além de pontuação vem depois dela. Nesses fins o token esticado
 * da vogal vira chiado (ver tirarChiadoFinal). Fora deles, null.
 */
export function vogalFinalAlongada(fonemas: string, tokens: string[]): number | null {
  if (!/(?:[ˑ˸][.!…]+[ˑ˸]?|[.!…][ˑ˸])$/u.test(fonemas)) return null;
  let k = tokens.length - 1;
  while (k >= 0 && /^[\s.,!?;:…]$/u.test(tokens[k])) k--;
  return k > 0 && VOGAIS_FIM.includes(tokens[k]) ? k : null;
}
const VOGAIS_FIM = "aeiouɐɛɔæyʊɪAIOWYQɑ";

function tokensKokoro(fonemas: string): string[] {
  const vocab = VOCAB as Record<string, number>;
  return [...fonemas].filter((c) => vocab[c] !== undefined);
}

/** Fator de duração de cada som que vai ao modelo (1 = como o modelo faz). */
export function fatoresDeDuracao(fonemas: string, d: Record<string, number> = {}): number[] {
  const vocab = VOCAB as Record<string, number>;
  const fator: number[] = [];
  for (const c of fonemas) {
    if (vocab[c] !== undefined) fator.push(d[c] && d[c] > 0 ? d[c] : 1);
    else if (c === EXTRACURTO && fator.length) fator[fator.length - 1] *= FATOR_EXTRACURTO;
    else if (c === MEIO_LONGO && fator.length) fator[fator.length - 1] *= FATOR_MEIO_LONGO;
    else if (c === MEIO_CURTO && fator.length) fator[fator.length - 1] *= 0.5;
    else if (c === DOBRO && fator.length) fator[fator.length - 1] *= 2;
    else if (c === DURACAO_NORMAL && fator.length) fator[fator.length - 1] = 1;
  }
  return fator;
}

/** Velocidade do Kokoro: um número só, ou um por som quando algum som tem duração própria. */
function velocidades(fonemas: string, n: number, p: ParamsFrase): ort.Tensor {
  const d = p.duracaoSom ?? {};
  const porSom = Object.values(d).some((f) => f !== 1) || fonemas.includes(EXTRACURTO) || fonemas.includes(MEIO_LONGO) || fonemas.includes(MEIO_CURTO) || fonemas.includes(DOBRO);
  if (!kokoroPorSom || !porSom) return new ort.Tensor("float32", Float32Array.from([p.vel]), [1]);
  const fator = fatoresDeDuracao(fonemas, d);
  const v = new Float32Array(n + 2).fill(p.vel);
  for (let i = 0; i < Math.min(n, fator.length); i++) if (fator[i] !== 1) v[i + 1] = p.vel / fator[i];
  return new ort.Tensor("float32", v, [n + 2]);
}

// ------------------------------------------------------------------ Piper
interface ConfigPiper {
  audio?: { sample_rate?: number };
  inference?: { noise_scale?: number; length_scale?: number; noise_w?: number };
  phoneme_id_map: Record<string, number[]>;
  num_speakers?: number;
}

const piperCache = new Map<string, { sessao: ort.InferenceSession; config: ConfigPiper }>();

export async function padraoPiper(voz: VozCatalogo): Promise<{ ruido: number; ruidoW: number }> {
  const c = piperCache.get(voz.id)?.config;
  return { ruido: c?.inference?.noise_scale ?? 0.667, ruidoW: c?.inference?.noise_w ?? 0.8 };
}

export async function carregarPiper(voz: VozCatalogo, progresso: Progresso): Promise<Motor> {
  let item = piperCache.get(voz.id);
  if (!item) {
    const cfgBuf = await baixar(`${voz.arquivo}.json`);
    const config = JSON.parse(new TextDecoder().decode(cfgBuf)) as ConfigPiper;
    if (!config.phoneme_id_map) throw new Error(`A configuração da voz ${voz.nome} não tem o mapa de fonemas.`);
    const modelo = await baixar(voz.arquivo, progresso, voz.tamanhoMb);
    const sessao = await ort.InferenceSession.create(new Uint8Array(modelo), { executionProviders: ["wasm"] });
    item = { sessao, config };
    piperCache.set(voz.id, item);
  }
  const { sessao, config } = item;
  const lengthBase = config.inference?.length_scale ?? 1;
  return {
    sampleRate: config.audio?.sample_rate ?? 22050,
    async gerar(texto, p) {
      texto = semPartes(texto);
      const escrito = p.escrita ? p.escrita(texto) : texto;
      const bruto = ipa(escrito);
      const fonemas = p.regras ? p.regras(bruto, escrito) : bruto;
      const { ids } = idsPiper(fonemas, config.phoneme_id_map);
      const feeds: Record<string, ort.Tensor> = {
        input: new ort.Tensor("int64", BigInt64Array.from(ids.map(BigInt)), [1, ids.length]),
        input_lengths: new ort.Tensor("int64", BigInt64Array.from([BigInt(ids.length)]), [1]),
        scales: new ort.Tensor(
          "float32",
          Float32Array.from([p.ruido ?? config.inference?.noise_scale ?? 0.667, lengthBase / p.vel, p.ruidoW ?? config.inference?.noise_w ?? 0.8]),
          [3],
        ),
      };
      if ((config.num_speakers ?? 1) > 1) feeds.sid = new ort.Tensor("int64", BigInt64Array.from([0n]), [1]);
      const out = await sessao.run(feeds);
      const t = (out.output ?? Object.values(out)[0]) as ort.Tensor;
      return { audio: Float32Array.from(t.data as Float32Array), fonemas };
    },
  };
}
