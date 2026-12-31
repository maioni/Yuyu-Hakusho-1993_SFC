# Release notes

## v5.0 (ptBR / enUS)
- Yellow-shirt Yusuke's Rei Gan (↓+X, and the Story's last fight): the ball vanished halfway and came back as scrambled blocks. It now crosses the whole screen. / Rei Gan do Yusuke de amarelo (↓+X e a última luta da História): a bola sumia no meio e voltava em blocos embaralhados. Agora cruza a tela inteira.
- Jin's wind blade (↓+X) crosses the whole scene. / A lâmina de vento do Jin (↓+X) atravessa a cena toda.
- No more one-frame cut pictures at the start of moves such as Kurama's ↓+B and Shishiwakamaru's ↓+X, nor the purple half screen in Toguro's aura (↑+B). / Sem quadros cortados no começo de golpes como o ↓+B do Kurama e o ↓+X do Shishiwakamaru, nem a meia tela roxa na aura do Toguro (↑+B).
- Faster scenes: 33% fewer lost frames across all moves, compared with v4.7. / Cenas mais rápidas: 33% menos quadros perdidos no total dos golpes, em relação à v4.7.
- MSU-1 patch: the secret tournament credits can have their own music, track 34. Without `-34.pcm` they play track 16, as before. / Patch MSU-1: os créditos do torneio secreto podem ter música própria, a faixa 34. Sem o `-34.pcm`, tocam a 16, como antes.
- MSU-1 Anime set: songs from the anime for this same patch (`docs/msu1/README_MSU-1_1993_Anime.txt`, `tools/msu1/anime93.py`). The audio is not included. / Conjunto MSU-1 Anime: músicas do anime para este mesmo patch. O áudio não está incluído.
- Game Over screen translated (it was still in Japanese). / Tela de Game Over traduzida (ainda estava em japonês).
- Portuguese: the hidden tournament now ends with "Parabéns!!" and "FIM" (they were "Congratulations!!" and "FIN"). / Em português, o torneio secreto termina com "Parabéns!!" e "FIM" (eram "Congratulations!!" e "FIN").
- Story and credits: Rinku was called "Suzuku". / História e créditos: o Rinku aparecia como "Suzuku".
- End of the Story: Yusuke now says "Rei Gan!", as in fights (it was "Spirit Gun!" / "Reigan!"). / Fim da História: o Yusuke diz "Rei Gan!", como nas lutas.
- Fights start with the bar names in place; the cartridge showed test digits for up to 2 seconds. / A luta já começa com os nomes das barras; o cartucho mostrava números de teste por até 2 segundos.
- The MSU-1 files are the same as in v4.3. Tested in Snes9x only. / Os arquivos do MSU-1 são os mesmos da v4.3. Testado só no Snes9x.
- PDF guide: every changed screen, Japanese and translated, side by side; how to tell round and square orbs apart. / Guia em PDF: todas as telas mudadas, japonês e tradução lado a lado; diferença entre os orbs redondos e quadrados.
- Tools / ferramentas: `tools/patch_voo.py`, `tools/patch_veloz.py`, `tools/patch_mascara.py`, `tools/patch_v48.py`, `tools/patch_gameover.py`, `tools/patch_parabens.py`, `tools/msu1/creditos93.py`.

## v4.7 (ptBR / enUS)
- Sound test (OPTIONS > SOUND), MSU-1 patch: VOICE plays the improved voices from the `.msu` file, as in fights. It used to play the cartridge ones. / Teste de som (OPÇÕES > SOM), patch MSU-1: VOZ toca as vozes melhoradas do `.msu`, como na luta. Antes tocava as do cartucho.
- The standard patch is identical to v4.6. / O patch normal é idêntico ao da v4.6.
- The MSU-1 files (`.msu`, `.pcm`) are the same as in v4.3. / Os arquivos do MSU-1 são os mesmos da v4.3.
- Tested in Snes9x only: all 68 voices, random buttons with music, and a fight. / Testado só no Snes9x: as 68 vozes, botões ao acaso com música e uma luta.
- Tool / ferramenta: `tools/msu1/msu93_voz.py`.
- PDF guide: how to tell MSU-1 and the voices are working in the 1994 game (blue frame), and what its S, A, B and C ratings mean. / Guia em PDF: como saber se o MSU-1 e as vozes funcionam no jogo de 1994 (moldura azul) e o que são as notas S, A, B e C.
- PDF guide: two new pages on the orbs (pictures, how to get them, which button to press) and a move card for the 1994 unmasked Karasu. Open and fixed glitches of both games: `docs/GLITCHES.md`. / Guia em PDF: duas páginas novas sobre os orbs (fotos, como ganhar, que botão usar) e a ficha do Karasu sem máscara de 1994. Glitches abertos e corrigidos dos dois jogos: `docs/GLITCHES.md`.

## v4.6 (ptBR / enUS)
- No more scrambled bodies for one frame at more than 30 scene changes, such as Genkai's ↓+A. The console sends 6 KB of graphics per frame and these scenes need more, so in the Japanese game the rest of the body was still the previous picture. The body now waits one frame. / Sem corpos embaralhados por um quadro em mais de 30 trocas de cena, como o ↓+A da Genkai. O console envia 6 KB de desenhos por quadro e essas cenas precisam de mais; no jogo japonês o resto do corpo ainda era a imagem anterior. Agora o corpo espera um quadro.
- HD mode: smoothing filters and guide in `hd/`. The ROM does not change. / Modo HD: filtros e guia em `hd/`. A ROM não muda.
- How to open the hidden Story menu with cheat codes: `docs/PASSWORDS_E_CHEATS.md`. / Como abrir o menu escondido da História com códigos: mesmo arquivo.
- The MSU-1 files (`.msu`, `.pcm`) are the same as in v4.3. / Os arquivos do MSU-1 são os mesmos da v4.3.
- Checked in Snes9x: 8 moves of each of the 18 fighters. Not tested on MiSTer or a console. / Testado só no Snes9x.
- Tool / ferramenta: `tools/patch_motor.py`.

## v4.5 (ptBR / enUS)
- No more blue block for one frame at the scene change of younger Toguro's Void Fist (↓+X, MSU-1 patch). When the game finished its work early, it wrote the positions of the new scene before the old one was drawn. The screen now uses the values sent with the graphics. / Sem o bloco azul de um quadro na troca de cena do Punho Vazio do Toguro mais novo (↓+X, patch MSU-1).
- Same cause, both patches: Genkai's ↓+A no longer loses the background for one frame. / Mesma causa, nos dois patches: o ↓+A da Genkai não perde mais o fundo por um quadro.
- The MSU-1 files (`.msu`, `.pcm`) are the same as in v4.3. / Os arquivos do MSU-1 são os mesmos da v4.3.
- Checked in Snes9x: 8 moves of each of the 18 fighters against v4.4. Not tested on MiSTer or a console. / Testado só no Snes9x.
- Tool / ferramenta: `tools/patch_motor.py`.

## v4.4 (ptBR / enUS)
- Energy ball of Yusuke's and Genkai's Rei Gan and Chu's Booze Bullet: in the Japanese game it left the screen on frame 81 of 141 and the rest of the scene was empty. It now stays visible for the whole flight. The move takes the same time. Tool: `tools/patch_voo.py`.
- Readings (romaji) over the battle text: 76 corrected or spaced by word. Wrong ones: Kuesutaa Main (was "Ruura Main"), Toreesu Ai, Maddi Bomu, Shura Toppuugeki, Shura Reppuuzan, Senpuuken, Shuureppa, Ressenshou, Hissatsu. No gaps inside words any more.
- Suzuki: "I make legends!!" / "Eu crio lendas!!" (was "I build muscle!!"); "Clown's Illusion!" / "Ilusão de Palhaço!" (was "Crowns Illusion"; the katakana allows both, and he fights dressed as a clown).
- ptBR: the names "Bomb" and "Mine" are now "Bomba" and "Mina".
- The MSU-1 files (`.msu`, `.pcm`) are the same as in v4.3.
- Checked in Snes9x: 8 moves of each of the 18 fighters against the Japanese ROM. Not tested on MiSTer or a console.
- Known issue, MSU-1 patch only: one frame (1/60 s) of a blue block at the scene change of younger Toguro's Void Fist (↓+X). Fixed in v4.5.

## v4.3 (ptBR / enUS)
- MSU-1 patch: the 119 fighter voices play in better quality from the `.msu` file, on the SNES sound chip, while MSU-1 plays the music. Sources: 24 from the CD (16 kHz), 27 from the 1994 cartridge (10.7 kHz), 68 from the 1993 cartridge with a fixed tone adjustment (8 kHz). They are the same recordings in all three.
- With an empty `.msu`, or without MSU-1, the original voices play. The sound test was not checked with the new voices.
- Character select: R goes to the next outfit / color / form, L goes back.
- Measured in Snes9x: the voice data never ran out in the fights tested; a voice starts 2 to 5 frames after the game asks for it, up to 13 in some power-up moves. Checked in one-on-one, team, hidden tournament and Story. Not tested on MiSTer or a console.
- ptBR shows CPU and enUS shows COM, as in the Japanese original.
- Tools: `tools/msu1/msu93_voz.py`, `tools/msu1/vozes93.py`, `tools/msu1/mkvoz93.py`, `tools/paletas/paletas93.py`. How it works: `docs/msu1/VOZES.md`.

## v4.2 (ptBR / enUS)
- Battle bars named: LIFE / VIDA (top), GUTS / GARRA (red bar, 闘気: the longer you hold, the stronger the action), TECHNIQUE / TÉCNICA (blue), ENERGY / ENERGIA (yellow). They replace HP / TEC / MP next to the bars.
- Fixed: on character select, picking Yusuke in the shirt and staying on him showed a wrong face under the 1P tag (v4.0 and v4.1). The tournament symbol shows again.
- The letters keep their colors during moves and auras.
- Patch files rebuilt on 2026-12-27: the expansion from 2 MB to 4 MB is written out in full, so they also work in simpler patchers and on a ROM that was already expanded. The game is the same, byte for byte.
- Tools: `tools/patch_hud.py`, `tools/paletas/paletas93.py`, `tools/mkips.py`.

## v4.1 (ptBR / enUS)
- Fixed: white, blue, black or red squares appeared behind the HP / TEC / MP letters during some moves (e.g. Chu, Suzuki, Toguro). The letters used a palette that those moves replace. This was a bug of the translation, not of the Japanese game.
- The letters are now on the same layer and in the same colors as the bars, with a black outline, and the original panel art is back underneath.
- Tool: `tools/patch_hud.py`.

## v4.0 (ptBR / enUS)
- Character select (one-on-one): L / R on Yusuke cycles through 4 outfits: green uniform, red uniform, yellow shirt, blue shirt. The shirt used to need the BABABABA password. Cyan frame = the other outfit; golden eyes = alternate color.
- With BABABABA Yusuke still starts in the shirt, and L / R reaches the uniform.
- Hidden tournament: choosing the same portrait on both sides now starts it even if player 1 picked Yusuke's shirt or Toguro 100%.
- Tool: `tools/paletas/paletas93.py`.

## v3.4 (ptBR / enUS)
- ptBR: team battle header "Ordem de luta: COM" -> "Ordem de luta: CPU", matching the CPU label. enUS: same game as v3.3, new number only.

## v3.3 (ptBR / enUS)
- Fixed: in Free Battle, XXXXXXXX, BABABABA or YABAYABA without L + R held on controller 2 froze the game after character select (v2.0 to v3.2). One-on-one and team battles load with all three.
- Docs: what every password does (`docs/PASSWORDS_E_CHEATS.md`).

## v3.2 (ptBR / enUS)
- Password screens: L / R on controller 1 fills in the previous / next password. Story lists its 11 stage codes in order; Free Battle lists XXXXXXXX, BABABABA and YABAYABA. L + R together still moves the mascot, and L + R on controller 2 (hidden mode) is unchanged.
- Fixed: from v2.0 to v3.1 every Story password started the game from the beginning. They open the right stage again.
- Tool: `tools/patch_senhas.py`.

## v3.1 (ptBR / enUS)
- Scene changes during moves no longer flash one frame of scrambled background (e.g. Kuwabara ↓+B and ↑+Y). When the game ran late, the split-screen interrupt used the new scene's settings before its colors and graphics had been sent. This was a bug in the original Japanese game.
- Turning on a clipping effect while another one is active no longer cuts that frame in half.
- Tool: `tools/patch_motor.py` (works on both games, with or without MSU-1).

## v1.6 (ptBR) / v1.3 (enUS)
- Title screen: translator credit line now reads "PT-BR MAIONI-2026" / "EN-US MAIONI-2026" (digits added to the 3x5 font).
- Patches: `pt/patch/YuYuHakusho1993_ptBR_v1.6.ips`, `en/patch/YuYuHakusho1993_enUS_v1.3.ips` (JP ROM, MD5 7c1b4a78dca0a2cd3acd23b419213601).

## v1.5 (ptBR) / v1.2 (enUS)
- Title screen: the white and yellow copyright lines are centered like the Japanese original, drawn at the original's height and stroke, with a round © of the original size.
- Patches: `pt/patch/YuYuHakusho1993_ptBR_v1.5.ips`, `en/patch/YuYuHakusho1993_enUS_v1.2.ips` (JP ROM, MD5 7c1b4a78dca0a2cd3acd23b419213601).

## v1.4 (ptBR) / v1.1 (enUS)
- Title screen: translator credit line at the bottom ("PT-BR MAIONI" / "EN-US MAIONI") in the same white 3x5 font as the subtitle.
- Patches: `pt/patch/YuYuHakusho1993_ptBR_v1.4.ips`, `en/patch/YuYuHakusho1993_enUS_v1.1.ips` (JP ROM, MD5 7c1b4a78dca0a2cd3acd23b419213601).

## v1.3 (ptBR only)
- The "J" in the 1J/2J tags and in the portrait cursor banners has a wider top bar, matching the width of the CPU letters.
- Patch: `pt/patch/YuYuHakusho1993_ptBR_v1.3.ips` (JP ROM, MD5 7c1b4a78dca0a2cd3acd23b419213601).

## v1.2 (ptBR only)
- Title screen subtitle now has the accent: "RELATÓRIO DO MUNDO ESPIRITUAL".
- Patch: `pt/patch/YuYuHakusho1993_ptBR_v1.2.ips` (JP ROM, MD5 7c1b4a78dca0a2cd3acd23b419213601).

## v1.1 (ptBR only; enUS stays v1.0)
- "1P/2P" -> "1J/2J" (Jogador) and "COM" -> "CPU" in every image: player tags on character select / fight, key-config labels, the "1J VS CPU / 1J VS 2J" plates, and the cursor banners over the portraits. The new J has the same height as the original "1" with a long leg.
- Patch: `pt/patch/YuYuHakusho1993_ptBR_v1.1.ips` (JP ROM, MD5 7c1b4a78dca0a2cd3acd23b419213601).

## v1.0 (enUS / ptBR)
- Move names unified with the 1994 *Tokubetsu-hen* translation (v2.0): same names in both games (e.g. Spirit Wave/Onda Espiritual, Evil Flame ... / Chamas Mortais, Cursed Ice / Gelo Maldito, Shura Whirlwind Fist / Punho do Furacao Shura, Great Wheel / Grande Roda, Demon Yo-Yo / Ioio Demoniaco).
- Genkai's three-step chant fixed (it was shifted by one line): "Light! Purify!! Judgment!!!" / "Luz! Pureza!! Juizo!!!".
- The battle speech box shows only ~28 characters (speaker name included). Lines that did not fit drop the speaker name; the few that were still too long use a short form (e.g. "Purgatory Scorch", "Corpo Congelado"). Full names stay on the {S} labels.
- README is now bilingual (EN + PT).
- Patches: `en/patch/YuYuHakusho1993_enUS_v1.0.ips`, `pt/patch/YuYuHakusho1993_ptBR_v1.0.ips` (apply to the headerless JP ROM, MD5 7c1b4a78dca0a2cd3acd23b419213601).

## v0.56
- Corrigido: no encerramento, o Reigun de Yusuke no mar (gelo se espalhando) e o arco-iris nao apareciam nas versoes traduzidas. Causa: o leitor de sprites do motor ($8C:88F7) tinha sido desviado junto com o roteiro para o banco $FE e perdia os dados fixos do banco $0C. Agora so o interpretador de texto le o banco $FE.

## v0.55
- Corrigido: a cena do mar/ilha do capitulo 4 (senha YYXXABYA) podia ficar presa/lenta dependendo do tamanho do texto (observado no PT-BR v0.54). Causa: leituras acidentais do motor na area espelhada do banco $C1, onde o roteiro estava. Agora o roteiro fica no banco $FE (fim da ROM) e o banco $C1 espelha os dados originais do JP. Varredura de todos os capitulos (JP/EN/PT) conferida.
- Quando o mesmo personagem continua falando na mesma linha, o nome nao se repete mais (ex.: Yusuke: "Voces..." "Certo, conto com voces!!").
- Creditos: Shuichi Sakurazaki, Beautiful Technician Gabu, Ooosugi, Koujimaro.

## v0.54
- Encerramento: nomes do elenco longos (Toshiyuki Morikawa, Kappei Yamaguchi etc.) nao quebram mais a linha (recuo ajustado).
- Equipe: nomes em kanji romanizados (Shuichi Sakurazaki, Pierre Naka-3, Pierre Naka (Elder Bro), Beautiful Technician Gabu, Koujimaro, Seion Studio). Nomes ja em letras latinas do original mantidos.

## enUS v0.19 / ptBR v0.17
- Tela de modo: placas ストーリー e フリー対戦 redesenhadas (HISTÓRIA / COMBATE LIVRE; STORY / FREE BATTLE) com a fonte pixel do Tokubetsu-hen (tools/patch_menus.py). OPTION ja estava em ingles. Barra do topo (texto) pendente.

## ptBR v0.16
- Tela "Apresentando o": PROJETO acima do logo YU YU HAKUSHO (ordem do PT); enUS mantem PROJECT no fim.

## ptBR v0.15
- "z" de "Produzido" mais fino, no peso das outras letras.

## enUS v0.18 / ptBR v0.14
- MP com M de 5 px de largura (nao parece mais H); ids de tile livres reaproveitados.
- ptBR: telas iniciais traduzidas (ver abaixo, antes v0.13).

## ptBR v0.13
- Telas iniciais: "Produzido por NAMCO LTD.", "Apresentando o ... PROJETO" (tools/patch_intro.py; BG 16x16 2bpp; tiles novos em blocos extras carregados por um stub). enUS mantem o original. Titulo (PRESS START) pendente.

## enUS v0.17 / ptBR v0.12
- HP vermelho nas laterais da barra de vida do topo (mesmo mecanismo da legenda; paleta BG 7 ganhou o vermelho no indice 13).

## enUS v0.16 / ptBR v0.11
- MP 1 px mais abaixo (y 201); TEC e MP da esquerda 1 px para a esquerda (x 32).

## enUS v0.15 / ptBR v0.10
- MP volta 2 px acima (y 200); TEC fica em y 170.

## enUS v0.14 / ptBR v0.9
- TEC e MP 2 px mais abaixo (y 170 e 202).

## enUS v0.13 / ptBR v0.8
- HUD de batalha: legenda junto das barras (TEC azul acima da barra azul, MP amarelo abaixo da barra amarela, dos dois lados); HP ja existe na barra do topo.
- Paleta BG 7 propria aplicada por hook no NMI (so em batalha); blocos realocados em $80:EA20+.
- Orbes: HP / TEC / MP. Menus e logo ainda pendentes.

## enUS v0.9 / ptBR v0.4 (03/12/2026)
**Abertura, modo História (cenas 1–56) e encerramento/créditos traduzidos** (EN e PT-BR), tudo em `story/story_tr.tsv` (chave `cena.página`). Quebra de linha manual em 28 colunas, no máximo 4 linhas por janela (textos longos são divididos em telas), velocidade de digitação dobrada e tempo de leitura proporcional ao tamanho do texto. Nomes adaptados do japonês; elenco e equipe em romaji (nomes em kanji da equipe mantidos).
Mudança técnica: o roteiro traduzido não cabia no banco $8C (23 KB contra 19,9 KB), então foi movido para o banco $C1 (arquivo 0x208000); as 31 leituras do roteiro no motor (`LDA $0000,X`) viraram `JSR` para trampolins em $8C:F7C4 que leem `$C1:0000+k,X`. Os ponteiros da tabela de cenas ($8C:902C) continuam 0x8000–0xFFFF. Fonte da história com glifos latinos nos códigos de kana não usados. Ferramentas: `tools/build_story.py`, `tools/build_all.sh`.
Pendente: textos gráficos do torneio ("誰が戦いますか?", "それでは試合開始です!", "選手の勝利です!") e menus.

## enUS v0.8 / ptBR v0.3 (02/12/2026)
Correção de compatibilidade: a ROM tinha 2 MB + 32 KB (tamanho que alguns emuladores/flashcarts mapeiam errado e a abertura não iniciava). Agora a ROM é **4 MB** (potência de 2), cabeçalho com tamanho 4 MB e checksum corrigido; o banco novo fica em $C0 (offset 0x200000). Testado no snes9x (abertura inicia igual à ROM original). Sem mudanças de texto.

## enUS v0.7 / ptBR v0.2 (02/12/2026)
Correção: o modo História usa a **mesma fonte de kana** da batalha (`$7E:4000`, carregada de `B4:ACCC`), então as v0.5/v0.6/ptBR v0.1 deixavam o texto japonês da história com letras trocadas. Agora a história carrega uma cópia da fonte original (novo banco, `$C0:E000`; chamada em `$8C:0050` redirecionada) e só a batalha usa a fonte modificada. Sem outras mudanças de texto.
Análise da história (em andamento): roteiro em `$8C:9000–$CCDF+`, 58 cenas (tabela de ponteiros em `$8C:902C`), bytes de kana = código da fonte de batalha + 0x10 (07 = modo kana; 08/09/0a = páginas de kanji; 0c…0d = mensagem; 17/18 = 「 」).

## ptBR v0.1 (02/12/2026)
`pt/patch/YuYuHakusho1993_ptBR_v0.1.ips` (aplicar na ROM JP, MD5 7c1b4a78dca0a2cd3acd23b419213601). **Primeira versão em português do Brasil: 291/291 mensagens de batalha**, com acentos (ã ç é ê í ó ô õ ú etc.), mesmos nomes dos personagens e furigana em romaji. Texto em `pt/battle_pt.tsv`. Alguns nomes de golpe foram encurtados para caber na caixa e no espaço de strings.

## enUS v0.6 (02/12/2026)
`en/patch/YuYuHakusho1993_enUS_v0.6.ips`. **Furigana em romaji em todas as mensagens que tinham furigana no original** (falas, narrações e golpes: 156 mensagens, antes só as 34 etiquetas). Os leituras vêm dos glifos de furigana do original (`en/ruby_en.tsv`).
Mudança técnica: a ROM cresce 32 KB (novo banco $C0 no fim): tabela de ponteiros + strings foram movidas para lá e a rotina de texto ($80:E17A) usa DB=$C0 (antes o espaço em $87 não bastava). Os romaji usam sílabas agrupadas em células de 16 px (até 172 glifos).

## enUS v0.5 (02/12/2026)
`en/patch/YuYuHakusho1993_enUS_v0.5.ips`. **Furigana em romaji** sobre as etiquetas de golpe: a tradução fica na linha principal e a leitura original (ex.: SHUYOU TAISHIN sobre "Booze Body Wrap") aparece em letras miúdas 3x5 acima, como no outro jogo. Bloco de furigana da ROM (LZ em 0x19E761, 16x8 px por glifo) regravado com `en/ruby_en.tsv` + `en/ruby_font3x5.json`. "Shide no Hagoromo" virou "Feather Robe of Death" (romaji no furigana). Algumas leituras foram transcritas do furigana original na tela (ex.: Tame no Ken, Bakuniku Koutai podem precisar de revisão).

## enUS v0.4 (02/12/2026)
`en/patch/YuYuHakusho1993_enUS_v0.4.ips`. **291/291 mensagens de batalha em inglês.** Últimos kanji decifrados pela tabela de kanji da WRAM (`$7E:B000`, 32 B/glifo, esquerda 16 B + direita 16 B, igual em todas as lutas): 雪菜 (Yukina), 勝負, 愛, 私, 美, 喝, 擬態, 護, 夢花粉, 鬼. Tabela em `data/k93_manual.json`.
Faltam: menus, história, abertura, créditos; furigana em romaji nas etiquetas de golpe.

## enUS v0.3 (02/12/2026)
`en/patch/YuYuHakusho1993_enUS_v0.3.ips`. 278 de 291 mensagens de batalha em inglês (+24). Os kanji restantes foram lidos nas capturas de tela do usuário (furigana visível): Rose Fragrance, Dark Secret Art, Demon Flame Assault/Meteor, Drunk Illusion Bind, Shura Clay Armor, Iron Muscle Body, Angry Roar, Battle/Protect Aura etc.
Faltam 13 mensagens; menus, história, abertura e créditos continuam em japonês.

## enUS v0.2 (02/12/2026)
`en/patch/YuYuHakusho1993_enUS_v0.2.ips`. Agora 254 de 291 mensagens de batalha em inglês (+61): nomes de golpes dos chefes e rivais (Chu, Touya, Jin, Risho, Shishiwakamaru, Suzuki, Karasu, Bui, Toguro, Suzaku/Murugu), etiquetas de técnica centralizadas na caixa.
Faltam ~37 mensagens com kanji ainda não decifrados, além de menus, história, abertura e créditos.

## enUS v0.1 (02/12/2026)
Primeira versão do patch IPS em inglês: `en/patch/YuYuHakusho1993_enUS_v0.1.ips` (aplicar na ROM JP, MD5 7c1b4a78dca0a2cd3acd23b419213601).
- Modo luta: ~193 de 291 mensagens de batalha (falas e nomes de golpes) em inglês, com fonte latina 8x16 de largura fixa.
- Ainda em japonês: ~98 mensagens (golpes com kanji não decifrados), menus, modo história, abertura e créditos.
- Reconstruir: `tools/build_battle_en.py` + `tools/mkips.py` (ver `en/README.md`).

## enUS v0.12 / ptBR v0.7
- HUD de batalha: os kanji 技/霊 das barras foram mantidos; legenda colorida na linha inferior do painel, como no Tokubetsu-hen: 体力 HP (vermelho), 技 TEC (azul), 霊 MP (claro). Blocos do painel e do mapa relocados para o espaço livre de $80:EA20/$80:FD00 (tools/patch_hud.py).
- Orbes (sprites vermelho/azul/amarelo, formas quadrada e redonda): 愛/技/霊 trocados por HP / TEC / MP (bloco LZ $8F:D8C4).
- Menus e tela de logo ainda em japonês (mapeamento em andamento).

## ptBR v0.18 / enUS v0.20
- Menus: novas placas OPÇÕES, NOVO JOGO, SENHA (ptBR), TECLAS e SOM (ptBR), KEY CONFIG e SOUND (enUS), com a mesma fonte pixel. Textos do topo e rótulos pequenos ainda em japonês.

## ptBR v0.19
- Tela de senha do modo história: rótulo "PASSWORD" (gráfico de fundo, bloco 0xC28EF) trocado por "SENHA" (tools/patch_pwlabel.py). enUS mantém PASSWORD.
- ptBR v0.19 / enUS v0.21: limpeza de restos de katakana nas bordas das placas TECLAS/SOM (KEY CONFIG/SOUND), faixa maior em HISTÓRIA e acentos (´ ~) elevados para não colarem na letra.
- ptBR v0.20 / enUS v0.22: placas redesenhadas somente dentro da faixa interna (y150-161, x26-117); moldura branca preservada e sem restos do texto japonês.
- ptBR v0.21 / enUS v0.23: texto da placa HISTÓRIA/STORY 1 px mais acima.
- ptBR v0.22 / enUS v0.24: CORRECAO — o patch das placas gravava preenchimento alem do fim real dos blocos LZ (tamanho estimado por re-compressao), corrompendo a tela da NAMCOT e uma placa do menu de combate. Agora usa lzp.size() (tamanho real). STORY (enUS) 1 px abaixo.
- ptBR v0.23: START da tela de senha -> INICIAR (placa da entrada 2 da tabela de sprites). enUS mantém START.
- ptBR v0.24 / enUS v0.25: START->INICIAR sem corromper a entrada vizinha (compressor LZ agora otimo, com trava de tamanho); visual das placas inalterado.
- ptBR v0.25 / enUS v0.26: placas dos formatos de combate: UM CONTRA UM / EM EQUIPE (ptBR), ONE ON ONE / TEAM BATTLE (enUS). '1P VS COM' e '1P VS 2P' ja eram em ingles.
- ptBR v0.26 / enUS v0.27: frases de golpe com mais de 28 colunas (ex.: 'Kuwabara 「Espada Rebatedora!」') estouravam a caixa de texto e jogavam o 」 para o canto; textos encurtados (maximo 28 incl. nome e aspas).
- ptBR v0.27 / enUS v0.28: TEXTOS DO TOPO dos menus traduzidos (16 frases: modo de jogo, onde começar, senha, tipo de luta, membros, ordem de luta, resultados, opções, teclas...). Eram tiles pré-renderizados (bloco LZ 0x6CE87) montados por um mapa de 2x16 células (bloco 0x7DDAB); tools/patch_headers.py redesenha cada frase com a fonte latina do jogo e realoca tiles. A frase "誰が戦いますか?" da seleção de personagens usa outro mapa (a fazer), assim como nomes e rótulos pequenos.
- ptBR v0.28 / enUS v0.29: seleção de personagens: cabeçalho ("Quem luta?" / "Who fights?", tiles 23..44) e NOMES dos 18 lutadores (bloco 0x7BA39, 19 conjuntos de 16 tiles) em letras latinas. Pendente: rótulo do modo (タイマン勝負, sprites), rótulos pequenos de som/teclas, título.
- ptBR v0.29 / enUS v0.30: rótulo do modo na seleção (UM A UM / EM EQUIPE; ONE ON ONE / TEAM BATTLE; sprites do bloco 0x78000, tools/patch_label.py), cabeçalho da tela de início da luta ("Que comece a luta!" / "The match begins!") e o kanji vermelho de VS trocado por "VS" vermelho com contorno branco (bloco 0x7E79E, tools/patch_vs.py).

## ptBR v0.30 / enUS v0.31
- Telas de som e teclas: rótulos pequenos traduzidos (ESTEREO/MONO, TOM, MODO, VOZ, SAIR, ESQUIVA/DEFESA/ALTA DEF/BAIX DEF, FRA/FOR SOCO, botões T/D/E/S, VOLT/FIM).

## ptBR v0.31 / enUS v0.32
- Título: © traduzidos ("© Y. Togashi/Shueisha", "© Fuji TV/Studio Pierrot"); ptBR com "PRESSIONE START" (enUS mantém PRESS START).
- Ordem da equipe: plaquinhas 一二三四大将 viram 1 2 3 4 e CAP.

## ptBR v0.32 / enUS v0.33
- VS: contorno branco e visual itálico laranja-avermelhado; telas de som/teclas com fundos e cores por opção como no original (VOLTAR legível).
- Título: "g" do Togashi corrigido, PRESSIONE START maior, furigana "YU YU HAKUSHO".
- Ordem da equipe: caixas azuis 先鋒/次鋒/... viram 1/2/3/4/CAP.
- Telas de resultado: "venceu!/wins!", "Time X vence!/Team X wins!" e "começa!/starts!" (tools/patch_result.py). Nomes de rodada (先鋒 etc.) ainda em kanji.
- "Mad Door" mantido como nome do golpe do Risho.

## ptBR v0.33 / enUS v0.34
- Nomes de rodada nos cabeçalhos (先鋒 etc.) viram 1/2/3/4/CAP (bloco 0x7EE81); frase "fight!/luta!".
- Medalhão vermelho central do HUD (orb de HP): fundo/glifo trocados (fundo vinho, letras claras como no original).
- Rótulo do modo na seleção (UM A UM / ONE ON ONE): texto branco com contorno escuro, índices do original.
- Modo história: a duração de cada página traduzida nunca é menor que a do japonês (esperas + digitação), mantendo a sincronia com as imagens.

## ptBR v0.34 / enUS v0.35
- Título: créditos com nome completo (© Yoshihiro Togashi/Shueisha, © Fuji TV/Pierrot); PRESSIONE START em fonte serifada reta como o original; legenda acima do logo (EN: Ghost Files; PT: Relatório do Mundo Espiritual).
- Telas de teclas: rótulos TEC/MP/JUMP(PULO); nomes de rodada e vencedores traduzidos; "Defense UP!" corrigido; cores do orbe de HP.

## ptBR v0.35 / enUS v0.36
- Título: mapa BG3 realocado para o banco $E0 (sem o limite de 1013 B); PRESSIONE START com a mesma altura do original (fonte serifada condensada), créditos completos (Fuji TV/Studio Pierrot) e legenda ptBR "YU YU HAKUSHO - RELATORIO DO MUNDO ESPIRITUAL".

## ptBR v0.36 / enUS v0.37
- PRESSIONE START montado com as letras originais do "PRESS START" (P R E S T A) e I/O/N desenhados no mesmo estilo; tiles e mapa do título realocados (bancos $E2/$E0).

## ptBR v0.37 / enUS v0.38
- Risho: "Mad Door" era erro de romanização de マッドドール (Mud Doll) -> "Mud Doll" / "Boneco de Barro"; "Armadura de Argila".
- Genkai: 光! 浄!! 裁!!! (Kōjōsai) agora fiel aos três gritos: "Light! Purify! Judge!!!" / "Luz! Purifica! Julga!!!".

## ptBR v0.38 / enUS v0.39
- Telas de som/teclas: letras com contorno escuro como no original; texto maior (escala automatica) em ESTEREO/MONO/NORMAL/GRAVE/MEDIO/AGUDO.
- Teclas ptBR em duas linhas: DEFESA ALTA / DEFESA BAIXA, SOCO FORTE / SOCO FRACO (FORT/FRAC/BAIX abreviados por falta de espaco); mapeamento forte/fraco corrigido (topo=forte, esquerda=fraco).

## ptBR v0.39
- Rotulo SENHA da tela de senha: 7 px de altura, largura e centro como o PASSWORD original, com sombra vermelha.
- Teclas: primeira linha dos rotulos de duas linhas centralizada.

## ptBR v0.40 / enUS v0.40
- enUS teclas em duas linhas: HIGH/GUARD, LOW/GUARD, HVY^/PUNCH, LGT^/PUNCH (botao da direita agora BLOCK).
- Tela de som: rotulos de tom (NORM/BASS/MID/TREB; NORM/GRAVE/MEDIO/AGUDO) e MODO com a mesma altura de fonte.

## ptBR v0.41 / enUS v0.41
- Teclas: setas viraram triangulos (nao mais cruzes), TEC/MP maiores, margens no rotulo NORM/NORMAL.

## ptBR v0.42 / enUS v0.42
- Tela de som: rotulos de tom/modo com a mesma altura de fonte e sem estourar a caixa (NORM/BASS/MID/TREB; NORM/GRAV/MED/AGUD; STEREO/MONO).
- ptBR: ordinais 1º 2º 3º 4º nas caixas azuis e nas plaquinhas de ordem; 1ª 2ª 3ª 4ª no cabecalho "Xª luta!" da tela de VS.

## v0.43
- "CAP" agora é CAPTAIN (EN) / CAPITÃO (PT) nas placas de ordem, caixas azuis e cabeçalhos de rodada (fonte 3x5; nas caixas em duas linhas).

## v0.44
- PT: "Espada das Chamas Negras" (nome longo estourava a caixa no golpe do Hiei).

## v0.45
- EN: ordinais 1st/2nd/3rd/4th (placas e caixas azuis); texto centralizado nas caixas (EN e PT), CAPTAIN/CAPITÃO centralizados.

## v0.46
- PT: na tela de ordem o T de time vem antes do nome ("T Zeru"): nomes deslocados 2 colunas e T movido (patch no codigo da tela, tools/patch_tpos.py).

## v0.47
- CAPTAIN/CAPITÃO em UMA linha na caixa azul do capitão (usa as duas metades k7+k6). Gancho no NMI ($00:83C8 -> $FF:8000) troca o tile direito da caixa do 4º para o tile em branco, já que k6 era compartilhado (tools/patch_cap.py).

## v0.48
- Caixas azuis da ordem: texto centralizado nas DUAS metades (1º…4º / 1st…4th e CAPTAIN/CAPITÃO). Bloco extra de 8 sprites (VRAM 0x20-0x3f) + gancho de OAM que detecta a tela só pelos tiles (o Y da caixa do capitão varia entre telas).

## v0.49
- Gancho de OAM agora PROCURA a sequência de tiles das caixas no buffer (o índice de OAM varia: na tela "Ordem definida" não há marcadores O/X, então as caixas começam antes).

## v0.50
- Revertido o bloco extra de sprites (v0.48/0.49 corrompia rostos/telas: a VRAM 0x20-0x3f não é livre). Mantido só o gancho de OAM (caixa do 4º com metade direita em branco) e CAPTAIN/CAPITÃO em linha única; PT: número no sprite esquerdo e º no direito.

## v0.51
- PT: falas longas encurtadas (Risho "Boneco de Barro!!", Genkai "Purifica e Julga!!") — estouravam a caixa (limite ~28 caracteres). Busca do gancho de OAM limitada às 10 primeiras entradas (menos custo no NMI).

## v0.52
- Genkai (Kou Jou Sai) em 3 falas: PT "Luz!" / "Purifica e Julga!!" / "Onda Refletora!!"; EN "Light!" / "Purify and Judge!!" / "Spirit Reflection!!" (3ª fala = nome do golpe, como na revisão do usuário).
- EN: "Rise, Mud Doll!!" (a fala do Risho estourava a caixa). Varredura: nenhuma outra fala de batalha passa de 28 caracteres em PT/EN.

## v0.53
- Intro: "Kurama" passa a ser citado enquanto o retrato dele está na tela (EN/PT); a fala do Koenma ("Gather your spirit energy…") termina de digitar antes do flash branco (digitação automática mais rápida quando o texto traduzido é mais longo que o japonês).
- História (todos os capítulos): páginas que continuam na mesma linha agora têm espaço entre elas (ex.: "two! I'll take care of them!!") e a quebra de linha considera a coluna atual; textos que deixavam uma tela quase vazia (órfã) foram encurtados (Yusuke/Kurama 4.28, Koto 13.1, Chu 17.5, Kurama 20.5, Toguro 32.26, Juri 41.9).
- Encerramento: o til "~" (que aparecia como aspas) foi removido dos textos (Yukina-chan!!, Grr, ...).
- Encerramento CORRIGIDO: o motor salta por endereço fixo (LDA #$CD37 / #$D50C -> STA $0D0E, código em 0xFBFC e 0xFDB7) para o início do CAST e dos créditos na cena 57; com o roteiro realocado esses endereços caíam nas falas do final de derrota. build_story.py agora recalcula os dois imediatos a partir da posição das páginas 12 e 62 da cena 57. Verificado no emulador (EN e PT): CAST, elenco, STAFF e The End.

## ptBR v1.7 / enUS v1.4
- Toguro 100%: pele cinza como no jogo de 1994 (antes castanha). Só o 100% muda; o Toguro normal (80%) mantém as cores. No espelho (2P com o mesmo personagem) o cinza é um pouco mais claro. `tools/patch_toguro.py` (paletas 0xFF400/0xFF420 da ROM).

## ptBR v1.8 / enUS v1.5 (substituem v1.7 / v1.4)
- Toguro 100% (forma transformada, de veias): pele cinza como no 1994 (1P: paleta 0xFFCB9; 2P/espelho: 0xFFCD9, cinza um pouco mais claro). `tools/patch_toguro.py`.
- Correção: a v1.7 / v1.4 tinha pintado de cinza o Toguro normal (80%, paletas 0xFF400/0xFF420) por engano. Nesta versão o Toguro normal volta às cores originais; a v1.7 / v1.4 fica obsoleta.

## ptBR v1.9 / enUS v1.6 (substituem v1.8 / v1.5)
- Toguro 100% com as mesmas cores do 1994: 1P cinza (56b5/39ce/2108) e, quando dois jogadores usam o mesmo personagem, a paleta alternativa bege (4ed9/31f2/150b), como no 1994. Antes o 2P era um cinza mais claro inventado. `tools/patch_toguro.py` (paletas 0xFFCB9 e 0xFFCD9). O Toguro normal não muda.

## 1993 ptBR v1.10
- COM→CPU e 1P/2P→1J/2J (etiquetas, banners do cursor e placas "1J VS CPU"/"1J VS 2J") redesenhados no estilo do original (traço fino, cantos arredondados). enUS inalterado.

## 1993 ptBR v1.11
- J com serifa no topo (como o 1 e o P originais) nas etiquetas, banners e placas; CPU refeito na grade do O do COM original (P com bojo maior, contornos limpos). enUS inalterado.

## 1993 ptBR v1.12
- Etiqueta CPU com as mesmas formas do 1994 (tracos de 1 px, 12 linhas). enUS inalterado.

## 1993 ptBR v1.13
- Tela de teclas: DEFESA completo (antes cortado), ESQUIVA/DEFESA centralizados, DEFESA ALTA/BAIXA e SOCO FORT/FRAC com texto inteiro e alinhado. enUS inalterado.

## 1993 enUS v1.7
- Tela de teclas: DODGE e BLOCK com a mesma fonte e tamanho (o O e o K de BLOCK estavam diferentes). ptBR inalterado.

## 1993 ptBR v1.14 / enUS v1.8
- Tela de teclas: rotulo TEC redesenhado em altura cheia (10 px), no mesmo padrao do MP/PULO. Igual nos dois idiomas.

## 1993 ptBR v1.15 / enUS v1.9
- Tela de SOM: o ponto de "No." voltou e o lixo grafico ao lado sumiu. Causa: o gancho de OAM do capitao (patch_cap) gastava ciclos demais no NMI e a DMA de VRAM perdia os ultimos bytes. O gancho agora usa um pre-teste barato por posicao.

## 1993 ptBR v1.16
- Tela de teclas (2J): rotulos SOCO FORT / SOCO FRAC voltam ao layout da v1.12 (seta antes do texto), a pedido. Mantidos DEFESA/ESQUIVA, TEC e a correcao da tela de som. enUS segue em v1.9.

## 1993 ptBR v2.0 / enUS v2.0
- Paletas alternativas na seleção: L / R alternam paleta 1 / 2 do lutador sob o cursor (retrato com moldura dourada), refletidas na tela VS e na luta. Mesmo lutador com paletas diferentes = luta normal.
- Toguro com 4 opções (normal, alternativo, 100%, 100% alternativo) e transformações liberadas sem código; retrato do Toguro 100% portado do jogo de 1994. A animação de abertura do 100% dispara quando um dos lados escolhe o 100%.
- Torneio escondido (mesmo lutador e mesma paleta contra a CPU): placa da CPU "Torneio" / "Tourney" e ícone "?" do 1994 na célula; a ordem dos adversários segue a lógica do original (testado até o FIN, 19 lutas, igual ao JP).
- Legenda em sprites acima e abaixo do letreiro 熱闘!激闘!! / 首くくり島!!! (ptBR e enUS).
- PRESSIONE START centralizado na tela de título (ptBR).
- Cabeçalho 大会の記録がちがいませんか? traduzido: "Registro errado?" / "Record mismatch?".
- Preview do repositório atualizado com as novidades.

## 1993 ptBR v3.0 / enUS v3.0
- MSU-1 (patch à parte, `..._v3.0_MSU-1.ips`): músicas do CD, incluindo a abertura. Guias em `docs/msu1/` (pt/en, versões original e remix); código em `tools/msu1/`. Sem os `.pcm` toca a música do SNES. O repositório não inclui áudio.
- Modo História: L / R alternam as cores nas 12 telas "Quem luta?" (retrato, VS e luta); a cor volta ao normal ao mudar de lutador.
- Círculo de luz do Rei Gan e de cerca de 40 golpes sem cortes: erro do original, que gravava a troca de buffer em $13F1 em vez de $13F4 (`tools/patch_circulo.py`).
- Cena depois da luta com o Kurama (cena 4): falas em sincronia com as imagens.
- Quebras de linha da História revistas nas duas línguas (`tools/check_story.py`) e aspas soltas corrigidas.
- Testado no Snes9x: História completa automatizada nas duas línguas (19 lutas, nenhuma fala perdida).
