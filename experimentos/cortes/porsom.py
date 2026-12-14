# Kokoro com velocidade por som (patch de 2 bytes) e saída das durações (patch anexado de 34 bytes).
import sys; sys.path.insert(0, "/tmp/tts-lab")
import numpy as np, onnxruntime as ort, exp
_b = bytearray(open("/tmp/tts-lab/kokoro-q8.onnx", "rb").read()); _b[92000216:92000218] = b"\x12\x00"
S = ort.InferenceSession(bytes(_b) + bytes.fromhex("3a20621e0a162f656e636f6465722f436c69705f6f75747075745f3012040a020801"), providers=["CPUExecutionProvider"])
REF = ["pf_dora", "pm_alex", "pm_santa"]; SR = 24000; Q = 600
def sintetiza(ps, voz="pm_santa", vel=0.9, k=1.3, fat=None):
    """fat: {índice do token (só tokens do vocabulário): fator de duração}"""
    toks = [c for c in ps if c in exp.VOCAB]; ids = [exp.VOCAB[c] for c in toks]; n = min(len(ids), 509)
    s = exp.VOZES[voz][n].copy()
    if k != 1:
        m = np.mean([exp.VOZES[r][n] for r in REF], axis=0); s[128:] = m[128:] + k * (s[128:] - m[128:])
    v = np.full(n + 2, vel, np.float32)
    for i, f in (fat or {}).items(): v[i + 1] = vel / f
    w, d = S.run(None, {"input_ids": np.array([[0, *ids, 0]], np.int64), "style": s[None].astype(np.float32), "speed": v})
    w = w.ravel(); d = d.ravel().astype(int); ini = np.concatenate([[0], np.cumsum(d)]) * Q
    return w, [(c, int(ini[i + 1]), int(ini[i + 2])) for i, c in enumerate(toks)]
