// Vozes masculinas de locutores brasileiros que rodam no navegador, e onde baixar cada uma.
// Os arquivos são baixados pelo navegador de quem usa e ficam guardados (Cache Storage).

const JSD = "https://cdn.jsdelivr.net/npm";
export const HF = "https://huggingface.co";

export type MotorId = "kokoro" | "piper" | "phonon";

export interface VozCatalogo {
  id: string;
  motor: MotorId;
  nome: string;
  detalhe: string;
  /**
   * Kokoro: nome do arquivo de voz. Piper: URL do modelo (.onnx) — a configuração é o mesmo endereço + ".json".
   * Phonon: identificador da voz no catálogo gradium/phonon-voices (nome do arquivo .safetensors).
   */
  arquivo: string;
  tamanhoMb: number;
}

export const VOZES: VozCatalogo[] = [
  {
    id: "piper-cadu", motor: "piper", nome: "Cadu", tamanhoMb: 63,
    detalhe: "Piper, qualidade média, 22 kHz. Locutor brasileiro; a mais fácil de entender nas comparações.",
    arquivo: `${HF}/rhasspy/piper-voices/resolve/main/pt/pt_BR/cadu/medium/pt_BR-cadu-medium.onnx`,
  },
  {
    id: "piper-faber", motor: "piper", nome: "Faber", tamanhoMb: 63,
    detalhe: "Piper, qualidade média, 22 kHz. Locutor brasileiro.",
    arquivo: `${HF}/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx`,
  },
  {
    id: "piper-jeff", motor: "piper", nome: "Jeff", tamanhoMb: 63,
    detalhe: "Piper, qualidade média, 22 kHz. Locutor brasileiro.",
    arquivo: `${HF}/rhasspy/piper-voices/resolve/main/pt/pt_BR/jeff/medium/pt_BR-jeff-medium.onnx`,
  },
  {
    id: "piper-edresson", motor: "piper", nome: "Edresson", tamanhoMb: 63,
    detalhe: "Piper, qualidade baixa, 16 kHz.",
    arquivo: `${HF}/rhasspy/piper-voices/resolve/main/pt/pt_BR/edresson/low/pt_BR-edresson-low.onnx`,
  },
  {
    id: "kokoro-alex", motor: "kokoro", nome: "Alex", tamanhoMb: 92,
    detalhe: "Kokoro, 24 kHz. Tem controle de tom e de expressividade, mas pode soar menos brasileira.",
    arquivo: "pm_alex",
  },
  {
    id: "kokoro-santa", motor: "kokoro", nome: "Santa", tamanhoMb: 92,
    detalhe: "Kokoro, 24 kHz. Timbre mais grave e caloroso; pode soar menos brasileira.",
    arquivo: "pm_santa",
  },
  ...(
    [
      ["Davi", "NuUr_x5V90hSHzCJ"],
      ["Igor", "l7520SIXi14iEamd"],
      ["Kauã", "6HftnVU1XqVBJS8t"],
      ["Vitor", "mWgyMRkFED70QxQv"],
      ["Otávio", "JYtmeaysoaR0Wybf"],
      ["Marcelo", "qDeAnE4L4bk0BRz1"],
    ] as const
  ).map(([nome, arquivo]) => ({
    id: `phonon-${nome.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase()}`,
    motor: "phonon" as const,
    nome,
    tamanhoMb: 75,
    detalhe: "Phonon 40m (Gradium), 24 kHz, treinado em português do Brasil; lê o texto direto, sem os fonemas do espeak. Licença CC BY-NC 4.0: só uso não comercial.",
    arquivo,
  })),
];

/**
 * Phonon 40m em português (Gradium). O modelo é fechado no Hugging Face: o navegador não tem como
 * baixá-lo sozinho. A pessoa aceita os termos na página, baixa os arquivos e os escolhe uma vez no
 * laboratório (ver phonon.ts). As vozes vêm do catálogo público, ou também dos arquivos escolhidos.
 */
export const PHONON_REPO = "gradium/phonon-40m-pt";
export const PHONON_VOZES_REPO = "gradium/phonon-voices";
export const PHONON_MODELO_HF = `${HF}/${PHONON_REPO}`;
export const PHONON_VOZES_HF = `${HF}/${PHONON_VOZES_REPO}`;
export const phononVozUrl = (id: string) => `${PHONON_VOZES_HF}/resolve/main/voices/${id}.safetensors`;

/** Vozes masculinas usadas como "doadoras" de expressividade no Kokoro (só a entonação, não o timbre). */
export const DOADORES = [
  { id: "am_puck", nome: "Puck (inglês, enérgico)" },
  { id: "am_fenrir", nome: "Fenrir (inglês, vibrante)" },
  { id: "em_santa", nome: "Santa (espanhol, próximo do português)" },
  { id: "em_alex", nome: "Alex (espanhol)" },
  { id: "im_nicola", nome: "Nicola (italiano)" },
  { id: "am_michael", nome: "Michael (inglês, contido)" },
];

export const KOKORO_MODELO = Array.from({ length: 6 }, (_, i) => `${JSD}/kokoro-q8-shards@1.0.0/kokoro-q8.part${i}.bin`);
export const KOKORO_MODELO_MB = 92;
export const kokoroVozUrl = (nome: string) => `${JSD}/kokoro-js@1.2.1/voices/${nome}.bin`;

export const vozPorId = (id: string) => VOZES.find((v) => v.id === id) ?? VOZES[0];
