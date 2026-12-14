/**
 * Tema claro / noturno. A escolha fica salva no navegador; sem escolha, segue o sistema.
 * O <head> de cada página aplica o tema salvo antes de desenhar (sem piscar o claro).
 */
const CHAVE = "leitor-voz:tema";
type Tema = "claro" | "noturno";
const COR_BARRA: Record<Tema, string> = { claro: "#1a2238", noturno: "#0b0f1a" };

function atual(): Tema {
  return document.documentElement.dataset.tema === "noturno" ? "noturno" : "claro";
}

function aplicar(t: Tema, botao?: HTMLButtonElement | null): void {
  document.documentElement.dataset.tema = t;
  document.querySelector('meta[name="theme-color"]')?.setAttribute("content", COR_BARRA[t]);
  if (botao) {
    botao.setAttribute("aria-pressed", String(t === "noturno"));
    const r = botao.querySelector(".btn-tema-rotulo");
    if (r) r.textContent = t === "noturno" ? "Claro" : "Noturno";
    botao.title = t === "noturno" ? "Voltar ao tema claro" : "Usar o tema noturno";
  }
}

/** Liga o botão de tema da página (id="tema"). */
export function montarTema(): void {
  const botao = document.querySelector<HTMLButtonElement>("#tema");
  aplicar(atual(), botao);
  botao?.addEventListener("click", () => {
    const t: Tema = atual() === "noturno" ? "claro" : "noturno";
    aplicar(t, botao);
    try {
      localStorage.setItem(CHAVE, t);
    } catch {
      /* navegador sem armazenamento: vale só nesta visita */
    }
  });
}
