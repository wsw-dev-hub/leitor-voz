// Listas lidas em partes ("janela deslizante") e com o volume dos itens igualado.
//
// Lida junto numa frase só (como faz juntarEnumeracoes), a lista vira o fim de uma frase longa e o
// modelo vai descendo o tom item a item: "Epicteto coloca de um lado: nossos julgamentos; os impulsos;
// os desejos; as aversões." saía com os itens a 141, 117, 114 e 105 Hz, o último 2,4 dB mais baixo e
// com a voz áspera (harmônicos/ruído 3,2 contra 6,5), na faixa grave em que a voz Santa perde firmeza.
// Lidos como frases soltas, os itens ficam na altura da voz (125–133 Hz), mas cada um fecha como
// afirmação. Gerando cada parte junto com a anterior e a seguinte e recortando só ela, a parte fica no
// meio de uma frase curta: mantém o tom de lista que continua e não carrega a descida da frase longa
// (121–135 Hz; o último item ainda fecha, com a voz limpa: 5,6).

/** Marca invisível entre as partes de uma lista (depois da vírgula, ponto e vírgula ou dois-pontos). */
export const PARTE_DE_LISTA = "⁣";

/** Põe a marca de parte depois de cada vírgula, ponto e vírgula ou dois-pontos seguidos de espaço. */
export function partirItens(texto: string): string {
  return texto.replace(/([,;:])(?!⁣)(\s+)/gu, `$1${PARTE_DE_LISTA}$2`);
}

/** Tira as marcas de parte (motores e trechos que não leem em partes). */
export function semPartes(texto: string): string {
  return texto.replaceAll(PARTE_DE_LISTA, "");
}

/** Marcador de item no começo da linha ("- ", "– ", "• ", "1.", "1)", "a)"). */
export const MARCADOR_ITEM = /^\s*(?:[-–—•]|\d{1,2}[.)]|[a-zA-Z][)])\s+/u;

/**
 * Corpo de um bloco [lista] … [/lista] numa frase só: um item por linha, ou separados por ";" ou por
 * ponto; marcadores ("- ", "1.", "a)") saem; os itens são ligados por vírgula (o último fecha com a
 * pontuação dele, ou ponto) e cada um vira uma parte.
 */
export function blocoDeLista(corpo: string): string {
  const itens = corpo
    .split(/\n+/u)
    .map((l) => l.replace(MARCADOR_ITEM, ""))
    .flatMap((l) => l.split(/(?<=[.;])\s+/u))
    .map((s) => s.trim())
    .filter((s) => /[\p{L}\p{N}]/u.test(s));
  if (!itens.length) return "";
  const texto = itens
    .map((it, k) => {
      const sem = it.replace(/[.;,:]+$/u, "");
      if (k < itens.length - 1) return `${sem},`;
      return /[!?…]$/u.test(it) ? it : `${sem}.`;
    })
    .join(" ");
  return partirItens(texto);
}

/** Nível da fala de um trecho (dB): percentil 90 da energia em janelas de 20 ms. */
export function nivelDaFala(x: Float32Array, sr: number): number {
  const h = Math.round(0.02 * sr);
  const e: number[] = [];
  for (let i = 0; i + h <= x.length; i += h) {
    let s = 0;
    for (let j = i; j < i + h; j++) s += x[j] * x[j];
    e.push(s / h);
  }
  if (!e.length) return -Infinity;
  e.sort((a, b) => a - b);
  return 10 * Math.log10(e[Math.floor(0.9 * (e.length - 1))] + 1e-12);
}

/** Quanto um item pode subir ou descer de volume para ficar com o nível dos outros (dB). */
export const GANHO_MAX_SOBE = 4;
export const GANHO_MAX_DESCE = 2;

/**
 * Iguala o volume das partes ao nível mediano delas (cada parte é uma frase entre pausas: um ganho
 * só por parte, sem degrau dentro dela). Os últimos itens de uma lista saíam até 5,5 dB mais baixos.
 */
export function igualarVolumes(partes: Float32Array[], sr: number): Float32Array[] {
  const niveis = partes.map((p) => nivelDaFala(p, sr));
  const validos = niveis.filter(Number.isFinite).sort((a, b) => a - b);
  if (validos.length < 2) return partes;
  const alvo = validos[validos.length >> 1];
  return partes.map((p, i) => {
    if (!Number.isFinite(niveis[i])) return p;
    const g = Math.max(-GANHO_MAX_DESCE, Math.min(GANHO_MAX_SOBE, alvo - niveis[i]));
    if (Math.abs(g) < 0.25) return p;
    const k = Math.pow(10, g / 20);
    return p.map((v) => v * k);
  });
}
