import sys; sys.path.insert(0, "/tmp/tts-lab"); sys.path.insert(0, "/home/claude/referencia")
import numpy as np
from exp import sintetiza, SR
def realce_s(x, sr=SR, corte=6.0, brilho=4.0, n=512, h=128):
    """Nos quadros de 's' (fricção aguda sem o pico grave do 'ch'): tira 2,2–4,5 kHz e reforça 6–9,5 kHz."""
    w = np.hanning(n); f = np.fft.rfftfreq(n, 1/sr)
    def banda(a, b): return (f >= a) & (f < b)
    ganho_db = np.zeros_like(f)
    ganho_db += np.interp(f, [1800, 2200, 4500, 5200], [0, -corte, -corte, 0], left=0, right=0)
    ganho_db += np.interp(f, [5200, 6000, 9500, 11000], [0, brilho, brilho, 0], left=0, right=0)
    quadros = range(0, len(x) - n, h)
    X = [np.fft.rfft(x[i:i+n] * w) for i in quadros]
    P = [np.abs(z)**2 for z in X]
    peso = []
    for p in P:
        alto = p[banda(3000, 10000)].sum(); grave = p[banda(80, 1500)].sum(); ch = p[banda(1300, 2300)].sum(); meio = p[banda(2500, 5000)].sum()
        fric = alto > 3 * grave and p.sum() > 1e-7
        peso.append(1.0 if fric and ch < meio * 10 ** (-11 / 10) else 0.0)
    peso = np.convolve(peso, np.ones(3) / 3, "same")  # sem liga-desliga brusco
    y = np.zeros(len(x) + n); norm = np.zeros(len(x) + n)
    for (i, z, pw) in zip(quadros, X, peso):
        g = 10 ** (ganho_db * pw / 20)
        y[i:i+n] += np.fft.irfft(z * g, n) * w; norm[i:i+n] += w * w
    norm[norm < 1e-6] = 1
    out = (y / norm)[:len(x)]; out[:n] = np.where(norm[:n] > 0.1, out[:n], x[:n])
    return out, np.array(peso)
if __name__ == "__main__":
    exec(open("/home/claude/cortes/chiado.py").read().split("CASOS = ")[0].split("import numpy as np")[1])
    for nome, ps in [("processo", "prˌosˈɛsʊ."), ("sapo", "sˈapʊ."), ("acho (ch)", "ˈaʃʊ."), ("chato (ch)", "ʃˈatʊ."), ("passa", "pˈasæ."), ("mesmo (z)", "mˈezmʊ."), ("casa (z)", "kˈazæ.")]:
        x = sintetiza(ps, "pm_santa", 0.9, 1.3); y, peso = realce_s(x)
        def bandas(z):
            f, segs = frics(z)
            if not segs: return "sem fricção"
            S = segs[0]; m = 10*np.log10(S[(f>2200)&(f<4500)].mean()); a = 10*np.log10(S[(f>6000)&(f<9500)].mean())
            return f"agudo−médio {a-m:+5.1f} dB"
        print(f"{nome:12s} antes {bandas(x):>22s}   depois {bandas(y):>22s}   quadros tratados {int((peso>0.5).sum())}")
