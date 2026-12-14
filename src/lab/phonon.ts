// Phonon 40m em português (Gradium), pelo pacote phonon-tts (WebAssembly, num worker próprio).
//
// O modelo é fechado no Hugging Face: o navegador não tem como baixá-lo sozinho (precisaria de uma
// chave). A pessoa aceita os termos na página do modelo, baixa os arquivos e os escolhe uma vez no
// laboratório. Eles são guardados no mesmo cache que o pacote phonon-tts lê (Cache Storage, por
// endereço), com endereços deste site que não existem no servidor: o pacote os encontra no cache e
// não tenta baixar. As vozes vêm do catálogo público gradium/phonon-voices, a não ser que a pessoa
// também tenha escolhido o arquivo delas.
//
// Licença do modelo: CC BY-NC 4.0 (sem uso comercial). Pacote phonon-tts: MIT ou Apache-2.0.

import { esticar } from "./audio";
import { HF, PHONON_REPO, phononVozUrl, VOZES, type VozCatalogo } from "./catalogo";
import type { Progresso } from "./download";
import { semPartes } from "./lista";
import type { Motor } from "./motores";

/**
 * Pasta do site com o pacote phonon-tts copiado inteiro, sem empacotar (ver vite.config.ts): o Vite 8
 * referencia o worker do pacote mas não o grava em dist/ quando ele é aberto de dentro de outro worker
 * (o do laboratório). O pacote é feito de módulos ES que dispensam empacotador, e o índice abre o
 * próprio worker e os .wasm pelo endereço dele mesmo.
 */
declare const __PHONON_PACOTE__: string;
const pacote = () => `${self.location.origin}/${__PHONON_PACOTE__}/`;

/** O mesmo cache do pacote phonon-tts (CACHE_NAME em phonon-tts/fetch.js). */
export const CACHE_PHONON = "phonon-tts-v1";
/** Pasta (só no cache, não no servidor) onde ficam os arquivos escolhidos. */
export const PASTA_PHONON = "/phonon-local/pt/";
const base = () => `${self.location.origin}${PASTA_PHONON}`;

/** Variação (temperatura) padrão do Phonon: a mesma do pacote. */
export const VARIACAO_PADRAO = 0.3;

/**
 * Onde guardar um arquivo escolhido, pelo nome (relativo à pasta), ou null se não for do Phonon.
 * Aceita os nomes como o Hugging Face baixa, inclusive com " (1)" que o navegador acrescenta em
 * downloads repetidos.
 */
export function destinoDoArquivo(nome: string): string | null {
  const limpo = nome.trim().replace(/\s*\(\d+\)(?=\.[^.]+$)/, "");
  const baixo = limpo.toLowerCase();
  if (baixo === "config.json") return "config.json";
  if (baixo === "tokenizer.json") return "tokenizer.json";
  if (baixo.endsWith(".gguf")) return "model.q8.gguf";
  if (baixo === "model.safetensors") return "model.safetensors";
  if (baixo === "default-voice.safetensors") return "voices/default.safetensors";
  if (baixo.endsWith(".safetensors")) return `voices/${limpo.slice(0, -".safetensors".length)}.safetensors`;
  return null;
}

export interface EstadoPhonon {
  config: boolean;
  tokenizer: boolean;
  /** Pesos disponíveis: q8 (model.q8.gguf, o mais rápido) ou f32 (model.safetensors). */
  pesos: "q8" | "f32" | null;
  pesosMb: number;
  /** Vozes cujos arquivos foram escolhidos (identificadores, sem a extensão). */
  vozes: string[];
  /** Muda quando os arquivos mudam (para o motor recarregar). */
  versao: string;
}

async function abrir(): Promise<Cache | null> {
  try {
    return await caches.open(CACHE_PHONON);
  } catch {
    return null;
  }
}

/** Guarda os arquivos escolhidos. Devolve os nomes guardados e os ignorados (não são do Phonon). */
export async function guardarArquivos(arquivos: File[]): Promise<{ guardados: string[]; ignorados: string[] }> {
  const cache = await abrir();
  if (!cache) throw new Error("Este navegador não deixa guardar arquivos (modo privado?). Abra o laboratório numa janela normal.");
  const guardados: string[] = [], ignorados: string[] = [];
  for (const a of arquivos) {
    const destino = destinoDoArquivo(a.name);
    if (!destino) {
      ignorados.push(a.name);
      continue;
    }
    await cache.put(`${base()}${destino}`, new Response(a, { headers: { "Content-Type": "application/octet-stream", "Content-Length": String(a.size) } }));
    guardados.push(a.name);
  }
  return { guardados, ignorados };
}

export async function estadoArquivos(): Promise<EstadoPhonon> {
  const vazio: EstadoPhonon = { config: false, tokenizer: false, pesos: null, pesosMb: 0, vozes: [], versao: "" };
  const cache = await abrir();
  if (!cache) return vazio;
  const pasta = base();
  const itens = (await cache.keys()).map((r) => r.url).filter((u) => u.startsWith(pasta)).map((u) => u.slice(pasta.length));
  const tamanho = async (nome: string) => Number((await cache.match(`${pasta}${nome}`))?.headers.get("Content-Length") ?? 0);
  const pesos = itens.includes("model.q8.gguf") ? "q8" : itens.includes("model.safetensors") ? "f32" : null;
  const pesosMb = pesos ? (await tamanho(pesos === "q8" ? "model.q8.gguf" : "model.safetensors")) / 1e6 : 0;
  const vozes = itens.filter((i) => i.startsWith("voices/")).map((i) => i.slice(7, -".safetensors".length)).sort();
  const versao = (await Promise.all(itens.sort().map(async (i) => `${i}:${await tamanho(i)}`))).join("|");
  return { config: itens.includes("config.json"), tokenizer: itens.includes("tokenizer.json"), pesos, pesosMb, vozes, versao };
}

// ------------------------------------------------------------------ download pelo Hugging Face, com token

export interface ArquivoDoHub {
  /** Caminho no repositório. */
  arquivo: string;
  /** Onde fica guardado (relativo à pasta). */
  destino: string;
  tamanho?: number;
}

/**
 * Arquivos do repositório que o Phonon usa, pelas mesmas regras do pacote (hub.js): config.json,
 * tokenizer.json, pesos q8 (ou f32) e a voz padrão do modelo. Lança um erro dizendo o que falta.
 */
export function escolherArquivosDoHub(siblings: { rfilename: string; size?: number }[]): ArquivoDoHub[] {
  const tem = new Map(siblings.map((s) => [s.rfilename, s.size]));
  const pesos = ["model.q8.gguf", "model.safetensors"].find((n) => tem.has(n));
  const falta = ["config.json", "tokenizer.json"].filter((n) => !tem.has(n));
  if (!pesos) falta.push("model.q8.gguf");
  if (falta.length) throw new Error(`O repositório ${PHONON_REPO} não tem ${falta.join(", ")}: o formato dele pode ter mudado.`);
  const lista: ArquivoDoHub[] = ["config.json", "tokenizer.json", pesos!].map((a) => ({ arquivo: a, destino: a, tamanho: tem.get(a) }));
  if (tem.has("default-voice.safetensors")) lista.push({ arquivo: "default-voice.safetensors", destino: "voices/default.safetensors", tamanho: tem.get("default-voice.safetensors") });
  return lista;
}

/** Mensagem para uma resposta de erro do Hugging Face. */
export function mensagemDoHub(status: number, arquivo: string): string {
  if (status === 401) return "O Hugging Face não aceitou o token. Confira se copiou o token inteiro (começa com hf_) e se ele não foi apagado.";
  if (status === 403) return `O token é válido, mas a conta ainda não tem acesso ao modelo. Abra ${HF}/${PHONON_REPO}, entre com a mesma conta do token e aceite os termos (a aprovação é automática).`;
  if (status === 404) return `O arquivo ${arquivo} não existe mais no repositório ${PHONON_REPO}.`;
  return `O Hugging Face respondeu ${status} ao baixar ${arquivo}.`;
}

const ERRO_DE_REDE =
  "Não foi possível falar com o Hugging Face (sem conexão, ou o navegador bloqueou o pedido). Tente de novo ou use o caminho manual: baixe os arquivos na página do modelo e escolha-os aqui.";

async function lerComProgresso(res: Response, aoLer: (n: number) => void): Promise<Blob> {
  if (!res.body) {
    const b = await res.blob();
    aoLer(b.size);
    return b;
  }
  const leitor = res.body.getReader();
  const partes: Uint8Array[] = [];
  let n = 0;
  for (;;) {
    const { done, value } = await leitor.read();
    if (done) break;
    partes.push(value);
    n += value.length;
    aoLer(n);
  }
  return new Blob(partes as BlobPart[]);
}

/**
 * Baixa o modelo (fechado: precisa do token de uma conta que aceitou os termos) e as vozes
 * masculinas do catálogo (público, sem token) e guarda tudo no cache que o Phonon lê.
 * O token só vai nos pedidos ao huggingface.co: o navegador o tira ao seguir o redirecionamento
 * para o servidor de arquivos, que recebe um endereço já assinado.
 */
export async function baixarDoHub(
  token: string,
  aoProgredir: (feitoMb: number, totalMb: number, arquivo: string) => void,
): Promise<{ arquivos: string[]; vozesFalharam: string[] }> {
  const t = token.trim();
  if (!/^hf_\w{10,}$/.test(t)) throw new Error("Cole um token de leitura do Hugging Face (começa com hf_).");
  const cache = await abrir();
  if (!cache) throw new Error("Este navegador não deixa guardar arquivos (modo privado?). Abra o laboratório numa janela normal.");
  const auth = { Authorization: `Bearer ${t}` };
  let res: Response;
  try {
    res = await fetch(`${HF}/api/models/${PHONON_REPO}/revision/main?blobs=true`, { headers: auth });
  } catch {
    throw new Error(ERRO_DE_REDE);
  }
  if (!res.ok) throw new Error(mensagemDoHub(res.status, "a lista de arquivos"));
  const info = (await res.json()) as { sha: string; siblings?: { rfilename: string; size?: number }[] };
  const lista = escolherArquivosDoHub(info.siblings ?? []);
  const vozes = VOZES.filter((v) => v.motor === "phonon");
  const totalMb = lista.reduce((n, a) => n + (a.tamanho ?? 0), 0) / 1e6 + vozes.length * 0.27;
  let feitoMb = 0;
  const pasta = base();
  const guardar = async (destino: string, blob: Blob) =>
    cache.put(`${pasta}${destino}`, new Response(blob, { headers: { "Content-Type": "application/octet-stream", "Content-Length": String(blob.size) } }));
  // primeiro baixa tudo, depois guarda: um download pela metade não deixa arquivos misturados
  const baixados: [string, Blob][] = [];
  for (const a of lista) {
    const url = `${HF}/${PHONON_REPO}/resolve/${info.sha}/${a.arquivo}`;
    let r: Response;
    try {
      r = await fetch(url, { headers: auth });
    } catch {
      throw new Error(ERRO_DE_REDE);
    }
    if (!r.ok) throw new Error(mensagemDoHub(r.status, a.arquivo));
    const antes = feitoMb;
    const blob = await lerComProgresso(r, (n) => aoProgredir(antes + n / 1e6, totalMb, a.arquivo));
    feitoMb = antes + blob.size / 1e6;
    baixados.push([a.destino, blob]);
  }
  for (const [destino, blob] of baixados) await guardar(destino, blob);
  // vozes do catálogo (público): sem token; uma voz que falhar ainda pode vir no primeiro uso
  const vozesFalharam: string[] = [];
  for (const v of vozes) {
    try {
      const r = await fetch(phononVozUrl(v.arquivo));
      if (!r.ok) throw new Error(String(r.status));
      const antes = feitoMb;
      const blob = await lerComProgresso(r, (n) => aoProgredir(antes + n / 1e6, totalMb, `voz ${v.nome}`));
      feitoMb = antes + blob.size / 1e6;
      await guardar(`voices/${v.arquivo}.safetensors`, blob);
    } catch {
      vozesFalharam.push(v.nome);
    }
  }
  return { arquivos: baixados.map(([d]) => d), vozesFalharam };
}

/** Apaga os arquivos escolhidos (as vozes baixadas do catálogo ficam). */
export async function apagarArquivos(): Promise<void> {
  const cache = await abrir();
  if (!cache) return;
  const pasta = base();
  for (const r of await cache.keys()) if (r.url.startsWith(pasta)) await cache.delete(r);
}

/** O que falta para carregar o modelo, em palavras (vazio se nada falta). */
export function faltando(e: EstadoPhonon): string[] {
  const f: string[] = [];
  if (!e.config) f.push("config.json");
  if (!e.tokenizer) f.push("tokenizer.json");
  if (!e.pesos) f.push("model.q8.gguf");
  return f;
}

/** Endereços que o pacote phonon-tts recebe: arquivos escolhidos, ou o catálogo para as vozes. */
export function especificacao(e: EstadoPhonon, pasta: string, vozPadrao: string) {
  const vozes: Record<string, string> = {};
  for (const v of VOZES.filter((x) => x.motor === "phonon")) {
    vozes[v.arquivo] = e.vozes.includes(v.arquivo) ? `${pasta}voices/${v.arquivo}.safetensors` : phononVozUrl(v.arquivo);
  }
  // voz escolhida que não está no catálogo do app (arquivo .safetensors avulso)
  for (const id of e.vozes) if (!vozes[id] && id !== "default") vozes[id] = `${pasta}voices/${id}.safetensors`;
  const quant = e.pesos ?? "q8";
  return {
    quant,
    model: {
      weights: { [quant]: `${pasta}${quant === "q8" ? "model.q8.gguf" : "model.safetensors"}` },
      tokenizer: `${pasta}tokenizer.json`,
      config: `${pasta}config.json`,
      voices: vozes,
      defaultVoice: vozPadrao,
    },
  };
}

/**
 * Tira os estalos isolados das pontas. Toda fala do Phonon começa com um estalo de 10 ms (~−40 dB do
 * pico), seguido de ~140 ms de silêncio, e às vezes termina com outro depois da última sílaba: o
 * corte de silêncio do laboratório os tomava por som e os deixava como um "tique". Trechos com som
 * mais curtos que 30 ms antes do primeiro trecho longo e depois do último viram silêncio; o meio não muda.
 */
export function limparPontas(x: Float32Array, sr: number): Float32Array {
  const h = Math.round(sr / 100);
  const n = Math.floor(x.length / h);
  if (n < 3) return x;
  const nivel = new Float32Array(n);
  let pico = 0;
  for (let k = 0; k < n; k++) {
    let s = 0;
    for (let i = k * h; i < (k + 1) * h; i++) s += x[i] * x[i];
    nivel[k] = Math.sqrt(s / h);
    pico = Math.max(pico, nivel[k]);
  }
  const limiar = pico * 10 ** (-40 / 20);
  const som = Array.from(nivel, (v) => v > limiar);
  const trechos: [number, number][] = [];
  for (let k = 0; k < n; ) {
    if (!som[k]) { k++; continue; }
    let j = k;
    while (j < n && som[j]) j++;
    trechos.push([k, j]);
    k = j;
  }
  const longos = trechos.filter(([a, b]) => b - a >= 3);
  if (!longos.length) return x;
  const inicio = longos[0][0] * h, fim = longos[longos.length - 1][1] * h;
  const y = x.slice();
  y.fill(0, 0, Math.max(0, inicio - h)); // 10 ms antes do primeiro som longo ficam (ataque da consoante)
  y.fill(0, Math.min(y.length, fim + 2 * h));
  return y;
}

// ------------------------------------------------------------------ motor (roda no worker do laboratório)

type Instancia = {
  synth(texto: string, op: { voice?: string; temperature?: number; signal?: AbortSignal }): Promise<Float32Array>;
  dispose(): void;
  sampleRate: number;
  threads: number;
  device: string;
};
let atual: { versao: string; tts: Instancia } | null = null;

export async function carregarPhonon(voz: VozCatalogo, progresso: Progresso): Promise<Motor> {
  const e = await estadoArquivos();
  const falta = faltando(e);
  if (falta.length) {
    throw new Error(
      `Faltam arquivos do Phonon: ${falta.join(", ")}. O modelo em português é fechado no Hugging Face: aceite os termos em huggingface.co/gradium/phonon-40m-pt, baixe os arquivos e escolha-os em "Arquivos do Phonon", no laboratório.`,
    );
  }
  if (!atual || atual.versao !== e.versao) {
    atual?.tts.dispose();
    atual = null;
    const { PhononTTS } = (await import(/* @vite-ignore */ `${pacote()}index.js`)) as typeof import("phonon-tts");
    const { quant, model } = especificacao(e, base(), voz.arquivo);
    const baixado = new Map<string, number>();
    const total = new Map<string, number>();
    const tts = (await PhononTTS.load({
      lang: "pt",
      quant,
      model,
      voices: [voz.arquivo],
      device: "cpu",
      threads: "auto",
      onProgress: (p) => {
        baixado.set(p.file, p.loaded);
        if (p.total) total.set(p.file, p.total);
        const soma = (m: Map<string, number>) => [...m.values()].reduce((a, b) => a + b, 0) / 1e6;
        progresso(soma(baixado), Math.max(soma(total), e.pesosMb));
      },
    }).catch((err: unknown) => {
      const m = err instanceof Error ? err.message : String(err);
      throw new Error(
        `O Phonon não conseguiu abrir os arquivos escolhidos (${m}). Confira se config.json, tokenizer.json e o modelo são os de huggingface.co/gradium/phonon-40m-pt e escolha-os de novo.`,
      );
    })) as unknown as Instancia;
    atual = { versao: e.versao, tts };
  }
  const tts = atual.tts;
  return {
    sampleRate: tts.sampleRate,
    async gerar(texto, p) {
      const limpo = semPartes(texto).replace(/\*/g, "").replace(/\s+/g, " ").trim();
      const escrito = p.escrita ? p.escrita(limpo) : limpo;
      let audio: Float32Array;
      try {
        audio = await tts.synth(escrito, { voice: voz.arquivo, temperature: p.temperatura ?? VARIACAO_PADRAO });
      } catch (err) {
        const m = err instanceof Error ? err.message : String(err);
        if (/fetch|voice|HTTP/i.test(m) && !e.vozes.includes(voz.arquivo)) {
          throw new Error(`Não foi possível baixar a voz ${voz.nome} do catálogo do Phonon (${m}). Escolha também o arquivo ${voz.arquivo}.safetensors em "Arquivos do Phonon".`);
        }
        throw err;
      }
      audio = limparPontas(audio, tts.sampleRate);
      // a velocidade muda depois, sem mudar o tom: o duration_delta do modelo é fixado ao carregar e,
      // medido, mudou a duração de forma irregular (+0,3: de 6% a 23% mais longa conforme a frase)
      if (Math.abs(p.vel - 1) > 0.01) audio = esticar(audio, tts.sampleRate, 1 / p.vel);
      return { audio, fonemas: `texto lido: ${escrito}` };
    },
  };
}

/** Threads e dispositivo do Phonon carregado (para a tela). */
export function infoPhonon(): { threads: number; device: string } | null {
  return atual ? { threads: atual.tts.threads, device: atual.tts.device } : null;
}
