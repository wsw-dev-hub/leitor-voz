// Voz local: gera a fala no próprio navegador com o motor do laboratório (Web Worker)
// e toca cada frase assim que fica pronta. No fim, entrega o arquivo WAV completo.
import type { Persona } from "../shared/types";
import { wav } from "./lab/audio";
import type { Pedido, Resposta } from "./lab/motor.worker";
import MotorWorker from "./lab/motor.worker?worker";
import { ajustesDaPersona } from "./localPersona";

export function vozLocalDisponivel(): boolean {
  return typeof Worker !== "undefined" && typeof WebAssembly !== "undefined" && typeof AudioContext !== "undefined";
}

let worker: Worker | null = null;
const ouvintes = new Map<string, (r: Resposta) => void>();

function motor(): Worker {
  if (worker) return worker;
  worker = new MotorWorker();
  worker.onmessage = (ev: MessageEvent<Resposta>) => {
    const r = ev.data;
    if (r.tipo !== "info") ouvintes.get(r.id)?.(r);
  };
  worker.postMessage({ tipo: "info" } satisfies Pedido);
  return worker;
}

/** Toca partes de áudio em sequência, sem buracos entre elas. */
class Tocador {
  private ctx = new AudioContext();
  private cursor = 0;
  private fim: (() => void) | null = null;
  private ultima: AudioBufferSourceNode | null = null;
  terminou = false;

  tocar(x: Float32Array, sr: number) {
    const b = this.ctx.createBuffer(1, x.length, sr);
    b.copyToChannel(x as Float32Array<ArrayBuffer>, 0);
    const s = this.ctx.createBufferSource();
    s.buffer = b;
    s.connect(this.ctx.destination);
    const t = Math.max(this.ctx.currentTime + 0.08, this.cursor);
    s.start(t);
    this.cursor = t + b.duration;
    this.ultima = s;
    s.onended = () => {
      if (s === this.ultima && this.fim) this.fim();
    };
  }

  /** Resolve quando a última parte agendada acabar de tocar. */
  esperarFim(): Promise<void> {
    if (!this.ultima || this.ctx.currentTime >= this.cursor) return Promise.resolve();
    return new Promise((ok) => (this.fim = ok));
  }

  parar() {
    this.terminou = true;
    this.fim?.();
    void this.ctx.close().catch(() => {});
  }
}

export interface LeituraLocal {
  /** Resolve com o WAV completo quando a geração termina (a reprodução pode continuar). */
  arquivo: Promise<Blob>;
  /** Resolve quando a reprodução termina ou é interrompida. */
  reproducao: Promise<void>;
  cancelar: () => void;
}

/**
 * Gera e toca. Precisa ser chamada a partir de um clique (o navegador só libera o som assim).
 * aoEtapa recebe as mensagens de progresso (baixando a voz, frase 3 de 9…).
 */
export function lerLocal(texto: string, persona: Persona, aoEtapa: (texto: string, fracao?: number) => void, tocar = true): LeituraLocal {
  const w = motor();
  const id = Math.random().toString(36).slice(2);
  const tocador = tocar ? new Tocador() : null;
  let cancelado = false;
  // Quando o aparelho gera mais devagar do que a fala dura, tocar a primeira frase de imediato
  // deixaria buracos no meio da leitura. Então guardamos as frases até que o que já está pronto
  // cubra o tempo estimado para gerar o resto.
  const fila: { audio: Float32Array; sr: number }[] = [];
  let tocando = false;
  let inicioGeracao = 0;
  let fracao = 0;
  let pronto = 0; // segundos de áudio já gerados
  const soltar = () => {
    if (!tocador || tocador.terminou) return;
    for (const p of fila.splice(0)) tocador.tocar(p.audio, p.sr);
  };
  const talvezComecar = (fim = false) => {
    if (tocando) return soltar();
    const decorrido = (performance.now() - inicioGeracao) / 1000;
    const taxa = pronto / Math.max(decorrido, 0.05); // segundos de fala por segundo de geração
    const total = fracao > 0 ? pronto / fracao : pronto;
    const falta = Math.max(0, total - pronto) / Math.max(taxa, 0.01);
    if (fim || pronto >= falta * 1.15) {
      tocando = true;
      soltar();
    }
  };
  let resolverReproducao!: () => void;
  const reproducao = new Promise<void>((ok) => (resolverReproducao = ok));

  let abortar = () => {};
  const arquivo = new Promise<Blob>((ok, falha) => {
    abortar = () => {
      ouvintes.delete(id);
      const e = new Error("Leitura cancelada.");
      e.name = "AbortError";
      falha(e);
    };
    ouvintes.set(id, (r) => {
      if (r.tipo === "etapa") {
        if (r.fracao === 0 && /Gerando/.test(r.texto)) inicioGeracao = performance.now();
        if (r.fracao !== undefined && /frase/.test(r.texto)) fracao = r.fracao;
        aoEtapa(tocando || !/frase/.test(r.texto) ? r.texto : `${r.texto} (preparando para tocar sem pausas)`, r.fracao);
      } else if (r.tipo === "parte") {
        fila.push({ audio: r.audio, sr: r.sampleRate });
        pronto += r.audio.length / r.sampleRate;
        talvezComecar();
      } else if (r.tipo === "erro") {
        ouvintes.delete(id);
        tocador?.parar();
        resolverReproducao();
        const e = new Error(r.mensagem === "cancelado" ? "Leitura cancelada." : r.mensagem);
        if (r.mensagem === "cancelado") e.name = "AbortError";
        falha(e);
      } else if (r.tipo === "pronto") {
        ouvintes.delete(id);
        talvezComecar(true);
        ok(wav(r.audio, r.sampleRate));
        if (tocador) void tocador.esperarFim().then(resolverReproducao);
        else resolverReproducao();
      }
    });
  });

  w.postMessage({ tipo: "gerar", id, texto, ajustes: ajustesDaPersona(persona), partes: true } satisfies Pedido);

  return {
    arquivo,
    reproducao,
    cancelar: () => {
      if (cancelado) return;
      cancelado = true;
      tocador?.parar();
      resolverReproducao();
      abortar(); // a interface libera na hora; o motor para no fim da frase em andamento
      w.postMessage({ tipo: "cancelar", id } satisfies Pedido);
    },
  };
}
