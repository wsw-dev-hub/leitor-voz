# Pesos q8 (os do app) x fp16 (kokoro-fp16-shards, mesmo autor): mesma voz e ajustes da persona Professor.
# Mede aspereza/rouquidão (HNR, jitter, shimmer) e quanto o espectro do q8 se afasta do fp16.
import sys, json, glob, unicodedata; sys.path.insert(0, "/home/claude/cortes"); sys.path.insert(0, "/tmp/tts-lab")
import numpy as np, onnxruntime as ort, parselmouth, librosa, soundfile as sf, exp, porsom
from parselmouth.praat import call
SR = 24000; N = lambda s: unicodedata.normalize("NFD", s)
# fp16 com as otimizações de grafo do ONNX Runtime ligadas dá NaN em parte das frases (fusão de operadores);
# desligadas, sai normal. No navegador o equivalente é graphOptimizationLevel: "disabled".
_o = ort.SessionOptions(); _o.graph_optimization_level = ort.GraphOptimizationLevel.ORT_DISABLE_ALL
SES = {"q8": ort.InferenceSession("/tmp/tts-lab/kokoro-q8.onnx", providers=["CPUExecutionProvider"]),
       "fp16": ort.InferenceSession("/tmp/fp16pkg/kokoro-fp16.onnx", _o, providers=["CPUExecutionProvider"])}
def estilo(n, doador="am_michael", peso=0.4, k=1.15):
    s = exp.VOZES["pm_santa"][n].copy(); s[128:] = (1 - peso) * s[128:] + peso * exp.VOZES[doador][n][128:]
    m = np.mean([exp.VOZES[r][n] for r in porsom.REF], axis=0); s[128:] = m[128:] + k * (s[128:] - m[128:]); return s
def sint(ps, q):
    ids = [exp.VOCAB[c] for c in N(ps) if c in exp.VOCAB][:509]
    w = SES[q].run(None, {"input_ids": np.array([[0, *ids, 0]], np.int64), "style": estilo(len(ids))[None].astype(np.float32), "speed": np.array([0.99], np.float32)})[0]
    return w.ravel().astype(np.float64)
def voz(w):
    s = parselmouth.Sound(w, SR)
    hnr = call(s.to_harmonicity_cc(0.01, 60, 0.1, 1.0), "Get mean", 0, 0)
    pp = call(s, "To PointProcess (periodic, cc)", 60, 400)
    jit = call(pp, "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3) * 100
    shi = call([s, pp], "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6) * 100
    return hnr, jit, shi
def logmel(w): return np.log(librosa.feature.melspectrogram(y=w.astype(np.float32), sr=SR, n_fft=1024, hop_length=240, n_mels=80) + 1e-6)
fon = []
for arq in ["/home/claude/fixar/fon.json", "/home/claude/agir/fon.json", "/home/claude/listas/fon.json"]:
    try: fon += [t["fon"] for t in json.load(open(arq))["trechos"]]
    except Exception: pass
fon = [f for f in fon if f.strip()][:24]
res = {"q8": [], "fp16": []}; dist = []; amostra = []; nan = 0
for ps in fon:
    w = {q: sint(ps, q) for q in SES}
    if not np.all(np.isfinite(w["fp16"])): nan += 1; continue
    for q in SES: res[q].append(voz(w[q]))
    a, b = logmel(w["q8"]), logmel(w["fp16"]); n = min(a.shape[1], b.shape[1])
    dist.append(np.mean(np.abs(a[:, :n] - b[:, :n])) * 20 / np.log(10) / 2)  # dB médio por faixa
    if len(amostra) < 4: amostra.append(w)
print(f"{len(fon)} frases; fp16 saiu NaN (sem áudio) em {nan}")
for q in SES:
    r = np.array(res[q]); print(f"{q:5s} HNR {np.nanmean(r[:,0]):5.2f} dB   jitter {np.nanmean(r[:,1]):4.2f}%   shimmer {np.nanmean(r[:,2]):5.2f}%")
d = np.array(res["fp16"]) - np.array(res["q8"])
print(f"fp16 − q8 por frase: HNR {np.nanmean(d[:,0]):+.2f} dB (melhor em {np.sum(d[:,0]>0)}/{len(d)}), jitter {np.nanmean(d[:,1]):+.2f}, shimmer {np.nanmean(d[:,2]):+.2f}")
print(f"diferença espectral média q8 x fp16: {np.mean(dist):.2f} dB")
sil = np.zeros(int(0.5 * SR)); partes = []
for w in amostra:
    for q in ("q8", "fp16"): x = w[q]; partes += [x / np.max(np.abs(x)) * 0.8, sil]
sf.write("/home/claude/q8-x-fp16.wav", np.concatenate(partes), SR)
