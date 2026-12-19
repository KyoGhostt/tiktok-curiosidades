# MOLDURA 3D — por do lado ao replicar (atualizado 19/12)
Base: 14 videos virais assistidos (@srmontanha, @historiza.ai, @tramasquegrudam; robo `assistir_canais.yml` = yt-dlp + whisper + Gemini visao, notas em `docs/NOTAS_CANAIS_18-12.md`) + 5 videos do dono (Sr Big x2, camping, maquina-de-edicao, parkour). Copiar EFEITO, nunca conteudo/boneco.
Obs: notas de IA sao leitura aproximada (chutam "Eevee"); numeros de cortes sao medidos por ffmpeg.

## Numeros medidos
| Canal | Views top | Duracao | Cortes/min | Estilo |
|---|---|---|---|---|
| srmontanha (A onda) | 6M / 2.4M | 64-111s | 35 a 208 (POV caotico) | 3D toon, contorno grosso, fisheye POV |
| historiza.ai (Fazenda do Zero) | 2.8M | 114-118s | 34-42 | low-poly flat, vovo caricato, rewind |
| tramasquegrudam | 2.3M / 2.2M | 76-174s | 2-23 | 2D vetor cutaway |
| Sr Big te explica (dono) | - | 155-179s | ~3 (camera continua voando) | 3D diorama + etiquetas fixadas nos objetos |
| Maquina de edicao (dono) | - | 59s | ~8 | 3D produto/maquina limpa, UI, medidor |

## Checklist (nosso 3D deve bater TODOS antes de postar)
| # | Item | Referencia | Meta nossa | Nosso hoje |
|---|---|---|---|---|
| 1 | Duracao | 90-120s (serie) | 90-120s | ? preencher |
| 2 | Gancho | caos/regra absurda em 0-3s, sem intro | frase+acao no 1o segundo | |
| 3 | Cortes | 30-40/min (historiza/srmontanha) ou camera continua (Sr Big) | >=30/min OU voo continuo | |
| 4 | Contorno | linha preta grossa (Solidify invertido/Freestyle) | em todos os objetos | |
| 5 | Camera | POV fisheye+shake (srmontanha); voo suave (Sr Big); zoom lento (tramas) | 1 estilo por video, com movimento SEMPRE | |
| 6 | Etiquetas | pilulas pequenas presas ao objeto ("PAREDAO DE TERRA", "ESTACAO DE ESGOTO"), setas vermelhas pro problema | 1 a cada 6s | |
| 7 | Escala | diorama grande, personagem pequeno (capacete) crescendo ate cidade inteira | cenario cresce a cada etapa | |
| 8 | Personagem | cabecao, olhos grandes, expressao exagerada, acessorio unico | mascote Zeca 3D | |
| 9 | Efeitos | rewind VHS, particulas (chuva/confete/coracao), ondas de som, shake no impacto, motion blur | >=4 tipos | |
| 10 | Dia/noite | mudanca de cor do ceu marca tempo/perigo | >=1 | |
| 11 | Estrutura | erro caotico -> rewind -> passo com numero real -> consequencia -> upgrade (x8) | 8 passos | |
| 12 | Audio | voz expressiva ~2.2 pal/s + musica leve em loop + SFX por acao (whoosh, pop, bicho) | voz+musica+sfx | |
| 13 | Legenda | palavra por palavra, branca contorno preto, chave amarela, terco inferior | igual | |
| 14 | Comentarios | mostrar comentario real de seguidor na tela, "qual bicho/lugar no proximo?" | CTA final | |
| 15 | Final | cliffhanger "Parte N" ou pergunta | sempre | |
| 16 | QA | pacote.py: dur, audio, volume, quadro vazio | qa_ok=true | |

## O que fazer / melhorar (lista de trabalho 3D)
1. Toon shader + outline em TODO asset (Quaternius ja importa; falta Solidify invertido + Color Ramp constante).
2. Camera "voo continuo" estilo Sr Big (keyframes suaves + etiquetas ancoradas ao objeto) — melhor custo/beneficio p/ vídeo longo.
3. Etiquetas ancoradas (projetar posicao 3D -> 2D, pilula HTML/SVG) — reaproveita o motor 2D (pilula/pop/legenda).
4. Cenario que cresce (terreno -> casas -> cidade) com Geometry Nodes/instancias via Python.
5. Efeito rewind VHS + ondas de som + shake (compositor/ffmpeg).
6. Musica+SFX procedurais ja prontos no gerar.py 2D: reaproveitar.
7. Roteiro por IA (roteiro_ia.py) adaptado p/ serie "Voce comprou X. E agora?" com numeros reais.
8. Comentario real na tela (pop-up) como CTA.
9. Fisheye POV so se o tema for suspense (srmontanha).
10. Nunca: PBR realista, cortes lentos (>3s sem movimento), legenda fora do terco inferior.
