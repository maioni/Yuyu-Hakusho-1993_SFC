# Mapeamento dos menus (Yu Yu Hakusho 1993 SFC)

Status: em andamento. Textos dos menus ainda não localizados na ROM. Este arquivo guarda o que já foi testado, para não repetir o trabalho em outros idiomas.

## Telas a traduzir
Capturas em `docs` (lote `telas.zip`, 71 telas, 171 a 241). Lista de traduções EN/PT-BR em `menu/menu_tr.tsv`.
- 171-173: logos (Namco, projeto, título). Manter originais.
- 174-177: modo de jogo, início, senha, configurações.
- 178-182: configuração de teclas.
- 183-192: configuração de som (modo, qualidade, BGM, voz, efeitos).
- 193-241: seleção de luta (1v1, equipe, ordem, resultados).

## Resultados dos testes
- Mapa de kana (código hex → caractere): `data/kana93.json`, mesmo conjunto usado no texto de batalha.
- Busca por "ストーリー" (ス ト リ = 7d 84 98) na ROM japonesa de 2 MB: nenhuma ocorrência. Hipótese: rótulos grandes são imagens, não texto.
- "どの" (66 39): uma ocorrência em 0x1243df, dentro de dados que não parecem ser menu. Não confirmado.
- "プレイ" (be 99): quatro ocorrências (0x21926, 0x21a1e, 0x5a592, 0xe44eb), ao redor de tabelas de efeitos. Não confirmado.
- Dumps de memória (ambiente de emulador): WRAM (tipo 2) tem muitos blocos mudando entre título e modo (153 de 256 bytes). VRAM (tipo 3) tem 945 de 1024 blocos de 64 bytes diferentes. Ambas as comparações são ruidosas, então não isolam o texto.

- Os trechos de ROM em 0x1243d3, 0x2191a e 0x5a586 (12 bytes cada) não aparecem na WRAM nem na VRAM da tela de modo: esses blocos não são copiados em claro para a tela de menu. Descartar como texto do menu, salvo se estiverem comprimidos.

## Próximos passos
1. Rastrear, no emulador, a rotina que lê 0x1243df ou a que preenche a VRAM na tela de modo.
2. Confirmar se o texto do menu é tile de texto (códigos) ou bitmap.
3. Se for texto, registrar a tabela e os endereços aqui, e atualizar `menu/menu_tr.tsv` com as chaves dos endereços.

## Ferramentas
- `/tmp/emu/emu.py`: emulador libretro snes9x com `mem(i)` (1 = RTC, 2 = WRAM, 3 = VRAM), `press`, `shot`.
- `tools/build_all.sh`: gera as ROMs de batalha e história (EN e PT-BR).

## Método que funcionou para o HUD (aplicar aos menus)
1. Chegar à tela no emulador e despejar a VRAM.
2. Descomprimir todos os blocos LZ da ROM (tools/lzp.py, varredura de todos os offsets) e comparar tiles de 32 bytes com a VRAM: o bloco com mais acertos é a fonte (ex.: HUD = $8E:8000, orbes = $8F:D8C4).
3. A chamada de carga mostra o destino: `f4 BB BB ab ab a2 LL HH a0 DD DD 22 dc a5 80` = banco, endereço de origem, endereço de VRAM.
4. Editar os tiles, recomprimir (lzp.enc) e gravar em espaço livre do banco $80 ($80:EA20-$80:FFC0); bancos $C0+ não funcionam como origem desse descompressor.
Os menus (telas 174-241) ainda não foram mapeados com este método.

## Telas iniciais (Namco / Presented By / título) — em andamento
- Textos já são imagens em inglês ("Produced by NAMCO LTD. 1993", "Presented By / YŪ YŪ HAKUSHO / PROJECT"); título 幽遊白書 + PRESS START + © em japonês.
- Rotina de carga em 0x4DA0-0x4E00 (4 chamadas A5DC): $8F:EB91→VRAM $6000 (mapa, 2048 B, arquivo 0x7EB91), $8F:95E5→$0000 (tiles, 8992 B, 0x795E5), $8F:EFC6→$7000 (mapa, 2048 B, 0x7EFC6), $8F:CE44→$2000 (tiles, 4896 B, 0x7CE44).
- Mapas: ids de tile quase todos pares (provável 4bpp/8bpp ou modo 3); o formato dos tiles (bpp, ordem) ainda não foi decifrado; renderizar como 2bpp/4bpp/8bpp simples não reproduz as telas.
- Plano ptBR (como no Tokubetsu-hen): "Produzido por", "Apresentando o ... PROJETO"; enUS mantém.

### Telas iniciais: formato decifrado
- BG em modo 16x16, 2bpp; cada entrada do mapa (32x32) aponta o tile-id do canto sup. esquerdo de um bloco 2x2 (id, id+1, id+16, id+17), folha de 16 tiles de largura. M1 usa A, M2 usa B. O gradiente do texto "Produced by" e funcao da linha (indices por linha).
- tools/patch_intro.py redesenha o texto (glifos reaproveitados; p, z, i, a, o, A desenhados) e grava os tiles novos num bloco extra carregado apos o bloco B por um stub em espaco livre (JSL A5DC encadeado); mapas realocados.

## Tela de modo de jogo (どのモードでプレイしますか？) — mapeada
- Fundo = BG 4bpp, tiles em VRAM byte $8000 (bloco $8D:8000, arquivo 0x68000), mapa em VRAM byte $B000 (32x32). Barra do titulo "どのモード…" = mapa em $B800 (so o texto da barra; BG).
- Os botoes sao SPRITES 16x16 (nomes em byte $4000 de VRAM, folha de 16 tiles de largura): botao ストーリー = bloco 0x74fb1 (3968 B, 124 tiles; faixa do rotulo = linhas de tile 6-7, sprites 0x60..0x6a), botao フリー対戦 = bloco 0x78b0b (vram +0x1000 → sprites 0x80..0xeb; rotulo = sprites 0xe0..0xea). Placas de OPTION / 1P vs COM em blocos 0x75b33 e 0x75488 (a confirmar).
- Plano: redesenhar a faixa do rotulo (96x16 px) com fonte pixel (como no Tokubetsu-hen): ストーリー -> HISTORIA/História, フリー対戦 -> COMBATE LIVRE (EN: STORY / FREE BATTLE), OPTION -> OPÇÕES; barra do titulo -> "Qual modo deseja jogar?" (EN: "Which mode do you want to play?"). Localizar as chamadas A5DC desses blocos (padrao f4 bb bb ab ab a2 lo hi a0 vram 22 dc a5 80) antes de gravar.

### Textos da barra do topo / narrador (em investigacao)
- Os textos do topo (どのモードで…, どこから始めますか？, 大会の記録を入力してください！, さあ！今スタートボタンが押されました！) mudam entre telas e o buffer WRAM 0x15000-0x15BBE (~3 KB, tiles) e diferente entre elas: sao desenhados dinamicamente (texto), nao imagens fixas.
- Busca direta na ROM (codigos de kana da historia; katakana deduzido por ordem: タ=80, ボ=bb, ド=b6...) nao achou as strings: estao em outra codificacao ou comprimidas. Proximo passo: rastrear a rotina que preenche 0x7E:5000 (WRAM $15000) e localizar o ponteiro da string.

### Telas de referencia (capturas do usuario, ptBR v0.16)
docs/reference-art/: menu_config_escolha.png (設定を変えられます。 / キーコンフィグ / サウンド設定), menu_key_config.png (キーの配置を変更できます。 1P/2P, 戻す), menu_sound_config_1.png e _2.png (サウンド設定: モード ステレオ/モノラル, 音質 ノーマル/低音/中音/高音, BGM, ボイス, 終了 etc.). Alem das telas de modo/inicio/senha ja mapeadas.

### Placas dos menus (sprites) — feito para ストーリー / フリー対戦
- Tabela de blocos de sprites em arquivo 0x5A260 (8 B/entrada: dest VRAM(2) paleta(3) gfx(3)): 0 Story, 1 Free, 2 botoes ABXY/START, 3-7 outras placas, 8 OPTION, 9 NEW GAME/PASSWORD, 10 キーコンフィグ, 11 サウンド設定 (blocos 0x74fb1, 0x78b0b, 0x7384a, 0x74404, 0x771ee, 0x75b33, 0x72028, 0x7d3c5, 0x6f545, 0x7a9df, 0x79ff3).
- tools/patch_menus.py: mapeia os sprites da OAM (16x16, folha 16 tiles de largura) para a faixa do rotulo (borda branca + fundo + texto cor 2 com contorno cor 1), limpa o texto e desenha com tools/bigfont2.py; escolhe a maior largura de letra que ainda comprime no tamanho original do bloco (gravacao no mesmo lugar).
- Pendentes: placas 3-7, 8 (OPTION -> OPÇÕES), 9, 10, 11, rotulos pequenos do menu de som/teclas.

## Situação (04/12/2026)
- Placas (sprites 16x16, tabela 0x5A260): 0 STORY, 1 FREE BATTLE, 2 senha (START/letras), 3 TAIMAN, 4 TEAM, 5/6/7 "1P VS COM/2P" (já em inglês), 8 OPTION, 9 NEW GAME/PASSWORD, 10 KEY CONFIG, 11 SOUND — todas tratadas por tools/patch_menus.py (+ patch_pwlabel.py para o rótulo PASSWORD da tela de senha, bloco 0xC28EF).
- Armadilha corrigida: tamanho real de um bloco LZ = lzp.size(); nunca usar len(enc(dec(...))) (ultrapassava o fim e corrompia o bloco vizinho).
- Textos do topo, nomes dos personagens, rótulos pequenos das telas de som/teclas (モード, 音質, ステレオ...) são renderizados em tempo de execução: tiles 2bpp (1 plano) em VRAM ~$C000, glifos 8x16; a fonte NÃO está em ROM em formato bruto nem em bloco LZ comum (testado 1bpp/2bpp, stride 1/2, bit-reverso, transposto, e varredura LZ de toda a ROM). Rotina/fonte ainda não localizadas.
- Tela de título (©, PRESS START): não está em blocos das chamadas A5DC nem na tabela 0x5A260; bloco 0x90000 só casa 19/177 tiles (não é o título).
- Limite de linha das frases de batalha: 28 colunas incluindo nome, {L} e {R}.
