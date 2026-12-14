import subprocess, sys, re, os
tags=sys.argv[1:]; tot={t:[0,0,0,0.0,0.0] for t in tags}
for D in ["/home/claude/transf/app/","/home/claude/tremor/dump/","/home/claude/transf/"]:
    out=subprocess.run(["python3","/home/claude/cortes/transf_score2.py",*tags],env={**os.environ,"DIR":D},capture_output=True,text=True,cwd="/tmp/tts-lab").stdout
    for l in out.splitlines():
        m=re.match(r"(\S+)\s+saltos>2st\s+(\d+) >3st\s+(\d+) \| saltos de nota >4st\s+(\d+) maior/frase ([\d.]+) \| tremor ([\d.]+)",l)
        if m:
            t=m.group(1); a=tot[t]; a[0]+=int(m.group(2)); a[1]+=int(m.group(3)); a[2]+=int(m.group(4)); a[3]+=float(m.group(5))/3; a[4]+=float(m.group(6))/3
for t,a in tot.items(): print(f"{t:6s} saltos>2st {a[0]:3d}  >3st {a[1]:2d}  saltos de nota>4st {a[2]:3d}  maior/frase {a[3]:.2f}  tremor {a[4]:.2f}")
