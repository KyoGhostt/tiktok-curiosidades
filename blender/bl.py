"""Cliente: python3 bl.py 'codigo' | python3 bl.py -f arq.py   (espera a sessao live.py responder)"""
import sys, os, time
D = "/tmp/live"; src = open(sys.argv[2]).read() if sys.argv[1] == "-f" else sys.argv[1]
n = f"{int(time.time()*1000)}"; open(f"{D}/in/{n}.tmp", "w").write(src); os.rename(f"{D}/in/{n}.tmp", f"{D}/in/{n}.py")
for _ in range(1200):
    if os.path.exists(f"{D}/out/{n}.done"): print(open(f"{D}/out/{n}.log").read()[-1500:]); break
    time.sleep(0.2)
else: print("TIMEOUT")
