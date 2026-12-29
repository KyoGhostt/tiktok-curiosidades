import json,os,sys,re
sys.path.insert(0,'src')
import chain2d
tema=sys.argv[1]; out=sys.argv[2]; parte=int(sys.argv[3]) if len(sys.argv)>3 else 1
total=int(os.environ.get('TOTAL_PARTES','3')); ultima=os.environ.get('ULTIMA')=='1' or parte>=total
ex=json.load(open('2d/roteiros/chuva2.json'))
exemplo=json.dumps([ex['beats'][i] for i in (0,1,3,5,11,12,14,19,24)],ensure_ascii=False)
BGS={'rua','sala','burst','escuro','quadro','predio','ponte','fila','prefeitura','cozinha','mansao','telhados','cidade','mercado'}
FXS={'pilula','pop','nuvem','chuva','cora','vel','lupa','placa','svg','fila','multidao','obreiro','zzz'}
ELE={'zeca','prefeito','vovo','mulher','homem','chef','menino','guarda'}
final=("VIDEO UNICO E COMPLETO (sem partes, sem a palavra Parte, sem cliffhanger): misterio crescente, UM plot twist forte no final que muda o sentido do que veio antes, termine com pop 'FIM' e Zeca pedindo comentario do que acharam."
       if total==1 else "ESTA E A ULTIMA PARTE: resolva TODO o misterio com um twist satisfatorio, SEM cliffhanger; termine com pop 'FIM' e Zeca pedindo comentario do que acharam."
       if ultima else f"Termine em CLIFFHANGER com pop 'PARTE {parte+1}?'.")
sis=f"""Você escreve roteiros de vídeo animado 2D vertical, PT-BR, estilo 'Nessa cidade, <regra absurda>.' (série, plot twist, gancho final). Narrador é o Zeca (boné laranja, camisa amarela), 1a pessoa, humor seco, ~2.2 palavras/s, frases curtas.
Responda SÓ JSON: {{"titulo":"{tema}","voz":"pt-BR-AntonioNeural","beats":[...]}} com {"28 a 34 beats (total ~95-115s, OBRIGATORIO passar de 90s)" if total==1 else "22 a 28 beats (total ~75-95s)"}, cada beat 1 frase curta de 2-4s).
Cada beat: texto, chave (1-3 palavras do texto em destaque), bg, atores [{{p,x,y,s,emo,gesto,fala}}], fx, bgo, cam.
CENÁRIOS (bg): rua|sala|burst|escuro|quadro|predio|ponte|fila|prefeitura|cozinha|mansao|telhados|cidade|mercado.
  bgo: rua/cidade/prefeitura/mansao/mercado/ponte {{hora:dia|noite|cinza|fim}}; prefeitura {{sol:1}}; telhados {{e0,e1}} (0-1, cano que cresce); cidade {{pan}}; ponte {{u}} (0-1 obra avança); predio {{p0,p1,andares:[{{deco:mesa|tv|cama,atores:[{{p,x:210,s:1.0}}]}}]}}; burst {{cor:["#f7d34a","#f29a2e"]}}.
  ponte = obra com guindaste e placa; fila = saguão com guichês e painel de senha; mansao = noite com cerca; telhados = noite com cano gigante; cozinha, mercado, cidade = dia a dia.
p: zeca,prefeito,vovo,mulher,homem,chef,menino,guarda. x 100-480, y~620 (s 1.1-1.3; busto:1 com s 3.4 y 700 pra close-up). emo: smile,triste,medo,bravo,festa,choque. gesto: acenar,cima,apontar,ombros,abraco.
fx kinds: {{k:pilula,x,y,txt,t}}, {{k:pop,x,y,txt,fs,t,rot}}, {{k:nuvem,x,y,s,tipo:garoa|tempestade,t}}, {{k:chuva,n}}, {{k:cora,x,y}}, {{k:vel}}, {{k:lupa,x,y}}, {{k:placa,x,y,txt}},
  {{k:fila,seed}} (fila serpenteando com 12 pessoas diferentes, usar com bg fila), {{k:multidao,n,seed,y0,y1,emo}} (multidão variada), {{k:obreiro,x,y,s,seed,emo}} (operário), {{k:zzz,x,y}} (dorminhoco).
cam {{z0,z1}} 1.0-1.2 (opcional fx,fy = ponto de foco). binoculo:1 = máscara binóculo.
REGRAS DE RITMO (padrao dos virais: poucos personagens, muitos cortes): poucos personagens com papel claro (3 a 5), cenarios variados so quanto a historia pedir; nunca 3 beats seguidos no mesmo cenário; use multidão/fila/obreiro quando a cena pedir gente; pílulas de tempo/número ("2 ANOS DEPOIS").
ABERTURA OBRIGATORIA: o beat 0 usa bg 'cidade' (panoramica da cidade visivel ao fundo) com o texto "Nessa cidade, ..." falado e em destaque; nunca comece em fundo vazio/escuro.
Estrutura: gancho da regra absurda nos 2 primeiros segundos (beat 0), explicar, 3 exemplos em lugares diferentes, Zeca descobre algo, twist, close-up, final. {final}
Roteiro 100% ORIGINAL. Exemplos de beats (formato e variedade esperados): {exemplo}"""
if parte>1 and os.environ.get('CONTEXTO') and os.path.exists(os.environ['CONTEXTO']):
    sis+="\nCONTINUACAO: esta e a Parte %d de %d. O que JA aconteceu nas partes anteriores (mantenha personagens, lugares e regras; nao repita; avance a trama):\n%s"%(parte,total,open(os.environ['CONTEXTO']).read()[:3500])
# CEO (src/ceo.py): diretrizes do dia + pedidos de melhoria da ultima revisao (so le; se nao existirem, nada muda)
try: sis+="\nPADROES DE VIDEOS QUE VIRALIZARAM (referencias reais): narrador em 1a pessoa (muitas vezes uma crianca investigando a regra), gancho Nessa cidade nos 3 primeiros segundos, misterio crescente, UM plot twist forte no final, poucos personagens, regras simples de familia/vizinhos/horario.\n"
except Exception: pass
_cd=os.environ.get('CEO_DIR','/tmp/ceo')
try:
    d=''  # diretrizes dos canais PT/ES nao valem p/ o Zeca; so o feedback do CEO abaixo
    if d: sis+="\nSUGESTOES DO CEO (vieram dos canais PT/ES; ignore as que falam de fonte/Reddit, hashtags ou gancho fixo; o gancho do Zeca e sempre Nessa cidade, <regra absurda>):\n"+d
except Exception: pass
try:
    f=json.load(open(_cd+'/feedback/ultimo.json'))
    if f.get('decisao')=='melhorar': sis+="\nO CEO DEVOLVEU A VERSAO ANTERIOR. Corrija: "+json.dumps(f.get('melhorias',[])+f.get('problemas',[]),ensure_ascii=False)[:1500]
except Exception: pass
def limpar(r):
    # conserta em vez de falhar: cenario/ator/efeito invalido vira um valido
    r['beats']=[b for b in (r.get('beats') or []) if isinstance(b,dict) and str(b.get('texto','')).strip()]   # beat sem fala quebra o TTS
    bs=r['beats']; livres=[x for x in BGS if x not in {b.get('bg') for b in bs}]
    if bs: bs[0]['bg']='cidade'; bs[0].setdefault('bgo',{}); bs[0]['bgo']={**(bs[0]['bgo'] if isinstance(bs[0]['bgo'],dict) else {}),'hora':'dia'}   # abertura sempre com a cidade
    for b in bs:
        if b.get('bg','rua') not in BGS: b['bg']=livres.pop(0) if livres else 'rua'
        b['atores']=[a for a in b.get('atores',[]) if isinstance(a,dict) and a.get('p') in ELE]
        b['fx']=[f for f in b.get('fx',[]) if isinstance(f,dict) and f.get('k') in FXS]
def ok(r):
    limpar(r)
    bs=r['beats']; assert (20 if total==1 else 18)<=len(bs)<=40,'beats %d'%len(bs)
    for b in bs:
        assert b['texto'] and b.get('bg','rua') in BGS,'bg '+str(b.get('bg'))
        for a in b.get('atores',[]): assert a['p'] in ELE,'ator '+str(a.get('p'))
        for f in b.get('fx',[]): assert f.get('k') in FXS,'fx '+str(f.get('k'))
    b0=sum(len(b['texto'].split()) for b in bs)/2.2; assert 70<b0<118,'duracao %.0fs'%b0
    assert bs[0]['texto'].lower().lstrip(' "').startswith('nessa cidade'),'abertura deve comecar com Nessa cidade'
try:
    r,prov=chain2d.pergunta(sis,f"Tema/regra: {tema}",tokens=16000,validar=ok)
except Exception as e:
    print('ERRO roteiro:',e); sys.exit(1)
r['titulo']=tema if total==1 else f"{tema} (Parte {parte})"; r['voz']=r.get('voz') or 'pt-BR-AntonioNeural'
json.dump(r,open(out,'w'),ensure_ascii=False,indent=1); print('ok',len(r['beats']),'beats via',prov)
