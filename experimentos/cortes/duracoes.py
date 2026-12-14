import sys; sys.path.insert(0, "/tmp/tts-lab")
import numpy as np, onnxruntime as ort, exp
S = ort.InferenceSession("/tmp/tts-lab/kokoro-dur.onnx", providers=["CPUExecutionProvider"])
REF = ["pf_dora", "pm_alex", "pm_santa"]
def duracoes(ps, voz="pm_santa", vel=0.9, k=1.3):
    ids = [exp.VOCAB[c] for c in ps if c in exp.VOCAB]; n = min(len(ids), 509)
    s = exp.VOZES[voz][n].copy()
    if k != 1:
        m = np.mean([exp.VOZES[r][n] for r in REF], axis=0); s[128:] = m[128:] + k * (s[128:] - m[128:])
    _, d = S.run(None, {"input_ids": np.array([[0, *ids, 0]], dtype=np.int64), "style": s[None].astype(np.float32), "speed": np.array([vel], dtype=np.float32)})
    d = d.ravel()[1:-1] * 25  # ms
    return [(c, int(v)) for c, v in zip([c for c in ps if c in exp.VOCAB], d)]
if __name__ == "__main__":
    for ps in sys.argv[1:]:
        print(ps, " ".join(f"{c}:{v}" for c, v in duracoes(ps)))
