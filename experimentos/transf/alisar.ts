import { readFileSync, writeFileSync } from "fs";
import { alturas, marcasDePeriodo, mudarTom } from "../../leitor-voz/src/lab/entonacao";
function ler(p: string): Float32Array { const b = readFileSync(p); let o = 12; while (o < b.length) { const id = b.toString("ascii", o, o + 4), n = b.readUInt32LE(o + 4); if (id === "data") return new Float32Array(b.buffer.slice(b.byteOffset + o + 8, b.byteOffset + o + 8 + n)); o += 8 + n + (n & 1); } throw 0; }
function gravar(p: string, x: Float32Array) { const h = Buffer.alloc(44); const n = x.length * 4; h.write("RIFF", 0); h.writeUInt32LE(36 + n, 4); h.write("WAVE", 8); h.write("fmt ", 12); h.writeUInt32LE(16, 16); h.writeUInt16LE(3, 20); h.writeUInt16LE(1, 22); h.writeUInt32LE(24000, 24); h.writeUInt32LE(96000, 28); h.writeUInt16LE(4, 32); h.writeUInt16LE(32, 34); h.write("data", 36); h.writeUInt32LE(n, 40); writeFileSync(p, Buffer.concat([h, Buffer.from(x.buffer)])); }
const sr = 24000, hop = 120, R = Number(process.env.R ?? 16); // ±R quadros de 5 ms
for (const k of process.argv.slice(2)) {
  const x = ler(`/home/claude/tremor/alisar/s${k}.wav`); const cl = new Float32Array(Math.floor(x.length / hop) + 1); const f = alturas(x, sr, hop, cl);
  const st = Array.from(f, (v) => (v > 0 ? 12 * Math.log2(v / 100) : NaN));
  // atravessa as consoantes: interpola, depois média ±R quadros só dentro do trecho entre a primeira e a última voz
  const idx = st.map((v, i) => (Number.isNaN(v) ? -1 : i)).filter((i) => i >= 0);
  const cheio = st.map((v, i) => { if (!Number.isNaN(v)) return v; const a = idx.filter((j) => j < i).pop(), b = idx.find((j) => j > i); if (a === undefined) return st[b!]; if (b === undefined) return st[a]; return st[a] + ((st[b] - st[a]) * (i - a)) / (b - a); });
  const liso = cheio.map((_, i) => { let s = 0, c = 0; for (let j = Math.max(0, i - R); j <= Math.min(cheio.length - 1, i + R); j++) { s += cheio[j]; c++; } return s / c; });
  const q = (t: number) => Math.min(f.length - 1, Math.max(0, Math.round(t / hop)));
  const ok = (i: number) => f[i] > 0 && cl[i] >= 0.45 && f[i] >= 85; // a voz rangida do fim fica como está
  const y = mudarTom(x, sr, marcasDePeriodo(x, sr, f, hop), (t) => (ok(q(t)) ? 100 * Math.pow(2, liso[q(t)] / 12) : 0), 0, Infinity, undefined, (t) => ok(q(t)));
  gravar(`/home/claude/tremor/alisar/l${k}.wav`, y);
}
