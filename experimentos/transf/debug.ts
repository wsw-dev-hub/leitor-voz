import { readFileSync } from "fs";
import { alturas, regiaoDaTonica } from "../../leitor-voz/src/lab/entonacao";
function ler(p: string): Float32Array { const b = readFileSync(p); let o = 12; while (o < b.length) { const id = b.toString("ascii", o, o + 4), n = b.readUInt32LE(o + 4); if (id === "data") return new Float32Array(b.buffer.slice(b.byteOffset + o + 8, b.byteOffset + o + 8 + n)); o += 8 + n + (n & 1); } throw 0; }
const dir = "/home/claude/transf/"; const K = Number(process.argv[2]);
const c = JSON.parse(readFileSync(dir + "casos.json", "utf8")).find((z: any) => z.k === K);
const x = ler(`${dir}x${K}.wav`), fonte = ler(`${dir}f${K}.wav`); const sr = 24000, hop = 120;
const inicioX = c.inicioX, inicioF = c.inicioF, n = Math.min(inicioX.length, inicioF.length);
const clareza = new Float32Array(Math.floor(x.length / hop) + 1), clF = new Float32Array(Math.floor(fonte.length / hop) + 1);
const fx = alturas(x, sr, hop, clareza), ff = alturas(fonte, sr, hop, clF);
const st = (f: number) => 12 * Math.log2(f / 100);
let i = 0;
const mapa = (t: number) => { if (t < inicioX[0]) return (inicioF[0] * t) / Math.max(1, inicioX[0]); while (i + 1 < n && inicioX[i + 1] <= t) i++; while (i > 0 && inicioX[i] > t) i--; const a = inicioX[i], b = i + 1 < n ? inicioX[i + 1] : x.length; const a2 = inicioF[i], b2 = i + 1 < n ? inicioF[i + 1] : fonte.length; return a2 + ((t - a) / Math.max(1, b - a)) * (b2 - a2); };
const reg = regiaoDaTonica(c.tokens, inicioX); const qA = Math.round(reg!.tA / hop);
const s = c.tokens.join(""); const ip = s.indexOf(process.argv[3] ?? "udˈ");
const q0 = Math.round((inicioX[ip] - 2400) / hop), q1 = Math.round((inicioX[Math.min(ip + 9, inicioX.length - 1)]) / hop);
console.log("qA", qA, "palavra quadros", q0, q1);
for (let k = q0; k <= q1; k++) {
  const tok = c.tokens[Math.max(0, inicioX.findIndex((v: number) => v > k * hop) - 1)];
  const m = Math.round(mapa(k * hop) / hop); const g = ff[Math.min(ff.length - 1, Math.max(0, m))];
  console.log(k, tok, "x", fx[k].toFixed(0), "cl", clareza[k].toFixed(2), "| fonte", g.toFixed(0), "clF", (clF[m] ?? 0).toFixed(2), "d", fx[k] && g ? (st(g) - st(fx[k])).toFixed(1) : "-");
}
