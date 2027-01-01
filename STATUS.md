# STATUS — Curioso em Alta (leia SÓ este arquivo ao retomar o trabalho)
Atualizado: 15/11/2026. Detalhes antigos: arquivo/HISTORICO.md. Motivos: DECISOES.md.

## Estado atual (canal PT @curiosoemalta.br)
- 3 vídeos por dia, 12h / 17h / 20h (Brasília). Domingo é folga, sem vídeo (`src/schedule.py`).
- Todo vídeo tem 5:00. Uma história vira de 1 a 5 partes conforme o tamanho do relato (`story.plano`); título "Parte X de N".
- Uma voz por história: Antonio (M) ou Francisca (F), edge-tts, PPM=200 (ainda sem validar numa geração nova).
- Fundo sorteado por história: Minecraft (peso 0,5), GTA mega ramp (3 clipes) e Subway Surfers (3 clipes) da biblioteca em `fundos/aprovados.txt`. GTA e Subway usam cores calmas.
- Histórias: relatos reais do Reddit (12 comunidades) acumulados por `banco.yml`; se faltar, o robô cria uma original.
- Buffer grátis: no máximo 10 agendados por canal. O Telegram avisa postado, erro, fila vazia e chave perto de vencer.
- Horário (12/17/20) e hashtags são testados pelo otimizador, mas só valem para vídeos novos; o que já está agendado nunca muda.

## Workflows (horários de Brasília)
| Arquivo | Quando | Para quê |
|---|---|---|
| `gerar-semana.yml` | domingo e quarta, 06h (ou manual) | repõe o estoque (padrão 18 partes = 1 semana sem domingo) |
| `fila.yml` | a cada 3 h (ou manual: `acao` = retomar, pausar, estado) | completa o Buffer na ordem das partes |
| `banco.yml` | a cada 2 h | pede feeds ao Reddit com espera e guarda relatos em `estado/<idioma>/banco.json` (máx. 120) |
| `monitor.yml` | 06h30, 12h30, 18h30, 21h30 | avisos no Telegram |
| `otimizar.yml` | todo dia 09h30 (ou manual: rodar, simular, schema, fontes) | lê views no Buffer, testa horários e hashtags |
| `biblioteca.yml` | manual | traz fundos novos: `drive=<link> nome=<jogo>`, `normalizar=conferir` (quadros) ou `amostra:<prefixo>` |
Os demais (`fundos-*`, `fontes-reddit`, `sondar-subs`, `legendas-limpar`, `telegram-conectar`) são testes e manutenção, rodam só manual.

## Branches
`media` (vídeos, limpa o que foi postado há mais de 1 h), `estado` (fila.json, otimizacao.json, banco.json), `previews` (quadros de conferência).

## 13/11: US (en) REATIVADO (canal curioustrending no Buffer). YouTube DESLIGADO (fora do Buffer): gerar-semana sem YT_SHORT/YT_COMPLETO/agendar, workflows do YT movidos para arquivo/youtube (ver arquivo/LEIA-ME.md).
## Canais EN e ES (código pronto; ES e EN rodando)
- `src/lang.py` (LANG_CODE = pt | en | es). EN: canal `curioustrending`, ET 12h/18h/21h, PPM 175. ES: `curiosoenalza`, Cidade do México 12h/18h/21h, PPM 200.
- Estado separado por idioma em `en/` e `es/`; PT continua na raiz e não depende de LANG_CODE.
- O cron NÃO inclui en/es. Só ligar quando o dono mandar. Há 1 vídeo de teste de cada idioma no estoque, aguardando aprovação.
- Nomes ainda em decisão: Curious Trending vs Trending Curiosity; Curioso en Alza vs Tendencia.

## Como reverter (git revert <commit> e push, ou pedir ao Claude)
- Roteiro com pergunta central e capa com título: 402f366 e bd0287e (só vale para histórias geradas depois).
- Escolha de histórias (12 comunidades, top + controversial): c9237cf e e633d17.
- Multi-idioma: commits "Multi-idioma ...". Banco de histórias: apagar `banco.yml` e as linhas `_banco()` de `story.py`.
- Tirar um fundo do sorteio: apagar a linha dele em `fundos/aprovados.txt`.

## Pendências
- Decidir: apagar o estoque antigo (vídeos de 1–2 min) e regenerar em 5 min; filtro de temas sensíveis.
- Validar PPM=200 numa geração nova; conferir no TikTok se a capa (quadro em 1,5 s) foi respeitada.
- Áudio mudo no TikTok: causa desconhecida; o dono avisa se repetir (plano B: mudar o timbre da voz).
- Dono vai subir zips do Drive (slime, sabonete, Roblox, mais Subway/GTA): rodar `biblioteca`, conferir quadros, aprovar.
- Desativar o GitHub Pages (o workflow "pages build" falha). Ação do dono.
- Chave do Buffer vence ~25/10/2027: ao trocar, atualizar `BUFFER_KEY_CREATED` em `monitor.yml`.
- vidIQ (plano grátis, 150 créditos/mês) só roda nas sessões do Claude; uso manual, ~1x por semana.

## 07/11 — Canal US (EN) DESATIVADO
- Motivo: usuario troca o canal US do Buffer pelo YouTube. Codigo EN (src/lang.py etc.) intacto.
- Removido "en" de: banco.yml, fila.yml, gerar-semana.yml (padrao "todos"), monitor.yml.
- Reativar: voltar a incluir "en" nesses 4 workflows (ou rodar manualmente com lang=en) + reconectar TikTok US no Buffer.
- Proximo: conectar YouTube no Buffer (Shorts auto; longos manual), confirmar ID do canal.

## 07/11 — YouTube (canal curiosoemalta, Buffer id 6aeeb178e29c69a1718e4a04)
- Canal US (EN) desativado nos workflows (reativar: incluir "en" em banco/fila/gerar-semana/monitor).
- Shorts (<=3 min, vertical): Buffer YouTube; src/yt_short.py faz resumo ~90 s por historia -> release yts-<id> -> agenda 18h/21h seg-sab. Teste em yt-teste.yml.
- Video completo (16:9, <=105 MB): src/yt_longo.py; fica em release RASCUNHO yt-<id> (max 7); yt-diario.yml publica 1/dia 12h seg-sab; ZAP do usuario (GitHub New Release -> YouTube Upload Video, Public) envia.
- Upload direto pela API do Google fica PRIVADO/travado ate auditoria (secrets YT_* existem, token expira em 7 dias em modo Teste): nao usar.
- Zapier MCP: YouTube conectado (so executa na sessao; nao cria Zaps).

## 09/11 — Duracao e roteiro (analise por comunidade)
- Dados (Buffer): BR ~1 min = 44% visto, ~585 views; 5:00 = ~15% visto; ES 5:00 = 8% visto, ~190 views. Gente sai em 25-50 s.
- Fim do 5:00 fixo: cada historia sorteia 1:30/2:00/2:30 (lang.py alvo_opcoes, POR comunidade; ALVO_MIN no ambiente forca). Comparar retencao por duracao e por comunidade (BR, ES, US sempre separados).
- Roteiro: toda parte >=2 abre com mini-resumo; gancho a cada ~100 palavras; final com pergunta polemica. Historias de trabalho/chefe/vinganca/relacionamento vem primeiro (_PREF em story.py).
- Reverter: git revert do commit "Duracao 1:30-2:30..." (volta ao 5:00).
- CEREBRO v2 (09/11): cerebro.py + cerebro.yml (diario coleta; SO muda pesos aos domingos, passo max 15 pts). Avalia historia inteira (todas as partes, 7+ dias) com views, retencao, curtidas, comentarios, compartilhamentos. Saida na branch `analises` (<lang>/RELATORIO.md, cerebro.json, historias.json) - Claude le com git fetch origin analises. story.py le CEREBRO_DIR. Desligar: apagar cerebro.yml.

## 15/11/2026 — limpeza e ajustes
- Repo limpo: testes/voz/diag apagados; YouTube arquivado em `arquivo/` (LEIA-ME.md diz como religar). Releases de teste e branch `diag` removidos; só `fundos` fica.
- Cerebro (pt/es) roda diário só DANDO NOTA e sugerindo melhorias (24/11: não muda mais pesos sozinho; só com acao=aplicar aprovado pelo dono). Saída na branch `analises`.
- Teste A/B de efeitos sonoros só no PT (cerebro mostra com/sem).
- LLM: Gemini funciona; Groq/NVIDIA/OpenRouter quebrados (baixa prioridade). Runner fixo em ubuntu-24.04.
- Repo precisa ficar público (Buffer lê mp4 da branch `media`).

## 17/11/2026
- US (en) DESLIGADO (resultados ruins): fora das matrizes de fila/gerar-semana/cerebro/banco/monitor. Religar: voltar `en` nessas linhas. Posts en já agendados no Buffer seguem até acabar.
- ES vazio: push de 1,4 GB na branch media falhava (HTTP 500). ES agora usa branch `media-es`.

## 21/11/2026
- Todo vídeo (parte) termina falando "segue a conta pra ver a parte N / a próxima história" (lang.UI seguir_cont/seguir_fim, main_story.py). Vale só p/ vídeos novos.
- PT: vídeos de 1,5 min vão bem (história de 5 partes ~3.700-4.000 views, retenção ~0,25-0,31). ES: ~100-200 views/parte, retenção ~0,1; histórias originais repetitivas ("La caja...").
- 21/11: CTA de seguir APROVADO pelo dono (vale p/ PT e ES). ES agora traduz relatos do Reddit em inglês (lang.py subs; banco.py semeia com o banco do EN). EN segue desligado.
- 21/11: ES fila: removidas 4 historias originais pendentes (repetitivas, tema 'caja'); estoque ES repoe com relatos do Reddit na proxima geracao (dom/qua).
- 6/12: fundo slime: `fundo-playlist.yml` pronto, mas YouTube bloqueia (YT_COOKIES vazio). Falta dono mandar link Drive (`biblioteca.yml drive=<link> nome=slime`).
- 7/12: BR caiu (89 seguidores, ~200 views/video). Dono APROVOU melhorias: sem 'PARTE N' no 1o segundo (selo so aos 3,4s; cartao mostra r/relatos), abertura autoexplicativa em toda parte (story.py), palavras fortes da legenda em vermelho (tts.FORTES). APROVADO pelo dono (7/12) e valendo p/ videos novos; release de teste apagada. Dono tira 'Feito com IA' da bio.
- 7/12: dono quer canal US virar canal BR de explicacoes animadas (estilo @to_zero_ideia/@srmontanha). Teste ILUSTRADO feito (src/explica.py + explica-teste.yml, imagens Pollinations, ~15 min p/ gerar); aguarda opiniao do dono. Meta futura: 3D no Blender. US segue desligado.

## 9/12 canal 3D BR (ex-US, em teste, nada agenda no Buffer)
- 13/12: biblioteca de MODELOS prontos (roteiros/modelos.json, ~24; src/montar3d.py) — IA só escolhe ordem+fala. QA visual automático (src/qa3d.py, Gemini vê 2 quadros/beat, até 3 tentativas; reprovou = não renderiza nem posta; forcar=sim ignora). terreno v7 (tag teste-aula-020922) passou QA. Falta: temas piscina/solar testar; vidIQ sem crédito p/ ver mais refs. Reverter: git revert commits de 13/12.
- Motor Blender: `blender/engine.py` + `props.py` (~35 props) + `zeca.py` (mascote e elenco: cores, cabelo, expressões, gestos).
- `src/roteiro3d.py` (IA escreve roteiro JSON) -> `src/aula3d.py` (voz por personagem, legenda, SFX+música, render) -> `aula3d.yml` (inputs `roteiro` ou `tema`; release `teste-aula-*`).
- Já roda de ponta a ponta: explicativo e modo história. ~20-30 min por vídeo de 35 s.
- 9/12 noite: anti-colisão de props, canoL liga casas, porão em corte (cam `porao`), personagens fixos no mundo, auto-enquadramento da câmera.
- 10/12: tema `roteiros/ponte.json` feito à mão (4 modelos de ponte que trocam conforme a fala, setas de força, carro animado). Receita: roteiro por tema com cenas montadas = confiável; IA solta props = sem sentido.
- Falta: mais temas prontos (hoje só ponte e água), visual mais rico, IA usando props certos (só temas de engenharia/cidade/casa/água/energia), nome/bio/foto, conta TikTok no Buffer, agendamento.
- Reverter: apagar blender/{engine,props,zeca}.py, roteiros/, src/roteiro3d.py e reverter src/aula3d.py + aula3d.yml.
- 11/12 (5): formato novo pronto: selos vermelho/verde/amarelo, rebobinar (reverso sépia, sem verde), confete/chuva, render em pedaços (aula3d.yml pedacos=N, 90 s em ~22 min), roteiros/terreno.json, gerador roteiro3d no formato novo, postar3d.py+postar3d.yml (simula; falta secret CANAL3D_ID). Falta: mais temas, gente/bichos animados, decidir nome/bio/foto. Reverter: git revert dos commits de 11/12.
- 11/12: roteiros novos no estilo ponte: agua.json (refeito, ok nos stills) e usina.json (EM AJUSTE: escala das peças/câmera ruim, não postar). Ponte: mascote maior/centrado. Falta: render da água no Actions, módulo de postar 3D (dry-run), checklist final. Reverter: git revert do commit 'roteiros agua/usina' (ou apagar roteiros/usina.json).
- 14/12: catalogo por tema (piscina/solar/casa), +3 modelos piscina (quadro, cerca, luz), Zeca em canto frontal (menos corte). Testando runs piscina+solar. Reverter: git revert dos commits 'catalogo' e 'zeca/modelos piscina'.
- 15/12: bichos 3D CC0 (assets/animais) no motor + série 'fazenda' (12 modelos faz_*, tema com fazenda/vaca/cavalo...). Rodando vídeo teste no Actions (nada posta). Reverter: git revert commits 'bichos'/'serie fazenda', apagar assets/animais.
- 17/12: MOTOR 2D FUNCIONA: 2d/{motor.js,gerar.py,quadros.py}+workflow video2d.yml (roteiro JSON→voz edge-tts→quadros Playwright→mp4, ~2 min no Actions). 1º vídeo teste 'chuva' (83 s) enviado p/ aprovação. Comparar com MOLDURA_2D.md. Nada postado. Reverter: apagar 2d/ e video2d.yml.

18/12: 2D v2 pronto (video2d-082921, 72s): voz +14%, cortes internos, parallax, música+SFX, close-ups, rosto gigante. Aguarda aprovação do dono. Não postar antes.
18/12: 2D v3: prédio c/ pan vertical, personagens detalhados, roteiro por IA (Gemini, input tema no video2d.yml), pacote.py QA+legenda. Releases video2d-084127 (Parte1) e -084129 (IA). Aguarda aprovação p/ postar.
19/12: dono pediu voltar ao 3D com 2D guardado. MOLDURA_3D.md criada. to_zero_ideia não listou (handle?).
20/12: 3D v2 no motor: etiquetas ancoradas nos objetos, câmera voo contínuo+deriva+shake, chão rico, bichos esc 1.5. Teste fazenda_fixo (48s, release teste-aula-234242) rodou ok c/ forcar=sim; QA Gemini ainda reclama (bichos faltando). Groq 401, Gemini 429. Nada postado. Falta: cenário que cresce, outline, CTA comentário, roteiro3d com etiquetas/voo.
20/12: 3D fazenda v3 (celeiro real, camera baixa, bichos variados; release teste-aula-084610). Falta: Zeca grande/cortado, etiquetas cobrindo. Fundo slime: 3 clipes aprovados em fundos/aprovados.txt (biblioteca.py agora corta horizontal p/ vertical).
20/12 noite: NOVO MODO 3D = sessão Blender ao vivo (blender/live.py + bl.py): monta/anima peça por peça e vê foto na hora, sem GitHub. Iniciar: nohup blender -b -P blender/live.py & ; usar: python3 blender/bl.py 'codigo'. Fotos em /tmp/live/out. Dono não quer mais vídeo 'codado'+espera do Actions.
21/12: cena 1 fazenda feita ao vivo (blender/cenas/fazenda_s1.py, 5s, luz tarde+DOF+Zeca animado). Faltam cenas 2..8, etiquetas, efeitos, som. live.py cai em pausa longa: reabrir. Render ~7s/quadro.
21/12: cena 1 refeita (24fps, bichos de frente, fundo fazenda). Falta: faixa de ceu azul no canto, etiquetas, cenas 2-8.
22/12: 4 TRAVAS RESOLVIDAS: (1) +400 modelos CC0 (kayquer/* no GitHub; 31 copiados em assets/modelos; usar glb('tractor_with_planter',pos,esc,rot) no live; precisa python3-numpy no apt). (4) conferir() checa se bicho olha p/ onde anda; tira('c',8,4) = 1 imagem com 8 quadros do clipe. (2) render: so 2 CPUs local; final deve ir em Actions com varios runners (precisa OK do dono p/ workflow). (3) uso: 1 cena = 1 script + tira + conferir.
23/12: 3D (vaca, 37s) REJEITADO pelo dono ('ta uma merda'); 3D guardado, sem uso. Nada postado.

## 23/12 — CANAL 2D "Nessa cidade…" (mascote Zeca, estilo @tramasquegrudam) = rumo atual
- 2d/cenarios.js (novo): 8 cenários (ponte c/ obra+guindaste, fila serpentina, prefeitura, cozinha, mansão, telhados, cidade, mercado) + multidão variada. Roteiro `2d/roteiros/chuva2.json`.
- Rodar: workflow `video2d.yml` roteiro=chuva2.json. Último: release `video2d-180439` (78 s, QA ok). Enviado ao dono p/ aprovar; NADA postado.
- Falta: aprovação, nome/bio/foto do canal, trocar conta TikTok no Buffer (canal 6af739bf…), secret CANAL3D_ID, postar=sim.
- Reverter: git revert fa37fbf (ou apagar 2d/cenarios.js e 2d/roteiros/chuva2.json).

## 25/12 — CEO (IA NVIDIA) = `src/ceo.py` + `ceo.yml` (estado na branch `ceo`)
- Diario 10h10 BRT: lê Buffer de TODOS os canais, nota 0-10 por canal, escreve `diretrizes.md` (roteirista 2D lê) e avisa no Telegram. Manual: `ceo.yml acao=relatorio|fila|revisar tag=<release>`.
- Revisar video: Gemini (olhos, grátis) descreve 8 quadros; NVIDIA decide aprovar/melhorar/reprovar (nota minima 7) e grava ceo.json com hash. `postar3d.py` BLOQUEIA sem aprovacao (CEO_OBRIGATORIO=0 desliga).
- Economia NVIDIA: 1 chamada por relatorio/revisao, teto 12/dia (CEO_MAX_CHAMADAS_DIA). Se falhar, NAO aprova no escuro: avisa no Telegram. Modelos escolhidos sozinhos em /models (visao NVIDIA estava instavel).
- PT/ES ainda NAO passam pelo CEO antes de postar (so recebem nota/relatorio). Ligar exige mexer em fila.yml: pedir ao dono.
- Reverter: apagar src/ceo.py e .github/workflows/ceo.yml; desfazer trava em src/postar3d.py e leitura em 2d/roteiro_ia.py (git revert dos commits 'CEO').


## 27/12 — SERIE 2D (Zeca) + CEO = `serie2d.yml`, `src/serie2d.py`, `src/ceo.py`
- Canal Buffer `nessacidade.zeca` (id 6af739bf…) conectado; codigo acha pelo NOME (secret CANAL3D_ID nao e preciso). Cron 06h BRT posta de verdade, so video aprovado pelo CEO (nota>=7). Pausar: desativar o workflow serie2d na aba Actions.
- Parte N so agenda se N-1 ja agendada/enviada (Buffer = fonte da verdade). Roteirista: Gemini/Groq/OpenRouter, nunca NVIDIA; consertar bg invalido em vez de falhar.
- CEO ASSISTE o video inteiro (Gemini, com audio, comprimido) e a NVIDIA decide (1 chamada de texto). Teto 24 chamadas/dia. CEO fora do ar = nada agenda.
- Trava PT/ES: `fila.yml` (CEO_GATE=1) revisa video ainda nao agendado (nota>=6); barrou = historia sai da fila + alerta Telegram. Desligar: CEO_GATE "0" em fila.yml.
- Relatorio do CEO inclui retencao/minutagem por historia (branch `analises`). Memoria/diretrizes do CEO zeradas 27/12 (tinham regras erradas).
- 27/12: 1o dia REAL: 3 posts agendados (12h enviado, 17h e 20h). Zeca: nota minima 6 (CEO_NOTA_MIN_ZECA). Bugs achados e corrigidos: consulta de posts por canal (exigia organizationId), beat vazio quebrava voz.
- 28/12 RISCO banco: espelhos Reddit todos mortos nos runners; arctic-shift (500) e pullpush (403) tambem falharam. Fallback `story.fetch_posts_api` fica (inofensivo) + alerta Telegram se banco +0. Proximo: chave Reddit OAuth (secret) ou IA original. Reverter: git revert commits 'banco:'.

- 28/12 Zeca: novas historias = 1 video completo (~100s) com twist (PARTES_POR_HISTORIA=1; era 3). Abertura 'Nessa cidade' sempre com bg cidade. Series antigas terminam como estavam. Reverter: PARTES_POR_HISTORIA=3 / git revert 'Zeca: video unico'.
- 29/12 Zeca: cron de 28/12 nao postou (edge-tts bloqueado no IP, JSON cortado, Groq 413). Corrigido: retry+gTTS plano B (2d/gerar.py), tokens 16000, groq pula prompt grande. Reverter: git revert 'Zeca: voz plano B'.
- 30/12 Analise views: alcance baixo desde o inicio (50-600/post; Zeca 58-251), nada de queda subita; sem repost duplicado (verificado no historico). Zeca: regras agora do cotidiano. Reavaliar em 48h.
- 1/1 Fundo slime: peso 3 no sorteio (PESO_SLIME, antes 1); fundo de cada parte agora gravado no historico p/ comparar views por fundo. Reverter: PESO_SLIME=1 ou git revert 'fundo slime'.
