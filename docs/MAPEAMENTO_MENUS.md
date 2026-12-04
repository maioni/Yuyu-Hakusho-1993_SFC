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
