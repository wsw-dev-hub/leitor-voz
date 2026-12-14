import json, numpy as np, soundfile as sf, parselmouth
from parselmouth.praat import call
SR = 24000
casos = json.load(open("/tmp/dist-casos.json"))
for nome in casos:
    x, _ = sf.read(f"/tmp/{nome}-sem.wav"); y, _ = sf.read(f"/tmp/{nome}-app.wav")
    snd = parselmouth.Sound(x.astype(np.float64), SR); app = parselmouth.Sound(y.astype(np.float64), SR)
    man = call(snd, "To Manipulation", 0.005, 45, 500)
    pt = call(man, "Extract pitch tier")
    pa = app.to_pitch_ac(time_step=0.005, pitch_floor=45, pitch_ceiling=500, voicing_threshold=0.35)
    po = snd.to_pitch_ac(time_step=0.005, pitch_floor=45, pitch_ceiling=500, voicing_threshold=0.35)
    call(pt, "Remove points between", 0, snd.duration)
    for t, fa in zip(pa.xs(), pa.selected_array["frequency"]):
        fo = po.get_value_at_time(t)
        if fa > 0 and fo == fo and fo > 0: call(pt, "Add point", t, fa)
        elif fo == fo and fo > 0: call(pt, "Add point", t, fo)
    call([pt, man], "Replace pitch tier")
    out = call(man, "Get resynthesis (overlap-add)").values[0]
    sf.write(f"/tmp/{nome}-praat.wav", out[:len(x)], SR, subtype="FLOAT")
print("ok")
