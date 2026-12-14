// Persona do app → ajustes do motor de voz local (o mesmo do laboratório).
// O ponto de partida é a voz aprovada no laboratório ("Santa madura"); a persona ajusta
// velocidade, tom, pausas, volume das emoções e de qual voz vem a entonação.
import { RITMOS } from "../shared/perfil";
import type { Entonacao, Idade, Persona, VoiceOption } from "../shared/types";
import { aplicarPredefinicao, PADRAO, type Ajustes } from "./lab/ajustes";

/** Vozes masculinas que rodam no navegador (a voz feminina foi descartada no laboratório). */
export const VOZES_LOCAIS: (VoiceOption & { mb: number })[] = [
  // a Santa vem primeiro: nas escolhas automáticas, ela ganha os empates (adulto, maduro, idoso)
  { id: "kokoro-santa", label: "Santa, grave e madura (Kokoro, 92 MB) ♂", sexo: "masculino", idade: "adulto", mb: 92 },
  { id: "kokoro-alex", label: "Alex, adulto (Kokoro, 92 MB) ♂", sexo: "masculino", idade: "adulto", mb: 92 },
  { id: "piper-cadu", label: "Cadu, locutor brasileiro (Piper, 63 MB) ♂", sexo: "masculino", idade: "adulto", mb: 63 },
  { id: "piper-faber", label: "Faber, locutor brasileiro (Piper, 63 MB) ♂", sexo: "masculino", idade: "adulto", mb: 63 },
  { id: "piper-jeff", label: "Jeff, locutor brasileiro (Piper, 63 MB) ♂", sexo: "masculino", idade: "jovem", mb: 63 },
];

export const VOZ_LOCAL_PADRAO = "kokoro-santa";

/** Tom (Kokoro): acima de 1 deixa a voz mais grave e madura. */
const TOM_IDADE: Record<Idade, number> = { crianca: 0.85, jovem: 1, adulto: 1.15, maduro: 1.3, idoso: 1.45 };

/**
 * De qual voz vem a entonação e quanto (o timbre continua o da voz escolhida).
 * Puck e Fenrir punham o ponto mais agudo nas primeiras palavras de afirmações, negações e
 * exclamações (5–14% da frase; 8 a 10 frases em 10): "EU não sei", "VOCÊS dançaram muito bem hoje!",
 * com a sensação de quem desafia. Michael e Santa (inglês) levam o pico para perto da tônica principal
 * (40–65%), como na Santa madura aprovada, e a exclamação volta a terminar mais alta que a afirmação.
 */
const ENTONACAO: Record<Entonacao, { doador: string; expressividade: number; pausas?: number; contraste?: number; enfase?: number }> = {
  conversa: { doador: "em_santa", expressividade: 0.25 },
  narrador: { doador: "am_michael", expressividade: 0.15 },
  professor: { doador: "am_michael", expressividade: 0.3, enfase: 1.3 },
  locutor: { doador: "em_santa", expressividade: 0.35, pausas: 0.9 },
  acolhedor: { doador: "am_michael", expressividade: 0.1, pausas: 1.15, contraste: 0.8 },
  dramatico: { doador: "em_santa", expressividade: 0.35, pausas: 1.2, contraste: 1.3, enfase: 1.5 },
  jornalistico: { doador: "am_michael", expressividade: 0.1, contraste: 0.7 },
  infantil: { doador: "em_santa", expressividade: 0.4, contraste: 1.2 },
};

const ENERGIA = {
  baixa: { contraste: 0.5, expressividade: -0.05, entonacaoPiper: -0.1 },
  media: { contraste: 0.7, expressividade: 0, entonacaoPiper: 0 },
  alta: { contraste: 1.1, expressividade: 0.1, entonacaoPiper: 0.15 },
} as const;

const limitar = (v: number, min: number, max: number) => Math.min(max, Math.max(min, v));

/** O campo "Idioma e sotaque" da persona escolhe o sotaque da voz local (paulistano, carioca ou neutro). */
export function sotaqueDaPersona(texto: string): Ajustes["sotaque"] {
  const t = texto.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
  if (/carioca|rio de janeiro|\brj\b|fluminense/.test(t)) return "carioca";
  if (/paulist|sao paulo|\bsp\b/.test(t)) return "paulistano";
  return "neutro";
}

/** Campos da voz local que a pessoa pode ajustar à mão no app. */
export const CAMPOS_LOCAIS = ["tom", "expressividade", "pausas", "contraste", "enfase", "timbre", "reforcoFinal", "nitidezS", "duracaoL", "soproT", "subidaPergunta", "brasileiro", "sotaque"] as const;

/** Ajustes calculados só pela persona (sem os ajustes manuais). */
export function ajustesAutomaticos(p: Persona): Ajustes {
  return ajustesDaPersona({ ...p, ajustesLocais: {} });
}

export function ajustesDaPersona(p: Persona): Ajustes {
  const base = aplicarPredefinicao({ ...PADRAO }, "referencia");
  const ent = ENTONACAO[p.entonacao];
  const en = ENERGIA[p.energia];
  const vel = RITMOS[p.ritmo].velocidade;
  const voz = VOZES_LOCAIS.some((v) => v.id === p.voz) ? p.voz : VOZ_LOCAL_PADRAO;
  return {
    ...base,
    voz,
    sotaque: sotaqueDaPersona(p.sotaque ?? ""),
    // 0,9 é a velocidade aprovada para o ritmo "natural"
    velocidade: limitar(0.9 * vel * (p.idade === "idoso" ? 0.95 : 1), 0.6, 1.4),
    pausas: limitar(base.pausas * (ent.pausas ?? 1) * (p.ritmo <= 2 ? 1.15 : p.ritmo >= 4 ? 0.9 : 1), 0.4, 2.5),
    contraste: limitar(en.contraste * (ent.contraste ?? 1), 0, 2),
    enfase: ent.enfase ?? base.enfase,
    tom: TOM_IDADE[p.idade],
    doador: ent.doador,
    expressividade: limitar(ent.expressividade + en.expressividade, 0, 0.6),
    variacaoEntonacao: limitar(base.variacaoEntonacao + en.entonacaoPiper, 0.2, 1.2),
    pronuncias: typeof p.pronuncias === "string" ? p.pronuncias.slice(0, 5000) : "",
    ...manuais(p),
  };
}

function manuais(p: Persona): Partial<Ajustes> {
  const out: Record<string, number | string> = {};
  for (const [k, v] of Object.entries(p.ajustesLocais ?? {})) {
    if (!(CAMPOS_LOCAIS as readonly string[]).includes(k)) continue;
    if (k === "sotaque" ? ["neutro", "paulistano", "carioca"].includes(String(v)) : Number.isFinite(Number(v))) out[k] = k === "sotaque" ? String(v) : Number(v);
  }
  return out as Partial<Ajustes>;
}
