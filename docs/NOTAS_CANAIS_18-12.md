# @to_zero_ideia
NAO consegui listar (handle errado ou bloqueio).

## @srmontanha — 7712988353230114069
conta @srmontanha | views 6000000 | likes 655500 | duracao 94s | cortes detectados 55 (~35/min) | titulo: A onda - parte 01 #pov #historias #suapense #terror 

**Formato/estrutura**: Gancho visual forte (onda gigante). Etapas: perigo inicial preso na sala, fuga para a água/barco, ataque e resgate tenso de helicóptero. Twist: prédio desabando no final. Sem CTA explícito.

**Visual**: Estilo 3D cel-shaded com contornos pretos grossos (estética cartoon/anime). Render limpo com iluminação chapada e cores saturadas. Cenários low-poly (prédios modulares, mar azul claro estilizado). Personagens articulados estilo boneco de madeira com cabelos volumosos.

**Câmera e cortes**: Câmera subjetiva (POV) predominante mesclada com wide shots dinâmicos. Ritmo frenético: 55 cortes em 94s (~35 por minuto). Movimentos de câmera rápidos com trepidação (shake) para simular desespero.

**Efeitos/selos/legendas**: Legendas automáticas centrais grandes, amarelas com borda preta (estilo TikTok), destacando palavras-chave. Efeitos de bolhas d'água, spray de mar e desfoque de movimento (*motion blur*).

**Áudio**: Diálogo dinâmico estilo rádio com atores interpretando desespero e gritos. Trilha sonora de suspense crescente (orquestral/eletrônica) combinada com SFX pesados (água, motor de barco, hélice de helicóptero).

**Notas 0-10**: Visual: 8 | Ritmo: 9 | Roteiro: 8 | Polimento: 7

**Copiar**: 
1. Estética cel-shading com bordas pretas grossas (Outline pass).
2. Legendas dinâmicas amarelas centralizadas palavra por palavra.
3. Uso constante de câmera POV para imersão do espectador.

**Como replicar no Blender/Python**:
1. *Shader Toon*: Configure materiais com nós *Diffuse BSDF* conectados a um *Shader to RGB* e um *Color Ramp* para criar sombras chapadas, aplicando *Solidify* invertido para os contornos pretos.
2. *Script de Câmera POV*: Use Python para fixar a câmera principal na altura dos olhos de um personagem invisível (`bpy.data.objects['Camera'].parent = rig`), adicionando um ruído de rotação (*Noise Modifier*) nas curvas F-Curves para simular instabilidade.
3. *Simulação de Água Rápida*: Utilize planos com texturas animadas em UV *offset* combinadas com *Wave Modifier* para simular o oceano sem o custo de render de fluidos reais.

**Defeitos a evitar**:
1. Cortes excessivamente longos que quebram a tensão da ação rápida.
2. Iluminação PBR realista (evite reflexos complexos; mantenha o estilo flat/cartoon).
3. Áudio estático sem variação de distância ou efeitos de abafamento embaixo d'água.

## @srmontanha — 7713263686059560213
conta @srmontanha | views 2400000 | likes 395500 | duracao 111s | cortes detectados 147 (~80/min) | titulo: A onda - parte 02 #pov #historias #suspense #terror 

**Formato/estrutura**  
* **Gancho:** Caos imediato com personagens flutuando em destroços após uma enchente.  
* **Etapas:** Fuga desesperada em cima de um tronco, desvio de obstáculos urbanos (ônibus, tubarões, fios elétricos) e escalada de prédios enquanto a água sobe.  
* **Twist:** O nível da água continua subindo implacavelmente e o teto do prédio desaba, exigindo um novo salto de última hora.  
* **CTA:** Nenhum explícito (gancho forte para a "Parte 03").

**Visual**  
* **Estilo:** 3D estilizado com contornos estilo *Toon/Cel-shading* (estética de jogo indie/Roblox).  
* **Render/Texturas:** Superfícies planas com texturas simplificadas e cores vibrantes.  
* **Luz:** Iluminação diurna brilhante com forte luz ambiente e sombras duras estilizadas.  
* **Personagens:** Proporcionais *chibi/cartoon*, rigging rígido com expressões faciais exageradas baseadas em texturas 2D.  
* **Cenários:** Cânion urbano com prédios repetitivos e água azul-clara sem simulação realista de fluídos (mesh estilizada).

**Câmera e cortes**  
* Ritmo frenético com 147 cortes (~80/min). Uso intensivo de *POV* instável, close-ups dramáticos nas reações dos personagens e planos contra-plongée para enfatizar o perigo vertical.

**Efeitos/selos/legendas**  
* Legendas automáticas centralizadas com contorno preto grosso e destaque verde/branco por palavra. Efeitos de *motion blur* agressivo nas transições e tremores de câmera (*shake*) em impactos.

**Áudio**  
* Dublagem amadorística dramática e urgente, pontuada por gritos. Trilha sonora de suspense em loop acelerado e efeitos sonoros (SFX) cartoonizados de água, impactos e estalos de madeira.

**Notas 0-10**  
* **Visual:** 6.5  
* **Ritmo:** 9.5  
* **Roteiro:** 8.0  
* **Polimento:** 6.0  

**Copiar (3 efeitos concretos)**  
1. *Cel-shading* com contornos pretos expressivos via *Freestyle* ou *Solidify Modifier*.  
2. Tremor de câmera dinâmico (*Camera Shake*) sincronizado com os impactos do roteiro.  
3. Legendas dinâmicas estilo *kinetic typography* centralizadas na tela.

**Como replicar no Blender/Python**  
1. **Shading:** Configure o *Shader Toon* (Principled BSDF conectado a um *Color Ramp* com interpolação *Constant*) e duplique a malha com um modificador *Solidify* invertido para criar o contorno preto.  
2. **Automação de Câmera (Python):** Use um script para aplicar ruído procedural (*Noise Modifier*) nas rotações da câmera para simular o efeito *POV* de câmera na mão.  
3. **Água Estilizada:** Modele a água usando geometrias de ondas de baixa poligonalidade aplicadas a um *Displace Modifier* com texturas animadas.

**Defeitos a evitar**  
* Evitar simulações hiper-realistas de fluidos (o charme reside na água de baixa poli e estilizada).  
* Evitar movimentos de câmera fluidos demais (o estilo exige tremores constantes para passar desespero).

## @srmontanha — 7710747288246750484
conta @srmontanha | views 640400 | likes 42900 | duracao 67s | cortes detectados 233 (~208/min) | titulo: render 05

**Formato/estrutura**
* **Gancho:** Ordem urgente ("Filho, a espingarda!") + ameaça visual imediata na porta.
* **Etapas:** Confronto tenso (aviso sobre impostor) $\to$ chamada de rádio para polícia $\to$ monstro isola e ataca personagens $\to$ clímax de duplicidade.
* **Twist:** A revelação final de que a criatura imita a voz do pai, deixando o filho sem saber quem atirar.
* **CTA:** Ausente (foco total em retenção e loop).

**Visual**
* **Estilo:** 3D com forte *Cel-Shading* (Toon Shader estilo anime/quadrinhos).
* **Render:** Blender Eevee (otimizado para contornos pretos nítidos tipo *Freestyle* ou *Inverted Hull*).
* **Texturas:** Cores chapadas (*flat colors*) com mínimo gradiente e sombreamento cel de 2 tons.
* **Luz:** Noite americana contrastada; luz interna quente (amarela/laranja) saindo das janelas contra o azul escuro do céu estrelado.
* **Personagens/Cenários:** Design estilizado de baixa complexidade geométrica, proporções levemente distorcidas (estética indie de terror analógico/jogo retro).

**Câmera e cortes**
* **Câmera:** Lente grande-angular extrassuave (*fisheye* acentuado) em primeira pessoa (POV) constante, simulando visão de jogo de terror indie.
* **Cortes:** Cortes rápidos sincronizados com diálogos e sustos para manter ritmo frenético (208 cortes/min).

**Efeitos/selos/legendas**
* **Legendas:** Estilo TikTok dinâmico, fonte grossa arredondada, cor amarela/rosa com borda preta, centralizadas na parte inferior, pulando palavra por palavra.

**Áudio**
* **Voz:** Dublagem dramática, urgente e ofegante com eco leve em ambientes externos.
* **Música:** Ambientação de suspense sutil de fundo + ruídos de estática de rádio policial.
* **SFX:** Engatilhamento de espingarda, passos ecoando, gritos abafados e chiado de rádio.

**Notas 0-10**
* **Visual:** 8.5
* **Ritmo:** 9.5
* **Roteiro:** 9.0
* **Polimento:** 8.0

**Copiar**
1. Lente grande-angular (*fisheye*) para imersão POV.
2. Contornos pretos grossos em *cel-shading* para legibilidade no mobile.
3. Legendas dinâmicas centralizadas em cores contrastantes.

**Como replicar no Blender/Python**
1. **Shading:** Configure materiais Toon usando *Shader Toon* conectado ao *Principled BSDF* (ou *Line Art* do Blender para contornos).
2. **Câmera:** Defina a lente da câmera como *Panoramic* com distorção *Fisheye* ou use um FOV alto (90mm+ equivalente ajustado).
3. **Automação (Python):** Use um script para importar os áudios e gerar keyframes automáticos de corte de câmera e escala de legendas baseados nos marcadores de fala.

**Defeitos a evitar**
* Evitar iluminação PBR realista (perde a identidade de terror analógico/quadrinho).
* Evitar cortes lentos nas cenas de diálogo (mata a retenção no TikTok).
* Evitar falta de contraste entre personagens e fundo noturno.

## @srmontanha — 7709246289686400276
conta @srmontanha | views 585300 | likes 45700 | duracao 83s | cortes detectados 20 (~15/min) | titulo: Onde esta o Paçoca #historia #suspense #terror

**Formato/estrutura**  
*   **Gancho:** Diálogo inocente que vira bizarrice ("Mãe, era você latindo?").  
*   **Etapas:** Descoberta na cozinha $\rightarrow$ Fuga pelo corredor $\rightarrow$ Trancamento no quarto $\rightarrow$ Falsa segurança com o "pai" $\rightarrow$ Fuga para o telhado.  
*   **Twist:** O "pai" do lado de fora é a entidade imitando a voz, mas o menino já abriu a porta (implícito pelo áudio final).  
*   **CTA:** Ausente (foco em retenção orgânica pelo suspense).  

**Visual**  
*   **Estilo:** 3D Cel-shaded (Toon Shading) com estética de animação indie de terror.  
*   **Render/Texturas:** Superfícies planas com linhas de contorno (Freestyle/Line Art do Blender), texturas estilo pintura digital sem PBR complexo.  
*   **Luz:** Iluminação dramática noturna; luz quente e pontual na cozinha, luz fria/azulada nos corredores e exterior.  
*   **Cenários/Personagens:** Casa suburbana aconchegante que se corrompe; proporções levemente distorcidas para terror corporal (pescoço esticado, contorções).  

**Camera e cortes**  
*   Visão em primeira pessoa (POV) constante, criando imersão claustrofóbica. Lente ultra-angular (Fish-eye/Fov alto) para distorcer o espaço. Cortes rápidos (~15 por minuto) para acompanhar o ritmo da perseguição.  

**Efeitos/selos/legendas**  
*   Legendas centralizadas automáticas tipo "Alex Hormozi" (palavras em destaque, cores contrastantes branco/rosa com borda preta grossa). Notificação de celular estilizada na tela (UI overlay).  

**Audio**  
*   **Voz:** Atuação exagerada, transicionando de calma para pânico agudo; distorção sutil na voz da "mãe".  
*   **Música:** Drone de suspense contínuo com graves estourados (*jump scares* sonoros).  
*   **SFX:** Passos abafados, portas batendo, respiração ofegante, chiados estáticos.  

**Notas 0-10**  
*   Visual: 9/10  
*   Ritmo: 9.5/10  
*   Roteiro: 9/10  
*   Polimento: 8.5/10  

**Copiar (3 efeitos concretos)**  
1.  Uso de lente Fish-eye exagerada no Blender (Camera > Lens > FOV/Type).  
2.  Linha de contorno preta grossa em volta de todos os objetos (Linha de Estilo/Freestyle).  
3.  Animação de "Stretch & Squash" extrema e antinatural no pescoço/corpo do monstro.  

**Como replicar no Blender/Python (3 passos)**  
1.  **Configurar Toon Shader:** Use *Shader to RGB* conectado a um *Color Ramp* (constante) para criar sombras chapadas no Cycles/Eevee, ativando o *Freestyle* para os traços pretos.  
2.  **Câmera POV com Python:** Conecte a rotação de uma câmera wide-angle à posição das mãos animadas via rig procedural.  
3.  **Automação de Cortes:** Use um script Python para alternar rapidamente entre coleções de cenários pré-configurados (cozinha/corredor/quarto) sincronizados com os beats de áudio.  

**Defeitos a evitar**  
*   Evitar iluminação realista (PBR com roughness perfeito); quebra a estética de desenho animado 2D.  
*   Evitar cortes lentos; o terror em POV depende da desorientação espacial rápida.

## @srmontanha — 7709611867710278920
conta @srmontanha | views 440000 | likes 41000 | duracao 64s | cortes detectados 8 (~7/min) | titulo: O que você faria? #historia #suspense #terror #assustador

**Formato/estrutura** 
Gancho imediato ("Pai! Sai de perto!"). Etapas: fuga para dentro, invasão de duplicata/monstro, confinamento sob tensão psicológica, falso final salvador com twist aterrorizante no fechamento. Sem CTA explícito.

**Visual** 
Estilo 3D cel-shaded com forte pegada cartoon indie de terror (estética *analog horror* em 3D). Render Eevee (otimizado para tempo real). Texturas chapadas/pintadas à mão (hand-painted). Luz noturna dramática com forte contraste (luz quente de varanda cortando a escuridão azulada externa). Personagens estilizados de proporções levemente anômalas (membros esticados na transformação). Cenários minimalistas estilo suburbano americano.

**Camera e cortes** 
Câmera subjetiva (POV) em grande angular extrema (lente fisheye/olho de peixe), gerando forte distorção nas bordas e claustrofobia. Cortes poucos frequentes (~7/min), focando em planos-sequência longos para construir suspense espacial.

**Efeitos/selos/legendas** 
Legendas automáticas dinâmicas centralizadas, fonte grossa sans-serif em caixa alta com borda preta e animação palavra por palavra (amarelo/branco). Sem selos de canal aparentes.

**Audio** 
Dobragem de voz dramática e ofegante de alta qualidade. Trilha sonora ambiente minimalista com graves tensos (drone de suspense). SFX marcantes: passos abafados, porta batendo, estalos corporais de distorção.

**Notas 0-10** 
Visual: 8 | Ritmo: 9 | Roteiro: 9 | Polimento: 7

**Copiar** 
1. Uso de lente fisheye em POV para maximizar sensação de perigo e imersão.
2. Sincronização de legendas dinâmicas centralizadas no eixo focal.
3. Iluminação direcional dura simulando lâmpada de varanda contra cenário noturno.

**Como replicar no Blender/Python** 
1. **Camera Setup:** Criar uma câmera com lente *Panoramic/Fisheye* (Field of View alto) para distorção característica de corpo/câmera de segurança.
2. **Shader Toon:** Aplicar nós de *Shader to RGB* combinados com *Color Ramp* e contornos via *Solidify Modifier* invertido para o visual Cel-Shading.
3. **Automação via Python:** Usar script para importar dados de áudio e gerar keyframes automáticos de escala nas legendas flutuantes.

**Defeitos a evitar** 
Evitar movimentação de câmera excessivamente suave (falta realismo de POV humano/pânico); evitar iluminação muito difusa (perde o clima de suspense noturno).

## @historiza.ai — 7716349943484599572
conta @historiza.ai | views 2800000 | likes 225200 | duracao 118s | cortes detectados 67 (~34/min) | titulo: Você comprou 100 galinhas. E agora? 🐔 FAZENDA DO ZERO · Ep. 1 Tem um ...

**Formato/estrutura** 
* **Gancho:** Situação caótica instantânea ("Comprei 100 galinhas..."). 
* **Etapas:** Progressão lógica de resolução de problemas do campo (cerca, água, ração, galinheiro, poleiro, ninho). 
* **Twist:** Revelação técnica rápida a cada erro ("e lá se vão as suas galinhas"). 
* **CTA:** Pergunta interativa final ("qual bicho entra na fazenda?").

**Visual** 
* **Estilo:** 3D Low-poly estilizado (tipo simulador mobile). 
* **Render:** Eevee (foco em velocidade e cores chapadas). 
* **Texturas:** Cores sólidas (flat shading), sem texturas complexas/PBR. 
* **Luz:** Luz solar direta e chapada, sombras duras direcionais. 
* **Personagens/Cenários:** Avô caricato (chapéu de palha, barba, camisa xadrez) e galinhas geométricas esféricas. Cenário minimalista com árvores poligonais.

**Camera e cortes** 
* Cortes ultra-rápidos (~34 por minuto) alternando entre plano geral da fazenda, zoom-ins no personagem e close-ups nas galinhas/objetos para manter retenção alta.

**Efeitos/selos/legendas** 
* Sem legendas pesadas na tela; foco total na locução. Efeitos climáticos simples (chuva em partículas brancas verticais, transição de dia/noite por cor de céu).

**Audio** 
* **Voz:** Locução masculina dinâmica, tom narrativo e instrucional amigável. 
* **Música:** Instrumental leve, estilo "country alegre/fofo" em loop. 
* **SFX:** Sons pontuais de galinhas cacarejando, água caindo e chuva.

**Notas 0-10** 
* **Visual:** 6/10 
* **Ritmo:** 9/10 
* **Roteiro:** 9.5/10 
* **Polimento:** 5/10

**Copiar (3 efeitos concretos)** 
1. Transição de iluminação (dia para noite) para marcar passagem de tempo/perigo.
2. Partículas simples de chuva caindo em tela vertical.
3. Animação de múltiplos objetos repetidos em loop (aglomeração de galinhas).

**Como replicar no Blender/Python (3 passos)** 
1. **Modelagem Low-Poly:** Criar assets modulares simples (árvores, cercas, galinhas) usando pouquíssimos vértices e *Flat Shading*.
2. **Setup de Câmera Vertical:** Configurar a resolução de render para 1080x1920 e usar um script Python para duplicar e espalhar as 100 galinhas randomicamente dentro de um delimitador (`bpy.ops.mesh.primitive_cube_add`).
3. **Animação Sequencial:** Organizar a timeline com cortes secos de câmera focando em cada item construído (balde, caixa d'água, poleiro) sincronizados com o áudio.

**Defeitos a evitar** 
* Evitar realismo (texturas PBR complexas e raytracing tiram a identidade visual cômica/casual).
* Evitar câmeras estáticas longas (mata a retenção em vídeos verticais).

## @historiza.ai — 7716750828597660948
conta @historiza.ai | views 475900 | likes 50700 | duracao 118s | cortes detectados 67 (~34/min) | titulo: Você comprou 10 cavalos. E agora? 🐴 FAZENDA DO ZERO · Ep. 3 Mais de 3...

**Formato/estrutura**
- **Gancho:** Caos imediato com cavalos fugindo do caminhão (0-11s).
- **Etapas:** Construção lógica passo a passo (Cerca > Baia > Alimentação > Cuidados).
- **Twist:** Revelação humorística do cavalo no vaso sanitário (097s).
- **CTA:** Pergunta interativa sobre qual bicho vem no próximo episódio + menção ao comentário mais curtido.

**Visual**
- **Estilo:** Low-poly 3D estilizado (estética mobile game/Sims).
- **Render:** Eevee (otimizado para velocidade).
- **Texturas:** Cores chapadas (diffuse/principled BSDF sem roughness complexa), sem texturas PBR complexas.
- **Luz:** Luz solar forte direcional (Shadow soft), céu azul limpo padrão.
- **Personagens:** Vovô caipira caricato (barba geométrica, chapéu de palha, camisa xadrez) + animais low-poly expressivos.
- **Cenários:** Fazenda modular low-poly (terreno verde, árvores facetadas, celeiro vermelho).

**Camera e cortes**
- Formato vertical 9:16. Ritmo frenético: 67 cortes em 118s (~34 cortes/min). Alternância constante entre planos gerais da fazenda, closes no personagem executando ações e close-ups nos animais.

**Efeitos/selos/legendas**
- Sem legendas ativas visíveis no feed (foco na narração forte). Ícones e elementos de UI sutis (como setas de fast-forward).

**Audio**
- **Voz:** Narração masculina em ritmo acelerado, tom informativo mas bem-humorado.
- **Musica:** Trilha instrumental leve/cômica de fundo.
- **SFX:** Efeitos sonoros pontuais de ação (martelada, relincho, água).

**Notas 0-10**
- Visual: **8/10** (Charmoso e limpo)
- Ritmo: **9/10** (Prende do início ao fim)
- Roteiro: **9.5/10** (Storytelling educativo excelente)
- Polimento: **7.5/10** (Animações simples, mas funcionais)

**Copiar**
1. Transição rápida de cena baseada no gancho do roteiro ("e lá se vão seus cavalos").
2. Uso de humor absurdo e inesperado no meio/fim (cavalo no banheiro).
3. Estrutura de narrativa gamificada ("Episódio X", construindo algo do zero).

**Como replicar no Blender/Python**
1. **Modelagem Low-Poly modular:** Crie assets reutilizáveis (cercas, árvores, animais) usando modificadores *Decimate* ou modelagem direta com *Flat Shading*.
2. **Automação de Posicionamento (Python):** Use scripts para duplicar cercas e árvores ao longo de curvas de Bézier na fazenda.
3. **Rigging Simples:** Utilize rigs básicos sem IK complexo; o estilo low-poly aceita animações mais rígidas ("secas") típicas de jogos indie.

**Defeitos a evitar**
- Evitar renderização fotorrealista (Cycles com raytracing pesado que quebra a identidade visual).
- Evitar tempos mortos na animação; se o personagem está construindo, o corte deve vir logo em seguida.
- Evitar rigidez excessiva na câmera (mantenha cortes dinâmicos para mascarar animações simples).

## @historiza.ai — 7719267927257615636
conta @historiza.ai | views 322300 | likes 25000 | duracao 114s | cortes detectados 79 (~42/min) | titulo: Você comprou 5 ursos polares. E agora? 🐻‍❄️ FAZENDA DO ZERO · Ep. 10 ...

**Formato/estrutura**
- **Gancho:** Consequência caótica imediata ("você comprou 5 ursos e abre o caminhão").
- **Etapas:** Problema construtivo progressivo (fuga térmica, climatização, água, alimentação).
- **Twist:** Surgimento inexplicável e cômico de um pinguim.
- **CTA:** Escolher o próximo bicho nos comentários.

**Visual**
- **Estilo:** 3D Low-Poly estilizado (estética mobile/sandbox tipo *Roblox* ou *Unturned*).
- **Render:** Eevee (sem raytracing pesado, sombras duras).
- **Texturas:** Cores chapadas (flat colors) sem mapas de rugosidade complexos.
- **Luz:** Luz solar direta, brilhante e saturada.
- **Personagens/Cenários:** Fazendeiro caricato (barba branca, chapéu) e ursos angulares de malha baixa.

**Câmera e cortes**
- Cortes hiper-frequentes (~42 por minuto) alternando close-ups de ação e visão geral isométrica.
- Movimentos simples: zoom ins/outs e panorâmicas laterais rápidas via Python scripts.

**Efeitos/selos/legendas**
- Efeitos 2D simples colados na cena (partículas de neve, fumaça, confete, termômetro vetorial).
- Legendas automáticas dinâmicas centralizadas com destaque em cor nas palavras-chave.

**Áudio**
- **Voz:** Narração acelerada estilo *storytelling* irônico.
- **Música:** Lo-fi leve ou trilha de simulador de fazenda em loop.
- **SFX:** Sons cartoon de pancadas, água e trator sincronizados com as ações.

**Notas 0-10**
- Visual: 7.5 | Ritmo: 9.5 | Roteiro: 9.0 | Polimento: 7.0

**Copiar (3 efeitos)**
1. Transição de câmera baseada em *match cut* de objetos (ex: porta abrindo).
2. Partículas 2D flat saindo do modelo 3D (gelo, suor, corações).
3. Expressões faciais trocadas por texturas planas textuais nos olhos.

**Como replicar no Blender/Python (3 passos)**
1. **Low-Poly Generator:** Escrever script Python para aplicar modificador *Decimate* unificado em todos os assets da cena.
2. **Setup de Câmera:** Automatizar via script a rotação e zoom focal sequencial a cada X frames para garantir 40+ cortes/min.
3. **Lighting & Render Fast:** Usar *Workbench/Eevee* com *Color Management* em modo *High Contrast* para o visual saturado.

**Defeitos a evitar**
- Excesso de realismo (pelos complexos em XGen quebram a estética low-poly).
- Iluminação difusa (o estilo exige sombras duras e limpas).
- Falta de ritmo na edição (pausas maiores que 2 segundos matam a retenção).

## @historiza.ai — 7719117833023606068
conta @historiza.ai | views 278200 | likes 19200 | duracao 117s | cortes detectados 66 (~34/min) | titulo: Você comprou 100 patinhos. E agora? 🦆 FAZENDA DO ZERO · Ep. 9 Vocês p...

**Formato/estrutura**  
Gancho visual imediato (patinhos correndo atrás do fazendeiro); etapas narrativas em formato de "guia de sobrevivência/problema e solução" com tom humorístico; twist final educativo (diferença entre pato e marreco); CTA integrado aos comentários do TikTok ("Qual bicho vem agora?").

**Visual**  
Estilo Low Poly 3D estilizado com geometria facetada visível. Render flat/toon sem raytracing complexo. Texturas simples baseadas em cores sólidas (diffuse maps). Luz solar direcional com sombras duras. Personagens caricatos (idoso caipira de camisa xadrez, colar de ouro) e cenários rurais minimalistas (pasto verde vibrante, celeiros de madeira).

**Camera e cortes**  
Cortes ultra-rápidos (66 cortes em 117s, média de ~34 por minuto). Uso intensivo de *jump cuts*, close-ups dramáticos nos animais e planos gerais panorâmicos para contextualizar as construções na fazenda. Movimentos de câmera dinâmicos (zoom in/out rápidos).

**Efeitos/selos/legendas**  
Legendas dinâmicas centralizadas com destaque palavra por palavra. Selos flutuantes de UI simulando notificações do TikTok (comentários de usuários com avatares e corações). Efeitos de partículas simples (água, poeira, areia em formato de "S").

**Audio**  
Voz em off masculina com tom acelerado, coloquial e bem-humorado. Trilha sonora instrumental leve e repetitiva de fundo (estilo *country* cômico). SFX pontuais e exagerados (quack de patos, som de água, passos).

**Notas 0-10**  
Visual: 8 | Ritmo: 9 | Roteiro: 10 | Polimento: 7

**Copiar (3 efeitos concretos)**  
1. Transição de corte seco sincronizada perfeitamente com a virada de frase da locução.  
2. Animação de "pop-up" flutuante para exibir comentários reais de seguidores na tela.  
3. Efeito de partículas geométricas saindo das mãos do personagem (areia formando a letra "S").

**Como replicar no Blender/Python**  
1. **Modelagem Low Poly:** Crie ativos com contagem baixa de polígonos e ative o *Flat Shading* em todos os objetos. Use materiais *Principled BSDF* apenas com cores difusas sólidas.  
2. **Automação de Cenas (Python):** Use scripts para duplicar em massa os patinhos usando *Geometry Nodes* ou coleções instanciadas para preencher o cenário rapidamente.  
3. **Iluminação e Câmera:** Configure uma luz direcional forte sem sombras suaves (ou soft shadows mínimas) e renderize com Eevee para ganho de velocidade e visual 2D/3D cartoon.

**Defeitos a evitar**  
- Evitar renderizações fotorrealistas (Cycles com texturas PBR complexas que quebram a estética cartoon).  
- Evitar ritmo lento (respeite a média de 2 segundos por plano para não perder retenção).  
- Evitar animações faciais complexas (mantenha expressões rígidas e mudanças de pose instantâneas estilo *stop-motion*).

## @tramasquegrudam — 7711706648405953812
conta @tramasquegrudam | views 2300000 | likes 246000 | duracao 88s | cortes detectados 15 (~10/min) | titulo: Nessa cidade, todo filho é a cara do pai. 📮👨‍🦰 #nessacidade #historia...

**Formato/estrutura**
- Gancho (0-9s): Premissa absurda ("todo filho é a cara do pai, menos eu") com zoom na silhueta em dúvida.
- Etapas (10-54s): Acumulação de evidências circunstanciais (coincidências físicas, rotina cronometrada do carteiro, outros casos no bairro).
- Twist (55-82s): A investigação noturna/vespertina que expõe o "flagra" da mãe com o carteiro.
- CTA/Clímax (83-88s): O suspense cômico na janela antes do corte seco ("E?").

**Visual**
- Estilo: 2D vetorial chapado simulando cut-out de papel (estética *South Park* / *infográfico animado*).
- Render: Eevee (altamente chapado, sem sombras complexas, contornos pretos grossos (Freestyle/Inverted Hull)).
- Texturas: Cores sólidas (flat colors), sem gradientes complexos.
- Luz: Luz ambiente chapada frontal (sem oclusão de ambiente pesada).
- Personagens: Rigging simples de blocos/formas geométricas básicas com articulações rígidas.
- Cenários: Planos sobrepostos em parallax (2.5D).

**Câmera e cortes**
- Proporção vertical 9:16.
- Cortes secos frequentes a cada 5-6 segundos para manter o ritmo (*jump cuts* em momentos de revelação).
- Uso de planos médios frontais fixos intercalados com travings laterais simples (ex: van do correio passando).

**Efeitos/selos/legendas**
- Legendas dinâmicas centralizadas em caixa alta/baixa alternada, com contorno preto grosso e destaque amarelo nas palavras-chave ("ruivo", "dois minutos").
- Ícones flutuantes pontuais (relógio, binóculo, balões de diálogo).

**Áudio**
- Voz: Narração em primeira pessoa (VO) com tom irônico, cômico e infantil/ingênuo, em ritmo ágil.
- Música: Trilha instrumental leve de mistério cômico (estilo pizzicato de cordas) em loop sutil.
- SFX: Efeitos pontuais de desenho animado (campainha, atchim, chiado de cortina).

**Notas 0-10**
- Visual: 7/10 (simples, limpo e funcional para retenção).
- Ritmo: 9/10 (excelente uso de pausas e escalada cômica).
- Roteiro: 9.5/10 (construção de premissa e reviravolta muito bem amarradas).
- Polimento: 8/10 (sincronia perfeita entre áudio e legendas).

**Copiar**
1. Legendas automáticas dinâmicas com destaque de palavras-chave em amarelo.
2. Uso de silhuetas pontilhadas com interrogações para gatilhos mentais visuais.
3. Transições de cenário em parallax lateral 2.5D para simular deslocamento contínuo.

**Como replicar no Blender/Python**
1. **Modelagem/Rigging (Blender):** Crie os personagens com geometria low-poly plana e aplique um modificador *Solidify* com cor preta invertida para gerar o contorno (Toon Outline). Use *Drivers* em Python para automatizar piscadas de olhos simples.
2. **Parallax e Câmera (Blender):** Configure a câmera em resolução vertical (1080x1920) orthographic ou perspectiva com lente longa. Posicione os planos do cenário em eixos Z diferentes para criar profundidade em parallax via script Python ao mover a câmera no eixo X.
3. **Render (Python):** Configure o motor Eevee com *Freestyle* ativado para garantir as linhas pretas consistentes e exporte via script (`bpy.ops.render.render()`).

**Defeitos a evitar**
- Excesso de realismo 3D (perde a identidade cômica e ingênua do formato).
- Lentidão nas pausas (o ritmo decai se o espectador antecipar a piada).
- Falta de sincronia nas legendas com a voz (*timing* é crítico para retenção no TikTok).

## @tramasquegrudam — 7710716558926023956
conta @tramasquegrudam | views 2200000 | likes 183100 | duracao 76s | cortes detectados 19 (~15/min) | titulo: Nessa cidade, é proibido bater palmas. 👏🚫 #nessacidade #historia #ani...

**Formato/estrutura** 
- Gancho: "Nesta cidade é proibido bater palmas." + antecedente misterioso (0-3s).
- Etapas: Regras sociais locais (3-16s) → Investigação noturna casa por casa (16-52s) → Falsa pista eliminada (53-58s).
- Twist: O som vinha do próprio quarto dos pais (59-72s).
- CTA: Implícito no gancho/loop final (suspense corta sem conclusão).

**Visual**
- Estilo: 2D estilizado (estética de desenho animado chapado), simulável em 3D minimalista.
- Render: Eevee (Flat shading com outlines pretas grossas via *Solidify Modifier* invertido).
- Texturas: Cores sólidas sem gradientes complexos (estilo Toon/Cel-shading).
- Luz: Key light direcional fraca; luzes pontuais amarelas em janelas e lanternas.
- Personagens: Cabeças ovais grandes, olhos expressivos gigantes estilo anime, braços cilíndricos simples.
- Cenários: Blocos modulares simples (casas retangulares, interiores minimalistas).

**Camera e cortes**
- 19 cortes em 76s (~15 por min).
- Enquadramentos verticais fechados (Medium Close-Up e Medium Shot).
- Uso de zoom dramático lento (*Dolly Zoom* digital) em momentos de tensão (ex: corredor).

**Efeitos/selos/legendas**
- Legendas dinâmicas centrais em amarelo forte com borda preta (palavra por palavra destacada).
- Selos flutuantes de impacto ("TUM!", "CLAP!") com ondas sonoras concêntricas animadas.
- Ícones visuais contextuais (números flutuantes, setas de mapeamento).

**Audio**
- Voz: Narração em off (TTS masculina grave, limpa e ritmada).
- Música: Trilha de suspense investigativo de fundo com grave pulsante (*drone*).
- SFX: Palmas abafadas, passos estrondosos ("TUM!"), chiado de lanterna.

**Notas 0-10**
- Visual: 7.5 (Limpo e funcional para retenção mobile).
- Ritmo: 9.0 (Cortes frequentes sustentam 76s sem fadiga).
- Roteiro: 9.5 (Premissa forte + mistério crescente + reviravolta familiar).
- Polimento: 8.0 (Bom sincronismo de SFX e legendas).

**Copiar**
1. Legendas centralizadas com destaque de palavra ativa.
2. Ondas sonoras circulares expandindo a partir da fonte do barulho.
3. Transição rápida de mapa/gráfico para contextualizar a investigação.

**Como replicar no Blender/Python**
1. **Modelagem Low-Poly:** Crie assets modulares de casas e personagens com *Grease Pencil* ativo para linhas pretas de contorno.
2. **Setup de Câmera Vertical:** Configure a resolução da câmera para 1080x1920 e posicione-a em ortográfica ou perspectiva estreita (f=50mm).
3. **Automação via Python:** Use scripts para instanciar blocos de casas em grade e animar a escala de ícones de alerta (*CLAP!*) sincronizados com marcadores de áudio.

**Defeitos a evitar**
- Evitar fundos hiper-realistas (quebram a leitura rápida mobile).
- Evitar movimentação de câmera excessivamente lenta ou fluida (perde o dinamismo do TikTok).
- Evitar poluição visual de texto fora do terço inferior central.

## @tramasquegrudam — 7718541888868846868
conta @tramasquegrudam | views 1600000 | likes 234300 | duracao 174s | cortes detectados 25 (~9/min) | titulo: Nessa cidade, tudo é dividido em fogo e gelo… e a linha do meio começ...

**Formato/estrutura**  
- **Gancho:** Conflito dual imediato (fogo vs. gelo) e regra mortal ("só um lado vai sobreviver").  
- **Etapas:** Exposição do mundo dual, separação dos gêmeos, quebra do equilíbrio e investigação do mistério.  
- **Twist:** A linha está se movendo por sabotagem interna, culminando na quebra da regra final.  
- **CTA:** Implícito no gancho do final aberto ("mas nada aconteceu").

**Visual**  
- **Estilo:** 2D vetorial com profundidade simulada (pseudo-3D), proporções chibi.  
- **Render:** Cel-shading limpo sem ruído, forte contraste de paleta (quente/amarelo-vermelho vs. fria/azul-gelo).  
- **Luz:** Luz difusa sem sombras complexas, iluminação chapada focada na legibilidade.  
- **Cenários:** Linha central divisória nítida com muro de vidro translúcido separando dois microclimas.

**Camera e cortes**  
- Movimentos dinâmicos com zoom ins e pans laterais para acompanhar a ação. Cortes frequentes (9/min) mantêm o ritmo acelerado típico de storytelling viral.

**Efeitos/selos/legendas**  
- Legendas centralizadas, amarelas com borda preta grossa, destacando palavras-chave. Partículas sutis de neve e calor/fumaça flutuando na tela.

**Audio**  
- Narração em voz neutra (tipo IA narrador de histórias), trilha sonora misteriosa de fundo com sub-bass crescente, e SFX pontuais (vento, gelo trincando, passos).

**Notas 0-10**  
- Visual: 7.5 | Ritmo: 9.0 | Roteiro: 9.5 | Polimento: 8.0

**Copiar**  
1. Divisão de tela assimétrica com contraste térmico de cores.  
2. Legendas dinâmicas com destaque de cor por palavra falada.  
3. Uso de infográficos simples desenhados em papel para explicar regras do mundo.

**Como replicar no Blender/Python**  
1. **Setup da Cena:** Usar Geometry Nodes para gerar a malha da rua dividida ao meio, aplicando texturas proceduralmente em Python (`bpy.data.materials`).  
2. **Estilização:** Configurar o *Freestyle* ou *Line Art* no Eevee para contornos pretos grossos estilo 2D, com materiais *Emission* pura para look cel-shaded.  
3. **Animação:** Automatizar o deslocamento da linha divisória via script Python alterando coordenadas UV e posições de instâncias ao longo dos frames.

**Defeitos a evitar**  
- Excesso de realismo PBR (quebra a estética cartoon de fábula).  
- Cortes lentos que deixem o espectador entediado durante a exposição.  
- Falta de contraste nas legendas, prejudicando a leitura em telas pequenas.

## @tramasquegrudam — 7713934102998633748
conta @tramasquegrudam | views 1000000 | likes 143700 | duracao 113s | cortes detectados 4 (~2/min) | titulo: Nessa cidade, ninguém faz mais barulho que os meus vizinhos recém-cas...

**Formato/estrutura**  
Gancho (barulho absurdo dos vizinhos) > Etapas (escalada de vizinhos reclamando e tentativas do protagonista) > Twist (estavam jogando peteca obsessivamente) > CTA implícito no cliffhanger final.

**Visual**  
Estilo 2D digital simulando 3D plano ("papercraft/vector art"). Render cell-shading chapado com linhas de contorno (strokes) pretas grossas. Texturas lisas sem ruído. Luz frontal chapada com janelas acesas em amarelo quente. Personagens simplificados com olhos grandes expressivos. Cenários em corte transversal (estilo casinha de boneca).

**Camera e cortes**  
Plano geral fixo da fachada da casa com zoom lentos e cortes secos para planos médios/cortes transversais dos cômodos. Poucos cortes (apenas 4), priorizando a movimentação interna da cena em plano sequência por cômodo.

**Efeitos/selos/legendas**  
Legendas dinâmicas centralizadas estilo TikTok (fundo amarelo com texto preto, destaque palavra a palavra). Efeitos 2D de ondas sonoras rosa concêntricas, corações flutuantes, suor estilizado e linhas de impacto brancas (anime-style).

**Audio**  
Voz em off narrativa em primeira pessoa (grave/jovem), trilha sonora cômica de suspense/mistério em loop constante, sfx exagerados sincronizados com ações (alarme, vibração, estrondo, passos).

**Notas 0-10**  
Visual: 8 | Ritmo: 9 | Roteiro: 9.5 | Polimento: 8.5

**Copiar (3 efeitos concretos)**  
1. Ondas de choque/som circulares expansivas saindo da janela.  
2. Transição de zoom contínuo ao mudar de andar na casa.  
3. Ícones flutuantes de emoção (corações, interrogações) presos ao topo dos personagens.

**Como replicar no Blender/Python**  
1. Modelar cenários low-poly estilo "Dollhouse" com *Solidify Modifier* para bordas pretas grossas (Toon Shading via Principled BSDF + Emission leve).  
2. Usar câmeras ortográficas verticais (9:16) com animação de *Keyframes* simples em Z para simular o movimento de subida/descida entre andares.  
3. Automatizar via script Python a geração de *Grease Pencil strokes* para contornos e ondas de impacto baseadas na proximidade do personagem.

**Defeitos a evitar**  
Iluminação realista com sombras PBR complexas (quebra o estilo cartoon 2D plano); excesso de cortes rápidos (o vídeo original funciona bem mantendo o plano fixo e deixando a comédia fluir no timing do áudio).

## @tramasquegrudam — 7711832445196242196
conta @tramasquegrudam | views 797500 | likes 128700 | duracao 113s | cortes detectados 43 (~23/min) | titulo: Nessa cidade, existe um muro gigante entre o lado rico e o lado pobre...

**Formato/estrutura** 
- **Gancho:** Conflito socioeconômico instantâneo (muro gigante).
- **Etapas:** Rotina pobre -> Regras do velho Abel -> Decisão de subir -> Descoberta decepcionante -> Subida às nuvens.
- **Twist:** O "lado rico" é apenas outra favela idêntica; a verdadeira elite está acima das nuvens.
- **CTA:** Implícito na alta retenção (sem CTA falado).

**Visual** 
- **Estilo:** 3D estilizado com *Toon Shading* (Cell-shading simulando 2D).
- **Render:** Eevee (foco em velocidade e visual cartoon limpo).
- **Texturas:** Cores chapadas (Solid Colors) com linhas de contorno pretas marcadas (*Freestyle* ou *Solidify Normal Flip*).
- **Luz:** Iluminação plana com sombras rígidas; tons frios e desbotados embaixo, dourados vibrantes no topo.
- **Personagens:** Proporções simplificadas, olhos grandes expressivos, rigging básico (FK/IK simples).
- **Cenários:** Modular e repetitivo para baratear assets (casas idênticas, plantações em grid).

**Camera e cortes** 
- Cortes dinâmicos (~23/min) alternando planos gerais verticais, close-ups dramáticos de rostos e travellings verticais acompanhando a escalada.

**Efeitos/selos/legendas** 
- Legendas centralizadas, fonte grossa sem serifa, cores dinâmicas (amarelo/branco) com borda preta grossa. Partículas de chuva 2D e brilhos (*sparkles*) estilizados.

**Audio** 
- Narração em off (TTS humanoide ou IA limpa), trilha sonora misteriosa/melancólica em loop com crescendo nos momentos de revelação, SFX pontuais (chuva, afiação, passos).

**Notas 0-10** 
- **Visual:** 8.0 | **Ritmo:** 9.5 | **Roteiro:** 9.0 | **Polimento:** 8.5

**Copiar** (3 efeitos concretos)
1. Linha de contorno preta (*Outline*) grossa em todos os objetos 3D.
2. Transição de câmera vertical rápida simulando movimento de subida/escalada.
3. Legenda com destaque de palavra ativa sincronizada à fala.

**Como replicar no Blender/Python** (3 passos)
1. **Shader Toon:** Use o nó *Shader to RGB* conectado a um *Color Ramp* (constante) para gerar sombras chapadas. Aplique o modificador *Solidify* com material preto e *Flip Normals* para o contorno.
2. **Automação de Câmera (Python):** 
```python
import bpy
# Anima o eixo Z da camera verticalmente para simular escalada
cam = bpy.context.scene.camera
cam.location.z = 0.0
cam.keyframe_insert(data_path="location", frame=1)
cam.location.z = 150.0
cam.keyframe_insert(data_path="location", frame=300)
```
3. **Composição:** Adicione granulação leve e vinheta no Compositor para unificar o render 3D com o estilo cartoon.

**Defeitos a evitar**
- Usar iluminação PBR realista (acaba com a estética 2D).
- Excesso de polígonos nos personagens (mantenha a silhueta limpa e legível na vertical).
- Câmeras estáticas longas (mata a retenção no TikTok).
