"""voz3d.py roteiro.json OUT -> OUT/NN.mp3 + OUT/tempos.json (palavras com tempo). Roda no Actions (edge-tts)."""
import sys, os, json, asyncio, edge_tts
R, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True); r = json.load(open(R)); res = []
async def um(i, txt):
    c = edge_tts.Communicate(txt, r["voz"], rate=r.get("rate", "+0%"), boundary="WordBoundary"); ev = []
    with open(f"{OUT}/{i:02d}.mp3", "wb") as fh:
        async for ch in c.stream():
            if ch["type"] == "audio": fh.write(ch["data"])
            elif ch["type"] == "WordBoundary": ev.append([ch["offset"]/1e7, (ch["offset"]+ch["duration"])/1e7, ch["text"]])
    return ev
for i, t in enumerate(r["linhas"]): res.append(dict(texto=t, palavras=asyncio.run(um(i, t))))
json.dump(res, open(f"{OUT}/tempos.json", "w"), ensure_ascii=False)
