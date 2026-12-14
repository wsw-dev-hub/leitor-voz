import { describe, expect, it } from "vitest";
import { destinoDoArquivo, escolherArquivosDoHub, especificacao, faltando, limparPontas, mensagemDoHub, type EstadoPhonon } from "./phonon";
import { phononVozUrl, VOZES } from "./catalogo";
import { PADRAO } from "./ajustes";
import { falar } from "./prosodia";
import type { Motor, ParamsFrase } from "./motores";

describe("arquivos do Phonon escolhidos pela pessoa", () => {
  it("reconhece os arquivos pelo nome, inclusive com (1) de download repetido", () => {
    expect(destinoDoArquivo("config.json")).toBe("config.json");
    expect(destinoDoArquivo("tokenizer (1).json")).toBe("tokenizer.json");
    expect(destinoDoArquivo("model.q8.gguf")).toBe("model.q8.gguf");
    expect(destinoDoArquivo("model.q8 (2).gguf")).toBe("model.q8.gguf");
    expect(destinoDoArquivo("model.safetensors")).toBe("model.safetensors");
    expect(destinoDoArquivo("default-voice.safetensors")).toBe("voices/default.safetensors");
    expect(destinoDoArquivo("NuUr_x5V90hSHzCJ.safetensors")).toBe("voices/NuUr_x5V90hSHzCJ.safetensors");
    expect(destinoDoArquivo("leia-me.txt")).toBeNull();
    expect(destinoDoArquivo("voices.jsonl")).toBeNull();
  });
  it("diz o que falta para carregar", () => {
    const e: EstadoPhonon = { config: true, tokenizer: false, pesos: null, pesosMb: 0, vozes: [], versao: "" };
    expect(faltando(e)).toEqual(["tokenizer.json", "model.q8.gguf"]);
    expect(faltando({ ...e, tokenizer: true, pesos: "q8" })).toEqual([]);
  });
  it("monta os endereços: arquivos escolhidos e, para as vozes que faltam, o catálogo", () => {
    const pasta = "https://site/phonon-local/pt/";
    const e: EstadoPhonon = { config: true, tokenizer: true, pesos: "q8", pesosMb: 74.6, vozes: ["NuUr_x5V90hSHzCJ"], versao: "v" };
    const { quant, model } = especificacao(e, pasta, "NuUr_x5V90hSHzCJ");
    expect(quant).toBe("q8");
    expect(model.weights).toEqual({ q8: `${pasta}model.q8.gguf` });
    expect(model.config).toBe(`${pasta}config.json`);
    expect(model.voices.NuUr_x5V90hSHzCJ).toBe(`${pasta}voices/NuUr_x5V90hSHzCJ.safetensors`);
    expect(model.voices.qDeAnE4L4bk0BRz1).toBe(phononVozUrl("qDeAnE4L4bk0BRz1"));
    expect(Object.keys(model.voices).length).toBe(VOZES.filter((v) => v.motor === "phonon").length);
    expect(especificacao({ ...e, pesos: "f32" }, pasta, "x").model.weights).toEqual({ f32: `${pasta}model.safetensors` });
  });
  it("as seis vozes masculinas estão no catálogo", () => {
    expect(VOZES.filter((v) => v.motor === "phonon").map((v) => v.nome)).toEqual(["Davi", "Igor", "Kauã", "Vitor", "Otávio", "Marcelo"]);
    expect(VOZES.find((v) => v.id === "phonon-kaua")?.arquivo).toBe("6HftnVU1XqVBJS8t");
  });
});

describe("download do Phonon pelo Hugging Face", () => {
  it("escolhe config, tokenizer, pesos q8 e a voz padrão do repositório", () => {
    const lista = escolherArquivosDoHub([
      { rfilename: ".gitattributes" }, { rfilename: "README.md" }, { rfilename: "config.json", size: 1200 },
      { rfilename: "tokenizer.json", size: 2_000_000 }, { rfilename: "model.safetensors", size: 200e6 },
      { rfilename: "model.q8.gguf", size: 74.6e6 }, { rfilename: "default-voice.safetensors", size: 256_000 },
    ]);
    expect(lista.map((a) => a.destino)).toEqual(["config.json", "tokenizer.json", "model.q8.gguf", "voices/default.safetensors"]);
    expect(lista[2].tamanho).toBe(74.6e6);
  });
  it("sem o q8 usa os pesos f32; sem config diz o que falta", () => {
    expect(escolherArquivosDoHub([{ rfilename: "config.json" }, { rfilename: "tokenizer.json" }, { rfilename: "model.safetensors" }]).map((a) => a.arquivo)).toEqual(["config.json", "tokenizer.json", "model.safetensors"]);
    expect(() => escolherArquivosDoHub([{ rfilename: "tokenizer.json" }])).toThrow(/config\.json, model\.q8\.gguf/);
  });
  it("explica 401 (token) e 403 (termos não aceitos)", () => {
    expect(mensagemDoHub(401, "x")).toMatch(/token/);
    expect(mensagemDoHub(403, "x")).toMatch(/aceite os termos/);
    expect(mensagemDoHub(404, "model.q8.gguf")).toMatch(/model\.q8\.gguf/);
  });
});

describe("prosódia com a voz Phonon", () => {
  const motorFalso = () => {
    const chamadas: { texto: string; p: ParamsFrase }[] = [];
    const motor: Motor = {
      sampleRate: 24000,
      async gerar(texto, p) {
        chamadas.push({ texto, p });
        return { audio: new Float32Array(4800).fill(0.1), fonemas: "x" };
      },
    };
    return { motor, chamadas };
  };
  it("Phonon: texto sem as regras do espeak, só as pronúncias da pessoa, sem os ajustes de tom do Kokoro", async () => {
    const { motor, chamadas } = motorFalso();
    await falar("Ele e eu vamos com calma. Você vem?", { ...PADRAO, pronuncias: "calma = cáuma" }, motor, "phonon");
    expect(chamadas.length).toBe(2);
    for (const c of chamadas) {
      expect(c.p.regras).toBeUndefined();
      expect(c.p.temperatura).toBeCloseTo(0.3);
      expect(c.p.pergunta ?? 0).toBe(0);
      expect(c.p.fechar ?? false).toBe(false);
    }
    // a conjunção "e" fica (a lista do projeto a troca por "i" para o espeak)
    expect(chamadas[0].p.escrita!(chamadas[0].texto)).toBe("Ele e eu vamos com cáuma.");
  });
  it("Kokoro continua com os mesmos parâmetros", async () => {
    const { motor, chamadas } = motorFalso();
    await falar("Você vem?", { ...PADRAO }, motor, "kokoro");
    expect(chamadas[0].p.regras).toBeTypeOf("function");
    expect(chamadas[0].p.temperatura).toBeUndefined();
    expect(chamadas[0].p.pergunta).toBe(PADRAO.subidaPergunta);
    expect(chamadas[0].p.tom).toBe(PADRAO.tom);
  });
  it("a variação do Phonon sobe nos trechos marcados com emoção", async () => {
    const { motor, chamadas } = motorFalso();
    await falar("[animado] Vamos lá!", { ...PADRAO, variacaoPhonon: 0.3 }, motor, "phonon");
    expect(chamadas[0].p.temperatura!).toBeGreaterThanOrEqual(0.3);
    expect(chamadas[0].p.temperatura!).toBeLessThanOrEqual(1);
  });
});

describe("estalos nas pontas da fala do Phonon", () => {
  const sr = 24000;
  it("tira o estalo de 10 ms do começo e o do fim, sem mexer na fala", () => {
    const x = new Float32Array(sr * 2);
    for (let i = 0; i < 240; i++) x[i] = 0.01 * Math.sin(i); // estalo: 10 ms a −40 dB
    for (let i = Math.round(sr * 0.15); i < Math.round(sr * 1.5); i++) x[i] = Math.sin((2 * Math.PI * 140 * i) / sr); // fala
    for (let i = Math.round(sr * 1.7); i < Math.round(sr * 1.71); i++) x[i] = 0.015; // estalo no fim
    const y = limparPontas(x, sr);
    expect(Math.max(...Array.from(y.subarray(0, 240), Math.abs))).toBe(0);
    expect(Math.max(...Array.from(y.subarray(Math.round(sr * 1.6)), Math.abs))).toBe(0);
    for (let i = Math.round(sr * 0.15); i < Math.round(sr * 1.5); i += 997) expect(y[i]).toBe(x[i]);
  });
  it("fala sem estalos sai igual", () => {
    const x = Float32Array.from({ length: sr }, (_, i) => (i > 2400 && i < 20000 ? Math.sin(i / 20) : 0));
    expect([...limparPontas(x, sr)]).toEqual([...x]);
  });
});
