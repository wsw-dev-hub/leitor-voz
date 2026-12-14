// Painel "Ajustes da voz local" do app: os mesmos controles do laboratório, por persona.
// Cada controle começa no valor que a persona calcula (automático); mexer grava um ajuste manual.
import type { Persona } from "../shared/types";
import { lerPronuncias } from "./lab/regras";
import { ajustesAutomaticos, ajustesDaPersona } from "./localPersona";

const pct = (v: number) => `${Math.round(v * 100)}%`;
const dec = (v: number) => v.toFixed(2).replace(".", ",");

interface Controle {
  campo: string;
  rotulo: string;
  min: number;
  max: number;
  passo: number;
  formato: (v: number) => string;
  dica: string;
}

export const CONTROLES_LOCAIS: Controle[] = [
  { campo: "tom", rotulo: "Tom", min: 0.8, max: 1.8, passo: 0.05, formato: (v) => (v < 1 ? `mais leve (${dec(v)})` : v > 1 ? `mais grave (${dec(v)})` : "original"), dica: "Acima de 1 a voz fica mais grave e madura; abaixo, mais leve." },
  { campo: "expressividade", rotulo: "Expressividade", min: 0, max: 0.6, passo: 0.01, formato: pct, dica: "Quanto a entonação varia. Mais alto: fala mais viva; mais baixo: mais contida." },
  { campo: "pausas", rotulo: "Pausas entre frases", min: 0.4, max: 2.5, passo: 0.05, formato: pct, dica: "Silêncio depois de ponto, pergunta e exclamação." },
  { campo: "contraste", rotulo: "Contraste das emoções", min: 0, max: 2, passo: 0.05, formato: pct, dica: "Quanto as marcações ([animado], [sussurrando]…) mudam o volume." },
  { campo: "enfase", rotulo: "Ênfase das *palavras*", min: 0, max: 2, passo: 0.1, formato: pct, dica: "Força das palavras marcadas com asteriscos." },
  { campo: "timbre", rotulo: "Timbre", min: -1, max: 1, passo: 0.05, formato: (v) => (Math.abs(v) < 0.03 ? "original" : v > 0 ? `encorpado ${pct(v)}` : `brilhante ${pct(-v)}`), dica: "Encorpado: menos agudos, mais corpo. Brilhante: mais presença." },
  { campo: "reforcoFinal", rotulo: "Vogal final das frases", min: 0, max: 10, passo: 0.5, formato: (v) => (v < 0.1 ? "sem reforço" : `+${v.toFixed(1).replace(".", ",")} dB`), dica: "A voz tende a sussurrar a última vogal da frase; o reforço a deixa audível." },
  { campo: "nitidezS", rotulo: "Nitidez do s", min: 0, max: 1.5, passo: 0.05, formato: (v) => (v < 0.03 ? "original" : pct(v)), dica: "Tira o chiado do s (\"pro-ché-ssu\"); o ch e o j não mudam." },
  { campo: "duracaoL", rotulo: "Duração do l", min: 0.5, max: 1.5, passo: 0.5, formato: (v) => (v < 0.75 ? "curto (25 ms)" : v > 1.25 ? "longo (75 ms)" : "normal (50 ms)"), dica: "O l no começo da sílaba (\"li-mites\", \"de-les\"). Curto evita a sensação de l esticado. Só nas vozes Kokoro." },
  { campo: "soproT", rotulo: "Sopro do t", min: 0, max: 14, passo: 2, formato: (v) => (v > 0 ? `−${v} dB` : "desligado"), dica: "Tira o chiado depois do t em \"tudo\", \"todo\", \"tosse\", que soa como sopro. Só nas vozes Kokoro." },
  { campo: "subidaPergunta", rotulo: "Subida da pergunta", min: 0, max: 10, passo: 1, formato: (v) => (v > 0 ? `até +${v} semitons` : "desligada"), dica: "Em perguntas de sim/não (\"Ele chegou?\"), o tom sobe na última sílaba forte, como em São Paulo e no Rio, só o necessário para soar pergunta e dentro da faixa da própria voz. Este valor é o limite da subida. Perguntas com \"o que\", \"quem\", \"onde\" continuam descendo. Só nas vozes Kokoro." },
  { campo: "brasileiro", rotulo: "Pronúncia brasileira", min: 0, max: 2, passo: 1, formato: (v) => ["desligada", "ligada", "sílabas marcadas"][v] ?? "", dica: "Corrige os traços do português de Portugal (vogais engolidas, l, lh, s final…)." },
];

const SOTAQUES: [string, string][] = [["", "Automático (pelo campo Idioma e sotaque)"], ["neutro", "Neutro"], ["paulistano", "Paulistano: r batido"], ["carioca", "Carioca: s chiado, r aspirado"]];

/** Monta o painel dentro de `el`. `persona()` devolve a persona ativa; `aoMudar` salva. */
export function montarAjustesLocais(el: HTMLElement, persona: () => Persona, aoMudar: () => void) {
  el.innerHTML = `
    <p class="ajustes-locais-nota">Os controles começam no valor que a persona calcula. O que você mexer fica gravado nesta persona.</p>
    ${CONTROLES_LOCAIS.map(
      (c) => `
      <div class="ajuste-local" data-campo="${c.campo}">
        <div class="rotulo-linha">
          <label for="al-${c.campo}">${c.rotulo}</label>
          <output id="al-${c.campo}-v" for="al-${c.campo}"></output>
        </div>
        <input type="range" id="al-${c.campo}" data-campo="${c.campo}" min="${c.min}" max="${c.max}" step="${c.passo}" />
        <small>${c.dica}</small>
      </div>`,
    ).join("")}
    <label>
      <span class="rotulo">Sotaque da voz local</span>
      <select id="al-sotaque">${SOTAQUES.map(([v, n]) => `<option value="${v}">${n}</option>`).join("")}</select>
    </label>
    <button type="button" class="btn-sec" id="al-restaurar">Voltar aos valores automáticos</button>
    <div class="ajuste-local pronuncias">
      <label for="al-pronuncias" class="rotulo">Pronúncias personalizadas</label>
      <textarea id="al-pronuncias" rows="4" spellcheck="false" placeholder="estoico = estóico&#10;Roraima = Rorâima"></textarea>
      <small>Uma palavra por linha: <em>palavra = como falar</em>. O acento escolhe a vogal e a sílaba forte: ó e é abertas, ô e ê fechadas. Vale para esta persona e não é apagado pelo botão acima.</small>
      <small id="al-pronuncias-v" aria-live="polite"></small>
    </div>`;

  const atualizar = () => {
    const p = persona();
    const efetivo = ajustesDaPersona(p) as unknown as Record<string, number | string>;
    const manual = p.ajustesLocais ?? {};
    for (const c of CONTROLES_LOCAIS) {
      const input = el.querySelector<HTMLInputElement>(`#al-${c.campo}`)!;
      const v = Number(efetivo[c.campo]);
      input.value = String(v);
      const out = el.querySelector<HTMLOutputElement>(`#al-${c.campo}-v`)!;
      out.textContent = c.formato(v) + (c.campo in manual ? "" : " (automático)");
    }
    el.querySelector<HTMLSelectElement>("#al-sotaque")!.value = String(manual.sotaque ?? "");
    const area = el.querySelector<HTMLTextAreaElement>("#al-pronuncias")!;
    if (document.activeElement !== area) area.value = p.pronuncias ?? "";
    resumoPronuncias(area.value);
    el.querySelector<HTMLButtonElement>("#al-restaurar")!.disabled = !Object.keys(manual).length;
  };

  el.addEventListener("input", (ev) => {
    const t = ev.target as HTMLInputElement;
    if (!t.dataset.campo) return;
    const p = persona();
    p.ajustesLocais = { ...(p.ajustesLocais ?? {}), [t.dataset.campo]: Number(t.value) };
    aoMudar();
    atualizar();
  });
  el.querySelector<HTMLSelectElement>("#al-sotaque")!.addEventListener("change", (ev) => {
    const p = persona();
    const v = (ev.target as HTMLSelectElement).value;
    const novo = { ...(p.ajustesLocais ?? {}) };
    if (v) novo.sotaque = v;
    else delete novo.sotaque;
    p.ajustesLocais = novo;
    aoMudar();
    atualizar();
  });
  const resumoPronuncias = (texto: string) => {
    const { mapa, invalidas } = lerPronuncias(texto);
    const n = Object.keys(mapa).length;
    const out = el.querySelector<HTMLElement>("#al-pronuncias-v")!;
    out.textContent = !n && !invalidas.length ? "Nenhuma pronúncia personalizada."
      : `${n} ${n === 1 ? "palavra" : "palavras"} com pronúncia própria.` + (invalidas.length ? ` Linha sem o formato "palavra = como falar": ${invalidas.slice(0, 3).join("; ")}.` : "");
    out.classList.toggle("aviso", invalidas.length > 0);
  };
  el.querySelector<HTMLTextAreaElement>("#al-pronuncias")!.addEventListener("input", (ev) => {
    const v = (ev.target as HTMLTextAreaElement).value;
    persona().pronuncias = v;
    resumoPronuncias(v);
    aoMudar();
  });
  el.querySelector<HTMLButtonElement>("#al-restaurar")!.addEventListener("click", () => {
    persona().ajustesLocais = {};
    aoMudar();
    atualizar();
  });
  return { atualizar, automaticos: () => ajustesAutomaticos(persona()) };
}
