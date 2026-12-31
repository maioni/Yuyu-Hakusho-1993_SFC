# Yū Yū Hakusho (SFC, Namco, 1993) — English & Brazilian Portuguese translation

🇬🇧 English | 🇧🇷 [Português](#português)

![Preview of the translation](docs/preview.png)

## English

Fan translation (English and Brazilian Portuguese) of *Yū Yū Hakusho* (Super Famicom, 22/12/1993). Sister project of [Yuyu-Hakusho-Tokubetsuhen_SFC](https://github.com/maioni/Yuyu-Hakusho-Tokubetsuhen_SFC) (the 1994 game uses the same text engine). Move names are kept consistent between both games.

**Current version: enUS v5.0 / ptBR v5.0.** This repository does **not** contain the ROM. You need your own Japanese ROM (2 MB, headerless, MD5 `7c1b4a78dca0a2cd3acd23b419213601`).

### Patches
- English: `en/patch/YuYuHakusho1993_enUS_v5.0.ips`
- Brazilian Portuguese: `pt/patch/YuYuHakusho1993_ptBR_v5.0.ips`
- With MSU-1 (CD music): same folders, `..._v5.0_MSU-1.ips`. Apply it alone, straight to the Japanese ROM. The audio is **not** included; see `docs/msu1/` for the track table and how to make the `.pcm` files.

Older patches are kept in the same folders.

### How to apply the patch
1. Use your own Japanese ROM: 2 MB (2,097,152 bytes), no header, MD5 `7c1b4a78dca0a2cd3acd23b419213601`. If the file has 2,097,664 bytes, remove the 512-byte header first.
2. Open Floating IPS or Lunar IPS, choose **one** `.ips` and then the ROM. Always patch the clean Japanese ROM, never an already translated one.
3. **Do not expand the ROM yourself.** The patch already carries the expansion: it takes the 2 MB ROM to 4 MB on its own. If you did expand it to 4 MB before, the patch still works.
4. Check the result: 4,194,304 bytes and one of these MD5 (v5.0):

| Patch | MD5 of the patched ROM |
|---|---|
| PT-BR | `91ac130c142412623d178df6f13740c4` |
| PT-BR MSU-1 | `49a2a9662cce22d497ed32d2596732f3` |
| EN-US | `5bc3bbd9974bf05d0ad474013e964c88` |
| EN-US MSU-1 | `1a392ad1fa2881b07e1cf7ed84cbb7ce` |

- **Still 2 MB, black screen or freeze?** The program did not expand the file. Patch again with Floating IPS or Lunar IPS.
- **Emulator that patches by itself (`.ips` next to the ROM)?** If it fails, make the patched file first and open that one.

### Highlights of the latest versions
- **v5.0 — energy balls:** yellow-shirt Yusuke's Rei Gan used to vanish halfway and come back as scrambled blocks; it now crosses the whole screen. Jin's wind blade also flies across the whole scene.
- **v5.0 — faster scenes:** 33% fewer lost frames across all moves, and no more cut pictures at the start of moves such as Kurama's ↓+B.
- **v5.0 — last Japanese screens:** Game Over is translated; in Portuguese the hidden tournament ends with "Parabéns!!" and "FIM".
- **v5.0 — MSU-1:** the hidden tournament credits can have their own music (optional track 34).
- **MSU-1 Anime set:** songs from the anime soundtrack for every scene, together with the improved voices, with the same v5.0 MSU-1 patch. Track list and the script that makes the `.pcm` files from your own CDs: [`README_MSU-1_1993_Anime.txt`](docs/msu1/README_MSU-1_1993_Anime.txt).
- **v4.7 — sound test:** with the MSU-1 patch, VOICE in the sound options now plays the improved voices, as in fights. The standard patch is the same as v4.6.
- **v4.6 — scrambled bodies:** in more than 30 move scenes of the Japanese game, a fighter's body shows up scrambled for one frame (e.g. Genkai's ↓+A, Suzaku's flute, Kuwabara's sword). The body now appears once its graphics are complete.
- **HD mode (optional):** smoothing filters for Snes9x and RetroArch on Windows, Linux and Mac, with a step-by-step guide in [`hd/`](hd/README.md).
- **v4.5 — scene changes:** no more blue block for one frame in younger Toguro's ↓+X (MSU-1 patch). The same fix brings back the background that vanished for one frame in moves such as Genkai's ↓+A.
- **v4.4 — Spirit Gun ball:** in the Japanese game the energy ball left the screen halfway through its flight and the camera kept panning over an empty crowd. It now stays visible until the scene changes, for Yusuke, Genkai and Chu.
- **v4.4 — text fixes:** more than 70 Japanese readings above the battle text were corrected or properly spaced (e.g. Kuesutaa Main, Shura Reppuuzan, Hissatsu). Two Suzuki lines were wrong: "I make legends!!" and "Clown's Illusion!".
- **v4.3 — new voices (MSU-1 patch):** all 119 fighter voices now play in better quality along with the MSU-1 music: 24 are the CD recording, 27 come from the better samples of the 1994 game and 68 are the cartridge samples with a light adjustment. They come in the `.msu` file, not in the patch; with an empty `.msu` the original voices play.
- **v4.3 — R forward, L back:** on character select, R goes to the next version of the fighter (outfit, color, form) and L goes back to the previous one. Both used to go forward only.
- **v4.2 — named bars:** every battle bar now has its name next to it: LIFE, GUTS (how strong the next action is), TECHNIQUE and ENERGY.
- **v4.1 — clean battle bar:** the HP / TEC / MP letters no longer get colored squares behind them during some moves.
- **v4.0 — four Yusuke outfits:** on character select (one-on-one), L / R on Yusuke cycles through green uniform, red uniform, yellow shirt and blue shirt. A cyan frame marks the shirt. No password needed.
- **v3.4 — text fix (Portuguese):** the team battle header now reads "Ordem de luta: CPU", matching the CPU label on screen. The English game is identical to v3.3.
- **v3.3 — Free Battle fix:** from v2.0 to v3.2, using XXXXXXXX, BABABABA or YABAYABA without holding L + R on controller 2 froze the game after character select. All three work now. What every password does: `docs/PASSWORDS_E_CHEATS.md`.
- **v3.2 — passwords:** L / R on the password screens fills in the previous / next password (11 Story stages, 3 Free Battle codes). Also fixes a bug from v2.0 to v3.1 that made every Story password start the game from the beginning.
- **v3.1 — graphic fixes:** scene changes during moves no longer flash a frame of scrambled background (e.g. Kuwabara ↓+B and ↑+Y). This was a bug in the original Japanese game.
- **v3.0 — MSU-1:** optional patch that plays the CD music (original or remix set). A missing track falls back to the SNES music.
- **v3.0 — alternate colors in Story mode:** L / R also works on every "Who will fight?" screen; the color shows on the portrait, VS screen and fight.
- **v3.0 — light circle fixed:** the growing circle of the Rei Gan and about 40 other moves no longer tears. This was a bug in the original Japanese game.
- **v3.0 — Story text:** lines stay in sync with the scene after the Kurama fight; no word or punctuation is split between lines; stray quotes fixed.
- **v2.0 — alternate palettes:** on character select, L / R on the cursor switches the fighter between palette 1 and 2 (gold frame on the portrait); the choice shows on the VS screen and in the fight. Same fighter with different palettes is a normal match.
- **v2.0 — Toguro 100% and transformations without the secret code:** Toguro has four options on select (normal, alternate, 100%, 100% alternate), with the 1994 portrait for the 100% form.
- **v2.0 — hidden tournament mode:** picking the same fighter (same palette) against the CPU starts the hidden tournament of the original; the CPU plate reads "Torneio"/"Tourney" and the cell gets the 1994 "?" icon. Opponent order follows the original logic.
- **v2.0 — subtitles** for the red Kubikukuri Island sign, centered PRESSIONE START (ptBR) and the last untranslated header ("Registro errado?" / "Record mismatch?") translated.
- **Toguro 100% recolored (ptBR v1.9+ / enUS v1.9):** the transformed, veined form now has the gray skin of the 1994 game (instead of the reddish JP palette); with two players on the same character, player 2 gets the beige alternate palette, as in 1994. Only the 100% form changes — the normal (80%) Toguro keeps its original colors. See the before/after tiles in the preview.
- **1J / 2J / CPU tags (ptBR v1.10–v1.12):** the J has a serif top bar like the original "1" and "P"; the CPU tag uses the same letter shapes as the 1994 game. Applies to tags, cursor banners and the "1J VS CPU / 1J VS 2J" plates. enUS keeps the original 1P / 2P / COM.
- Title screen credit line "PT-BR MAIONI-2026" / "EN-US MAIONI-2026", centered copyright lines (v1.3–v1.6).

### Guide
Move list, secret forms, passwords and a feature guide for the 1993 and 1994 games, in PDF: [English](docs/guide/Guide_YuYuHakusho_1993_1994_enUS.pdf) · [Português](docs/guide/Guia_YuYuHakusho_1993_1994_ptBR.pdf).

### Battle bars
| Bar | English | Portuguese | What it is |
|---|---|---|---|
| Yellow / red (top) | LIFE | VIDA | 体力: at zero you lose the fight |
| Red (middle) | GUTS | GARRA | 闘気 (*tōki*, fighting spirit): hold a direction to fill it; the fuller it is, the better the action works |
| Blue | TECHNIQUE | TÉCNICA | 技: spent by ↑ + button moves. The button labels and the round items call it TEC |
| Yellow | ENERGY | ENERGIA | 霊: spent by ↓ + button spirit attacks. The button labels and the round items call it MP |

### What is translated
Battle text (speech and move names), Story mode script, menus, headers, HUD labels, title/intro screens, ending credits, password screen labels. Details per version in `docs/RELEASE_NOTES.md`.

### Building
`sh tools/build_all.sh <jp_rom.sfc> <out_dir>` produces `enUS.sfc` and `ptBR.sfc` (Python 3, Pillow). Text lives in `en/battle_en.tsv`, `pt/battle_pt.tsv` and `story/`. Analysis notes are in `docs/`.

## Português

Tradução de fãs (inglês e português do Brasil) de *Yū Yū Hakusho* (Super Famicom, 22/12/1993). Projeto irmão do [Yuyu-Hakusho-Tokubetsuhen_SFC](https://github.com/maioni/Yuyu-Hakusho-Tokubetsuhen_SFC) (o jogo de 1994 usa o mesmo motor de texto). Os nomes dos golpes são os mesmos nos dois jogos.

**Versão atual: enUS v5.0 / ptBR v5.0.** O repositório **não** contém a ROM. Use a sua ROM japonesa (2 MB, sem header, MD5 `7c1b4a78dca0a2cd3acd23b419213601`).

### Patches
- Inglês: `en/patch/YuYuHakusho1993_enUS_v5.0.ips`
- Português do Brasil: `pt/patch/YuYuHakusho1993_ptBR_v5.0.ips`
- Com MSU-1 (música do CD): mesmas pastas, `..._v5.0_MSU-1.ips`. Aplique só ele, direto na ROM japonesa. O áudio **não** está incluído; veja em `docs/msu1/` a tabela de faixas e como gerar os `.pcm`.

Patches antigos ficam nas mesmas pastas.

### Como aplicar o patch
1. Use a sua ROM japonesa: 2 MB (2.097.152 bytes), sem cabeçalho, MD5 `7c1b4a78dca0a2cd3acd23b419213601`. Se o arquivo tiver 2.097.664 bytes, retire antes o cabeçalho de 512 bytes.
2. Abra o Floating IPS ou o Lunar IPS, escolha **um** `.ips` e depois a ROM. Aplique sempre na ROM japonesa limpa, nunca em uma já traduzida.
3. **Não expanda a ROM por conta própria.** O patch já traz a expansão: leva a ROM de 2 MB para 4 MB sozinho. Se você já a expandiu para 4 MB, o patch também funciona.
4. Confira o resultado: 4.194.304 bytes e um destes MD5 (v5.0):

| Patch | MD5 da ROM com o patch |
|---|---|
| PT-BR | `91ac130c142412623d178df6f13740c4` |
| PT-BR MSU-1 | `49a2a9662cce22d497ed32d2596732f3` |
| EN-US | `5bc3bbd9974bf05d0ad474013e964c88` |
| EN-US MSU-1 | `1a392ad1fa2881b07e1cf7ed84cbb7ce` |

- **Continua com 2 MB, tela preta ou trava?** O programa não expandiu o arquivo. Aplique de novo com o Floating IPS ou o Lunar IPS.
- **Emulador que aplica sozinho (`.ips` ao lado da ROM)?** Se falhar, gere antes o arquivo já com o patch e abra esse.

### Destaques das últimas versões
- **v5.0 — bolas de energia:** o Rei Gan do Yusuke de amarelo sumia no meio e voltava em blocos embaralhados; agora cruza a tela inteira. A lâmina de vento do Jin também atravessa a cena toda.
- **v5.0 — cenas mais rápidas:** 33% menos quadros perdidos no total dos golpes, e sem imagens cortadas no começo de golpes como o ↓+B do Kurama.
- **v5.0 — últimas telas em japonês:** o Game Over foi traduzido; em português, o torneio secreto termina com "Parabéns!!" e "FIM".
- **v5.0 — MSU-1:** os créditos do torneio secreto podem ter música própria (faixa 34, opcional).
- **Conjunto MSU-1 Anime:** músicas da trilha do anime em todas as cenas, junto com as vozes melhoradas, com o mesmo patch MSU-1 da v5.0. Lista das faixas e o script que gera os `.pcm` a partir dos seus CDs: [`LEIA-ME_MSU-1_1993_Anime.txt`](docs/msu1/LEIA-ME_MSU-1_1993_Anime.txt).
- **v4.7 — teste de som:** com o patch MSU-1, VOZ nas opções de som agora toca as vozes melhoradas, como na luta. O patch normal é igual ao da v4.6.
- **v4.6 — corpos embaralhados:** em mais de 30 cenas de golpes do jogo japonês, o corpo do lutador aparece embaralhado por um quadro (ex.: ↓+A da Genkai, flauta do Suzaku, espada do Kuwabara). Agora o corpo só aparece com os desenhos completos.
- **Modo HD (opcional):** filtros de suavização para Snes9x e RetroArch no Windows, Linux e Mac, com passo a passo em [`hd/`](hd/README.md).
- **v4.5 — trocas de cena:** sem o bloco azul de um quadro no ↓+X do Toguro mais novo (patch MSU-1). O mesmo conserto traz de volta o fundo que sumia por um quadro em golpes como o ↓+A da Genkai.
- **v4.4 — bola do Rei Gan:** no jogo japonês, a bola de energia saía da tela no meio do voo e a câmera seguia pela arquibancada vazia. Agora ela aparece até a troca de cena, com Yusuke, Genkai e Chu.
- **v4.4 — correções de texto:** mais de 70 leituras japonesas sobre os textos da luta foram corrigidas ou separadas direito (ex.: Kuesutaa Main, Shura Reppuuzan, Hissatsu). Duas falas do Suzuki estavam erradas: "Eu crio lendas!!" e "Ilusão de Palhaço!". "Bomb" e "Mine" agora são "Bomba" e "Mina".
- **v4.3 — vozes novas (patch MSU-1):** as 119 vozes dos lutadores tocam agora com mais qualidade, junto com a música do MSU-1: 24 são a gravação do CD, 27 vêm das amostras melhores do jogo de 1994 e 68 são as do cartucho com um ajuste leve. As vozes vêm no arquivo `.msu`, não no patch; com o `.msu` vazio, tocam as originais.
- **v4.3 — R avança, L volta:** na seleção, R vai para a próxima versão do lutador (roupa, cor, forma) e L volta para a anterior. Antes os dois só avançavam.
- **v4.2 — barras com nome:** cada barra da luta tem agora o nome ao lado: VIDA, GARRA (a força do próximo golpe), TÉCNICA e ENERGIA.
- **v4.1 — barra de batalha limpa:** as letras HP / TEC / MP já não ficam com quadrados coloridos atrás durante alguns golpes.
- **v4.0 — quatro roupas do Yusuke:** na seleção (um contra um), L / R sobre o Yusuke passa por uniforme verde, uniforme vermelho, camiseta amarela e camiseta azul. A moldura ciano marca a camiseta. Não precisa de senha.
- **v3.4 — correção de texto (português):** o cabeçalho do combate em equipe agora diz "Ordem de luta: CPU", igual à etiqueta da tela. O jogo em inglês é idêntico ao da v3.3.
- **v3.3 — correção no Combate Livre:** da v2.0 à v3.2, usar XXXXXXXX, BABABABA ou YABAYABA sem segurar L + R no controle 2 travava o jogo depois da escolha dos lutadores. As três funcionam agora. O que cada senha faz: `docs/PASSWORDS_E_CHEATS.md`.
- **v3.2 — senhas:** L / R nas telas de senha preenche a senha anterior / seguinte (11 fases da História, 3 códigos do Combate Livre). Também corrige um erro da v2.0 à v3.1 que fazia toda senha da História começar o jogo do zero.
- **v3.1 — correções gráficas:** a troca de cena dos golpes não pisca mais um quadro de fundo embaralhado (ex.: Kuwabara ↓+B e ↑+Y). Era um erro do jogo japonês original.
- **v3.0 — MSU-1:** patch opcional que toca a música do CD (conjunto original ou remix). Faixa em falta volta à música do SNES.
- **v3.0 — cores alternativas no modo História:** L / R também funcionam em todas as telas "Quem luta?"; a cor aparece no retrato, no VS e na luta.
- **v3.0 — círculo de luz corrigido:** o círculo que cresce no Rei Gan e em cerca de 40 golpes não sai mais cortado. Era um erro do jogo japonês original.
- **v3.0 — textos da História:** falas em sincronia com a cena depois da luta com o Kurama; nenhuma palavra ou pontuação partida entre linhas; aspas soltas corrigidas.
- **v2.0 — paletas alternativas:** na seleção, L / R sobre o cursor alternam o lutador entre a paleta 1 e a 2 (moldura dourada no retrato); a escolha aparece na tela VS e na luta. Mesmo lutador com paletas diferentes é uma luta normal.
- **v2.0 — Toguro 100% e transformações sem o código secreto:** o Toguro tem quatro opções na seleção (normal, alternativo, 100%, 100% alternativo), com o retrato do 100% vindo do jogo de 1994.
- **v2.0 — modo torneio escondido:** escolher o mesmo lutador (mesma paleta) contra a CPU inicia o torneio escondido do original; a placa da CPU mostra "Torneio"/"Tourney" e a célula recebe o ícone "?" do 1994. A ordem dos adversários segue a lógica original.
- **v2.0 — legendas** do letreiro vermelho da Ilha Kubikukuri, PRESSIONE START centralizado (ptBR) e o último cabeçalho sem tradução ("Registro errado?" / "Record mismatch?") traduzido.
- **Toguro 100% recolorido (ptBR v1.9+ / enUS v1.9):** a forma transformada, de veias, agora tem a pele cinza do jogo de 1994 (antes a paleta avermelhada do original japonês); com dois jogadores no mesmo personagem, o jogador 2 recebe a paleta alternativa bege, como em 1994. Só o 100% muda — o Toguro normal (80%) mantém as cores originais. Veja os quadros antes/depois na imagem de preview.
- **Etiquetas 1J / 2J / CPU (ptBR v1.10–v1.12):** o J tem a barra de cima com serifa como o "1" e o "P" originais; a etiqueta CPU usa as mesmas formas de letra do jogo de 1994. Vale para etiquetas, banners do cursor e placas "1J VS CPU / 1J VS 2J". O enUS mantém 1P / 2P / COM originais.
- Crédito "PT-BR MAIONI-2026" / "EN-US MAIONI-2026" na tela de título e linhas de copyright centralizadas (v1.3–v1.6).

### Barras da luta
| Barra | Português | Inglês | O que é |
|---|---|---|---|
| Amarela / vermelha (topo) | VIDA | LIFE | 体力: ao chegar a zero, perde a luta |
| Vermelha (meio) | GARRA | GUTS | 闘気 (*tōki*, espírito de luta): enche enquanto se segura uma direção; quanto mais cheia, melhor sai a ação |
| Azul | TÉCNICA | TECHNIQUE | 技: gasta nos golpes de ↑ + botão. Nos botões e nos itens redondos aparece como TEC |
| Amarela | ENERGIA | ENERGY | 霊: gasta nos ataques espirituais de ↓ + botão. Nos botões e nos itens redondos aparece como MP |

### O que está traduzido
Textos de batalha (falas e golpes), roteiro do modo História, menus, cabeçalhos, rótulos do HUD, telas de título/abertura, créditos do encerramento e rótulos da tela de senha. Detalhes por versão em `docs/RELEASE_NOTES.md`.

### Compilar
`sh tools/build_all.sh <rom_jp.sfc> <pasta_saida>` gera `enUS.sfc` e `ptBR.sfc` (Python 3, Pillow). Os textos ficam em `en/battle_en.tsv`, `pt/battle_pt.tsv` e `story/`. Notas de análise em `docs/`.
