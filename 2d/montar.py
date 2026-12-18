"""roteiro2d.json (+ timings.json opcional {palavras:[{w,t0,t1}],beats:[[t0,t1],..]}) -> spec.json p/ motor.js"""
import json,sys,re
r=json.load(open(sys.argv[1])); tm=json.load(open(sys.argv[3])) if len(sys.argv)>3 else None
beats=r["beats"]; palavras=[]; t=0.4
if tm:
    palavras=tm["palavras"]
    for b,(a,c) in zip(beats,tm["beats"]): b["t0"],b["t1"]=a,c
else:
    for b in beats:
        ws=b["texto"].split(); d=max(2.0,len(ws)/2.4+0.4); b["t0"]=t; b["t1"]=t+d
        for i,w in enumerate(ws): palavras.append(dict(w=w,t0=t+0.2+i*(d-0.4)/len(ws),t1=t+0.2+(i+1)*(d-0.4)/len(ws)))
        t+=d
beats[0]["t0"]=0
json.dump(dict(beats=beats,palavras=palavras,fim=beats[-1]["t1"]+0.8),open(sys.argv[2],"w"),ensure_ascii=False)
print("duracao",beats[-1]["t1"])
