import { readFileSync } from "fs";
import { transferirTom, alturas } from "../../leitor-voz/src/lab/entonacao";
function ler(p: string): Float32Array { const b = readFileSync(p); let o = 12; while (o < b.length) { const id = b.toString("ascii", o, o + 4), n = b.readUInt32LE(o + 4); if (id === "data") return new Float32Array(b.buffer.slice(b.byteOffset + o + 8, b.byteOffset + o + 8 + n)); o += 8 + n + (n & 1); } throw 0; }
const dir = process.env.DIR!, K = Number(process.argv[2]), q0 = Number(process.argv[3]), q1 = Number(process.argv[4]);
const c = JSON.parse(readFileSync(dir + "casos.json", "utf8")).find((z: any) => z.k === K);
const x = ler(`${dir}x${K}.wav`), f = ler(`${dir}f${K}.wav`);
const y = transferirTom(x.slice(), 24000, c.inicioX, f, c.inicioF, c.tokens);
const D = (globalThis as any).__DBG; const cl = new Float32Array(Math.floor(y.length / 120) + 1); const fy = alturas(y, 24000, 120, cl);
console.log("qA", D.qA);
for (let k = q0; k < q1; k++) console.log(k, "x", D.fx[k].toFixed(0), "cl", D.clareza[k].toFixed(2), "d", D.d[k].toFixed(1), "ds", D.ds[k].toFixed(1), "peso", D.peso[k].toFixed(2), "refaz", D.refaz(k) ? 1 : 0, "-> y", fy[k].toFixed(0), "alvo", (D.fx[k] * Math.pow(2, D.ds[k] * D.peso[k] / 12)).toFixed(0), "marcas", D.marcas.filter((m: number) => m >= k * 120 && m < (k + 1) * 120).length);
