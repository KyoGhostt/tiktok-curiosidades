# Referência 3D (assistido em 11/12 via vidIQ)
## @to_zero_ideia (usina, 141 s)
- Vídeo longo: 90–180 s. Estrutura "PROBLEMA -> FALHA -> PEÇA CERTA": faz versão simples (roda d'água + lâmpada), ela FALHA (badge vermelho FRACA DEMAIS), entra a peça nova (título amarelo TURBINA + badge verde), próximo problema.
- Selos (pílulas) o tempo todo: vermelho=problema, verde=solução, amarelo=peça nova (+título amarelo grande com pop).
- Efeitos: partículas, água subindo, peça quebra, faíscas, confete no fim, peixes, barco. Mascote só abre/fecha e comenta. Música leve + sfx por ação.
- CTA final: "Se sabia comente X / se não comente Y".
## @srmontanha (A onda p.1, 94 s)
- Cel-shade toon com contorno grosso, rostos MUITO expressivos (boca enorme), POV 1ª pessoa, começa no meio da ação, cortes rápidos (3–7 s), cliffhanger final, "parte N".
- Nome do falante em letras amarelas pequenas acima da legenda. Câmera com tremor. Vários cenários (bunker, debaixo d'água, helicóptero, barco, prédio caindo).
## Gaps do nosso motor
1 duração (nós 37 s) 2 selos vermelho/verde/amarelo 3 falha->conserto animado 4 partículas/água/quebrar 5 mais cenários 6 expressão exagerada 7 câmera tremida/cortes rápidos 8 confete/CTA comente
## @historiza.ai "Fazenda do Zero" (assistido Ep.1, 118 s, 2.5M views; 6 eps em 4 dias, 72K–2.5M)
- Série comentada: "Você comprou 100 galinhas. E agora?" Ep.N. Final pede "qual bicho entra no próximo? comenta". Ep seguinte cita "X de vocês pediram".
- Low-poly 3D. Estrutura: ERRO (caos livre 8 s) -> REWIND (efeito fita VHS + som) -> passo 1 -> consequência -> rewind -> upgrade... ~8 passos, cada um com número real (100 galinhas=20 L água/dia; 1 ninho p/ 4). Chuva/noite/bicho invasor como "problema". "Intruso" escondido (animal extra) pra pessoa achar nos comentários.
- Legenda: "Animação. Narração com voz sintética" na descrição.
## @tramasquegrudam "Nessa cidade, ..." (assistido 1 vídeo, 160 s; 100K–2.2M, ~400K típico)
- 2D recorte (não 3D), voz BR expressiva, relógio/medidor na tela, 2 mudanças visuais a cada 1,5 s, música de suspense que corta no twist. Estrutura: premissa absurda -> ameaça -> prazo -> plano -> falsa vitória -> TWIST/cliffhanger. Séries "Parte N".
- Veredito: o valor está no ROTEIRO (premissa + twist), não na animação 2D. Vale fazer "Nessa cidade..." no NOSSO motor 3D (personagens + cenários). NÃO fazer 2D recorte.
## Veredito geral
Formato campeão pra nós: série "Você comprou X. E agora?" (erro -> rewind -> upgrade com números reais) + histórias "Nessa cidade...". Vídeo 100–160 s.

## Referencias novas (15/12): Carli Fazendeiro (3D fazenda, galinhas/cachorro detalhados) e Sr Big te explica (3D realista-estilizado, Unreal-like): texturas PBR (grama, tijolo, concreto), sombra suave, DOF, personagens com roupa/rosto detalhados, animais com bigode/pelo, props mecanicos (engrenagem, tubos), muitos angulos, linhas de velocidade, selos pequenos. Nosso engine e low-poly chapado: falta textura, detalhe, animais, personagens. Passo 1 feito: ruido/relevo procedural nos materiais + bloom + AO.

## Efeitos vistos nos 5 videos novos (15/12) — copiar o EFEITO, nunca o conteudo/boneco
- REBOBINAR: faixas horizontais (scanline/glitch) + icone ⏪ no canto sup. esq., imagem desbotada ao voltar.
- Cortes: Sr Big ~1.6 s, Carli ~2.5 s (40-80 cortes por video); dog story com planos longos e camera lenta.
- Macro/detalhe: close extremo da peca (roda, capacete, disco de freio) com TAG pequena no canto ("FREIO A DISCO", "PASTILHAS", "BEM PRESO").
- Linhas de velocidade radiais (manga) + balao de fala "BORA!" + adesivo "PA!" (onomatopeia) em acao.
- Pilula de tempo com bolinha vermelha ("● SABADO", "● TERCA") = estrutura de semana.
- Dia -> noite (tom azul escuro, estrelas); agua mudando de azul pra verde suja; aneis de ondulacao + respingo; visao submersa.
- Visao raio-X/termica (circulo vermelho radial) e camera vindo de cima / drone.
- Particulas: coracoes, baloes, confete, graos flutuando, poeira ao cavar.
- Escala: personagem minusculo numa cena grande; chapeu voando; cena escura de transicao.
- Legenda: palavra por palavra branca com contorno, palavra-chave em amarelo.
- Qualidade: materiais com textura, sombra suave, props mecanicos (engrenagem, tubos, correia), animais com bigode/pelo/coleira.

## Repos reais achados em 1/1/2027 (shorts animados 3D feitos com Claude, codigo, gratis, MIT)
- mromidev/claude-animated-shorts — skill "cartoon-3d-short": personagens 2D em mundo 3D, three.js + Remotion, 55-70s. Video-tutorial: youtube.com/watch?v=SHzo1TJgKqM
- fahniazz/claude-shorts-skills (shorts-studio-skills) — extensao: legenda palavra a palavra, diretor IA, QA, Minecraft. Canal exemplo: UntoldAnimation
- emilsvenssonf/claude-3d-shorts-skills — 3 estilos (cartoon, drama/graphic novel)
- ssTtop/ai-3d-animated-shorts — usa MCP do Blender + Remotion + three.js
- rezabz/muse-animated-shorts — 100% local/gratis (Piper TTS, faster-whisper), exemplo pronto beer-flood
- Limites: render CPU ~3s/quadro (~100 min p/ 64s; cabe no Actions, limite 6h); gasta muita cota do Claude; estilo 2D-em-3D, nao rig 3D do @srmontanha.
- Auto mode bloqueou npm ci de repo de terceiros no sandbox: precisa aprovacao do dono ou rodar no Actions do proprio repo.
