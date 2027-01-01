# DECISÕES — o que foi escolhido e por quê (para não rediscutir)
Só leia quando for mudar algo parecido. Estado atual está em STATUS.md.

## Custo e infraestrutura
- Tudo grátis: GitHub Actions, LLM Gemini/Groq, voz edge-tts, Buffer grátis (limite de 10 agendados por canal). Hugging Face não é necessário na biblioteca de fundos.
- vidIQ no plano grátis (150 créditos/mês, busca de outliers = 5 créditos): só nas sessões do Claude, ~1x por semana.
- Sessões do Claude são o recurso escasso do dono (conta grátis): o robô deve rodar sozinho no Actions; o Claude entra só para mudar ou consertar.

## Conteúdo
- Histórias reais da comunidade (Reddit) têm prioridade; IA só cria história original se faltar relato. Polêmicas e com plot que prenda (30/10).
- Todo vídeo tem 5:00 (pedido do dono, 31/10). O número de partes vem do tamanho do relato.
- PPM medido em 31/10: ~198 palavras por minuto (antes se supunha 240); por isso PPM=200.
- Legenda sem "Continua", sem abertura "Gente", sem "Baseado em relato do Reddit". TTS limpa asteriscos.
- Uma voz por história, escolhida pelo gênero do narrador (`genero_narrador`: Antonio ou Francisca).
- Sem crédito aos canais de gameplay nas legendas (decisão do dono; o pedido deles não é exigência).

## Fundos de vídeo
- Pixabay descartado como fundo: não tem gameplay.
- YouTube bloqueia o GitHub Actions ("confirme que você não é um robô") e Piped/Invidious/cobalt também. Por isso a biblioteca: baixar UMA vez, guardar no release `fundos` e nunca mais depender do YouTube.
- Só entra fundo vertical, sem placar, menu, anúncio ou webcam (risco de strike). Cada arquivo passa por conferência de quadros antes de entrar em `fundos/aprovados.txt`.
- GTA só de parkour de carro, sem violência. Minecraft tem peso 0,5 no sorteio porque já há muitos vídeos dele no ar (31/10).
- Internet Archive funciona no Actions (Minecraft Automate Socials, licença livre; Subway CC0).
- vidIQ trim_media baixa só 144p (inútil) e generate_clips falha em vídeo sem fala.

## Fontes de histórias
- Reddit via RSS. Bloqueados no Actions: Arctic Shift, PullPush, old.reddit, reddit json, espelhos (redlib, safereddit, opnxng), TikTok Creative Center.
- Por isso o banco: `banco.yml` guarda relatos de 2 em 2 h, para a geração não depender de acertar o Reddit na hora.
- Plano B se o RSS piorar: chave oficial do Reddit (reddit.com/prefs/apps, tipo script). Reserva: Lemmy (pequeno).

## Postagem e otimização
- Horários e hashtags testados pelo otimizador só valem para vídeos novos; posts já agendados NUNCA mudam.
- Horário: testa 1 h antes ou depois, um por vez; troca se render +15% de views (precisa de 3 posts maduros, com +36 h).
- Hashtag candidata só entra se aparece no YouTube E no Google.
- Áudio de cada vídeo: 48 kHz estéreo + ruído rosa bem baixo e único (29/10), para evitar o falso positivo "Este som está indisponível" do TikTok.

## Multi-idioma
- Estado e vídeos separados por idioma; PT na raiz, inalterado. O limite de 10 agendados é por canal.
- EN e ES só começam a postar quando o dono mandar. ES tem poucos relatos longos; se faltar, cria original.

## Como o Claude deve trabalhar neste repo
- Ler INDEX.md e STATUS.md primeiro. Perguntar antes de alterar e dizer sempre como reverter.
- No fim de cada bloco de trabalho, atualizar o STATUS.md só com o que mudou (até ~10 linhas).
- 07/11: YouTube = Shorts via Buffer (auto) + video completo via Zap do GitHub Release (API direta trava em privado sem auditoria). Dono quer tudo automatico.
- 09/11: dono nao quer 5:00 fixo; duracao testada por comunidade (1:30/2:00/2:30). Sempre analisar BR, ES e US separados (publicos diferentes).

## 09/11 noite — Cerebro v2
Motivo: avaliar por post enquanto o Buffer ainda tem posts antigos agendados mistura duracoes e muda rapido demais; estado perdia cerebro.json (race de push). Agora: historia inteira, 7+ dias, mudancas so no domingo e graduais; saida na branch `analises` (sem race). Favoritos nao existem no Buffer.

## 24/11/2026 — cérebro só observa
Dono pediu: cérebro só dá nota e anota o que melhorar; NADA muda sem aprovação. cerebro.py: aplicar só com acao=aplicar; relatório ganhou seção 'O que daria pra melhorar'. Para voltar ao automático: aplicar = modo=="aplicar" or (modo=="rodar" and weekday()==6).
- 6/12: criado fundo-playlist.yml/src/fundo_playlist.py (reverter: apagar os 2 arquivos; biblioteca.py agora tem guarda `__main__`, inofensivo).
- 7/12: melhorias de retencao (analise do canal PT via vidIQ: "PARTE N" no 1o segundo faz espectador novo sair; voz/fundo monotonos). Reverter: git revert do commit "melhorias de retencao". Teste: apagar `teste-retencao.yml` e a release `teste-retencao-*`.
- 7/12: explica.py/explica-teste.yml sao so teste (reverter: apagar os 2 arquivos e a release teste-explica-*). Nada agenda no Buffer.
- 9/12: dono quer canal 3D BR tipo @to_zero_ideia (explicativo) e @srmontanha (histórias em partes), boneco com personalidade (Zeca). Só entrega quando 100% pronto. Vídeos são poucos por dia (render lento no Actions). Nada muda em canais ativos.
- 10/12: explicativo 3D passa a usar temas montados à mão (roteiros/*.json com modelos que mudam junto da explicação). Roteiro 100% livre da IA gerava cenas sem sentido.

- 11/12: usina só entra na fila depois de passar nos stills; água primeiro. Nada de postar sem o dono confirmar 'pronto'.

- 12/12: vídeo só vai pra postagem depois de eu conferir quadro a quadro que cada fala/selo aparece na imagem. Câmera corta a cada 2-4 s; fundo leve (sem bairro denso).

- 13/12: roteiros 3D usam modelos prontos testados (modelos.json); IA não inventa geometria. QA com IA de visão barra vídeo ruim antes de renderizar/postar.

- 14/12: catalogo filtrado por tema; modelos podem repetir ate 2x; Zeca so em 2 cantos frontais (x +-1.5,y 2.0) pq a cam lado cortava x>2.

- 14/12: dono vai mandar videos dos canais de exemplo. Copiar so qualidade, objetos, modelos 3D, estilo visual e edicao. NUNCA copiar conteudo/roteiro nem os bonecos: o Zeca (mascote proprio) fica, com personalidade do canal.
- 15/12: assets grátis CC0 (Quaternius via opengameart, Poly Haven API) baixados no Actions; importar só .blend (FBX quebra). Zeca continua mascote próprio.
- 16/12: pivô 3D→2D estilo @tramasquegrudam; só muda o personagem (Zeca 2D); roteiros originais; nada posta antes da aprovação. Reverter: apagar REFERENCIA2D.md e a pasta 2d/.

- 18/12: velocidade 2D = voz +14%, pausa 0.12s, punch-in em beats >2.5s. Música/SFX gerados por numpy (grátis). Reverter: commit "2D: mais rapido".

- 18/12: roteiro 2D por IA = Gemini 2.5 flash, validado (elenco/bg/duração), 3 tentativas. Reverter: commit "2D: predio com pan vertical".

- 19/12: 2D guardado (pronto p/ aprovar, release video2d-084127). Foco volta ao 3D usando MOLDURA_3D.md. Vídeos do dono não vão pro repo (classifier bloqueou branch); analisados local. Reverter: apagar MOLDURA_3D.md e docs/NOTAS_CANAIS_18-12.md.

- 20/12: 3D melhorado seguindo MOLDURA_3D (etiquetas ancoradas, voo contínuo, chão rico). Roteiro fixo roteiros/fazenda_fixo.json p/ não depender de LLM. Reverter: git revert dos commits '3D: etiquetas ancoradas', '3D: animais esc 1.5', '3D: decoracao do chao', 'roteiro fixo fazenda'.

- 20/12: biblioteca aceita video horizontal (corta centro 9:16). Slime aprovado (3 clipes). Reverter: git revert 'biblioteca: horizontal...' e apagar linhas slime_ de fundos/aprovados.txt.

- 20/12: dono manda montar 3D no Blender peça por peça (sessão live) e não mais via roteiro+Actions. Reverter: apagar blender/live.py e blender/bl.py.

- 22/12: modelos 3D vem dos pacotes CC0 kayquer/* (clonar com add_repo, so leitura) e ficam em assets/modelos; live.py ganhou glb(), tira(), conferir(). Reverter: apagar assets/modelos e as 3 funcoes em blender/live.py.

- 23/12: voz do 3D = workflow voz3d.yml (so voz, aprovado pelo dono). Reverter: apagar .github/workflows/voz3d.yml, src/voz3d.py, voz3d/. Video final montado por src/montar_vaca.py.

- 23/12: dono rejeitou o 3D e pediu 2D pronto, com mais variedade de cenario (ponte com obra, fila de verdade). Criados 8 cenarios + multidao em 2d/cenarios.js e roteiro chuva2.json. Reverter: git revert fa37fbf.

- 25/12: dono pediu CEO com a API da NVIDIA (assiste/avalia tudo, aprova ou devolve). Visao da NVIDIA caia (503/404) -> Gemini descreve quadros e NVIDIA so decide, gastando pouco (dono usa NVIDIA em outro projeto). Sem aprovacao do CEO nao posta (canal 2D). PT/ES: so relatorio por enquanto.

- 25/12: ordem das partes (N so depois de N-1) e serie 2D de 3 videos/dia criadas; dono confirmou. Cron desligado ate variavel SERIE2D_ATIVA=sim. Reverter: apagar src/serie2d.py, src/chain2d.py, .github/workflows/serie2d.yml e git checkout do commit anterior em 2d/roteiro_ia.py e 2d/pacote.py.

- 27/12: dono mandou o CEO assistir so o que ainda vai ser agendado (PT/ES via gate na fila) e liberou o Zeca a postar. Reverter gate: CEO_GATE=0 em fila.yml. Reverter serie: desativar serie2d.yml.

- 28/12: banco ganhou fonte de arquivo do Reddit (arctic-shift/pullpush) e alerta Telegram se +0. Testado nos runners: nao funcionou. Reverter: git revert dos commits 'banco:' e 'fontes arquivo'.

- 28/12: dono deixou escolher; referencias do TikTok mostram videos completos de 1 parte com twist rendem mais views. Zeca passa a 1 parte. Reverter: PARTES_POR_HISTORIA=3.
- 1/1: dono viu slime chamar mais atencao; peso 3 (reverter PESO_SLIME=1). Fundo gravado por parte p/ comparar views.
