import { readFileSync, writeFileSync } from "fs";
import { transferirTom, entonarPergunta } from "../../leitor-voz/src/lab/entonacao";
function ler(p: string): Float32Array {
  const b = readFileSync(p); let o = 12;
  while (o < b.length) { const id = b.toString("ascii", o, o + 4), n = b.readUInt32LE(o + 4); if (id === "data") return new Float32Array(b.buffer.slice(b.byteOffset + o + 8, b.byteOffset + o + 8 + n)); o += 8 + n + (n & 1); }
  throw new Error("sem data");
}
function gravar(p: string, x: Float32Array) {
  const h = Buffer.alloc(44); const n = x.length * 4;
  h.write("RIFF", 0); h.writeUInt32LE(36 + n, 4); h.write("WAVE", 8); h.write("fmt ", 12); h.writeUInt32LE(16, 16); h.writeUInt16LE(3, 20); h.writeUInt16LE(1, 22);
  h.writeUInt32LE(24000, 24); h.writeUInt32LE(96000, 28); h.writeUInt16LE(4, 32); h.writeUInt16LE(32, 34); h.write("data", 36); h.writeUInt32LE(n, 40);
  writeFileSync(p, Buffer.concat([h, Buffer.from(x.buffer)]));
}
const dir = process.env.DIR ?? "/home/claude/transf/", tag = process.argv[2] ?? "out";
for (const c of JSON.parse(readFileSync(dir + "casos.json", "utf8"))) {
  const x = ler(`${dir}x${c.k}.wav`), f = ler(`${dir}f${c.k}.wav`);
  let y = transferirTom(x.slice(), 24000, c.inicioX, f, c.inicioF, c.tokens, (c.pergunta ?? (c.f.endsWith("?") ? 8 : 0)) > 0);
  if (c.f.endsWith("?")) y = entonarPergunta(y, 24000, c.tokens, c.inicioX, c.pergunta ?? 8);
  gravar(`${dir}${tag}${c.k}.wav`, y);
}
