import json,os,sys,urllib.request,re
tema=sys.argv[1]; out=sys.argv[2]; parte=sys.argv[3] if len(sys.argv)>3 else "1"
ex=json.load(open('2d/roteiros/chuva.json'))
exemplo=json.dumps(ex['beats'][:3]+ex['beats'][14:15]+ex['beats'][-1:],ensure_ascii=False)
sis=f"""Você escreve roteiros de vídeo animado 2D vertical, PT-BR, estilo 'Nessa cidade, <regra absurda>.' (série, plot twist, gancho final). Narrador é o Zeca (boné laranja, camisa amarela), 1a pessoa, humor seco, ~2.2 palavras/s, frases curtas.
Responda SÓ JSON: {{"titulo":"Nessa cidade, ... (Parte {parte})","voz":"pt-BR-AntonioNeural","beats":[...]}} com 22 a 28 beats (total ~75-95s, cada beat 1 frase curta de 2-4s).
Cada beat: texto, chave (1-3 palavras do texto em destaque), bg (rua|sala|burst|escuro|quadro|predio), atores [{{p,x,y,s,emo,gesto,fala}}], fx, bgo, cam.
p: zeca,prefeito,vovo,mulher,homem,chef,menino,guarda. x 100-480, y~620 (s 1.1-1.3; busto:1 com s 3.4 y 700 pra close-up). emo: smile,triste,medo,bravo,festa,choque. gesto: acenar,cima,apontar,ombros,abraco.
fx kinds: {{k:pilula,x,y,txt,t}}, {{k:pop,x,y,txt,fs,t,rot}}, {{k:nuvem,x,y,s,tipo:garoa|tempestade,t}}, {{k:chuva,n}}, {{k:cora,x,y}}, {{k:vel}}, {{k:lupa,x,y}}, {{k:placa,x,y,txt}}.
bgo: rua {{hora:dia|noite|cinza|fim}}. predio: {{p0,p1,andares:[{{deco:mesa|tv|cama,atores:[{{p,x:210,s:1.0}}]}}]}} (câmera vertical, p0=720,p1=0 sobe). cam {{z0,z1}} 1.0-1.2. binoculo:1 = máscara binóculo.
Estrutura: gancho regra absurda (beat 0), explicar, 3 exemplos, Zeca descobre algo, twist, close-up, final em cliffhanger com pop 'PARTE {int(parte)+1}?'. Use ≥6 cenários e ≥5 personagens, pilulas de tempo/número. Roteiro 100% ORIGINAL. Exemplo de beats: {exemplo}"""
# CEO (src/ceo.py): diretrizes do dia + pedidos de melhoria da ultima revisao (so le; se nao existirem, nada muda)
_cd=os.environ.get('CEO_DIR','/tmp/ceo')
try:
    d=open(_cd+'/diretrizes.md').read()[:1200]; sis+="\nDIRETRIZES DO CEO (obrigatorias):\n"+d
except Exception: pass
try:
    f=json.load(open(_cd+'/feedback/ultimo.json'))
    if f.get('decisao')=='melhorar': sis+="\nO CEO DEVOLVEU A VERSAO ANTERIOR. Corrija: "+json.dumps(f.get('melhorias',[])+f.get('problemas',[]),ensure_ascii=False)[:1500]
except Exception: pass
key=os.environ.get('GEMINI_API_KEY') or os.environ.get('GEMINI_API_KEY_2')
body=json.dumps({"model":"gemini-2.5-flash","temperature":0.9,"response_format":{"type":"json_object"},"messages":[{"role":"system","content":sis},{"role":"user","content":f"Tema/regra: {tema}"}]}).encode()
def ok(r):
    ELE={'zeca','prefeito','vovo','mulher','homem','chef','menino','guarda'};BG={'rua','sala','burst','escuro','quadro','predio'}
    bs=r['beats']
    assert 18<=len(bs)<=32
    for b in bs:
        assert b['texto'] and b.get('bg','rua') in BG
        for a in b.get('atores',[]): assert a['p'] in ELE
    b0=sum(len(b['texto'].split()) for b in bs)/2.2; assert 55<b0<120,b0
for i in range(3):
    try:
        rq=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",body,{"Authorization":"Bearer "+key,"Content-Type":"application/json"})
        t=json.load(urllib.request.urlopen(rq,timeout=120))['choices'][0]['message']['content']
        r=json.loads(re.sub(r'^```json|```$','',t.strip()))
        ok(r); json.dump(r,open(out,'w'),ensure_ascii=False,indent=1); print('ok',len(r['beats'])); break
    except Exception as e: print('tentativa',i,e)
else: sys.exit(1)
