# Yū Yū Hakusho (SFC, Namco, 12/12/1993) — análise inicial

ROM: YuYuHakusho_1993_JP.sfc (2 MB, sem header, LoROM FastROM, título interno "YUUYUU HAKUSHO")
MD5 7c1b4a78dca0a2cd3acd23b419213601 | SHA1 629090e5f085848548dd085de79952249e1fcaec

## Achados
- Mesmo formato do Tokubetsu-hen (1994): 2 MB, LoROM ($30), reset em $80:8000.
- Descompressor LZ idêntico: Tokubetsu-hen $80:9ECA  ==  1993 $80:A5DC (arquivo 0x25DC). lzp.py serve para extrair/recomprimir.
- ~2 mil blocos de 24 bytes do código do Tokubetsu-hen (bancos $80-$8F) aparecem idênticos em 1993 (mínimo; endereços absolutos relocados não entram na contagem).

## A descobrir
- tabela/ponteiros de texto, codificação, fonte (modo História, menus, batalha)
- dados de personagens e golpes; sistema de senhas; cenas do modo História

## Resultado da 2ª etapa — acesso aos gráficos (confirmado)
- Convenção de chamada do descompressor idêntica à do Tokubetsu-hen:
  PEA bb,bb / PLB / PLB / LDX #origem / LDY #destino_vram / JSL $80:A5DC
- 78 chamadas encontradas (assets.py) → 57 recursos únicos, todos descomprimem limpos (extraido/*.bin, nome = offset no arquivo).
- Identificados pela folha de contato (_folha_de_contato.png): fonte de kana/romaji 8x8 (07B28B), fonte kanji (06CE87, 07BA39),
  placas "1P / 2P / COM / チーム戦" (078000), botões ABXYLSTR + START (07384A), retratos/arte dos personagens (0C28EF…1B57A4),
  cenários (188000, 1899AA, 19105B…).
- Pendente: tabela de texto/ponteiros e codificação; tilemaps; dados de personagens; modo História.

## Etapa 3 — texto localizado
- Tabela de ponteiros de 16 bits em $87:CDDB (arq 0x3CDDB): 291 strings (arq 0x3D021–0x3F31D), palavras de 16 bits terminadas em FFFF.
  Mesma estrutura do texto de batalha do Tokubetsu-hen (lá: $83:D544). Dump em texto_batalha_hex.txt.
- 000A inicia a fala, 000B/FFFF terminam; códigos 1xxx/2xxx em pares parecem furigana/kanji.
- A fonte é um dicionário de glifos 8x8 (2bpp, 06CE87 etc.); é preciso montar a tabela código→caractere (ficheiro .tbl).
  Caminho: OCR/comparação dos glifos 8x8 com uma fonte japonesa (Noto CJK está disponível) e conferir com o texto do Tokubetsu-hen.
- Ferramentas: dis.py (desmontador 65816), ptrscan.py (acha tabelas de ponteiros de texto).

## Etapa 4 - tentativa de tabela da fonte (06CE87)
- 06CE87 = 491 tiles 8x8 de 1 bit (so plano 0 usado). Template matching contra Noto CJK (kana + JIS nivel 1) NAO funciona:
  os tiles sao FRAGMENTOS de glifos 16x16 (metades/quartos de kanji reutilizados), nao caracteres inteiros.
- Os pares 1xxx/2xxx nas strings de $87:CDDB provavelmente indicam como montar um glifo a partir dos fragmentos.
- Proximo passo: capturar telas de texto no emulador (snes9x), ler o japones visualmente e associar codigo->caractere;
  ou descompilar a rotina de desenho de texto (VRAM upload) para ver como os pares sao compostos.

## Etapa 5 - screenshots enviadas pelo usuario (160 imagens, 1993_hakusho_japones.zip)
Conteudo identificado (leitura visual):
- Abertura: Namco / Yu Yu Hakusho Project, narracao do Yusuke e do Koenma (espada Koma-ken e espelho Ankoku-kyo), apresentacao Hiei e Kurama.
- Menus: Story / Free battle (フリー対戦) / Option; Option = Key config + Sound settings (modo stereo/mono, qualidade, BGM No.00, voz No.00-65 com nomes).
- Batalha: caixa de texto com falas e golpes + furigana (ex: 桑原「霊剣!!」, 鈴駒「魔妖妖ォ-!!」).
- Free battle: formatos Tai-man (1v1 / 1P vs COM / 1P vs 2P) e Team battle; grade 3x6 = 18 lutadores:
  幽助, 桑原, 蔵馬, 飛影, 幻海, 朱雀, 鈴駒, 酎, 凍矢, 陣, 史将, 死々若丸, 鈴木, 鴉, 武威, 戸愚呂兄, 戸愚呂弟, 是流.
- Story: dialogos (左京, 雪菜, 蛍子, 桑原, 蔵馬, 幽助), tela de senha (大会の記録を入力してください!).
- Creditos completos (dubladores e staff) e tela final おわり.
Uso: referencia visual para montar a tabela codigo->caractere (comparar strings de $87:CDDB com cada tela).

## Etapa 6 - motor de texto e decodificação por alinhamento com o Tokubetsu-hen (dez/2026)
- Rotina de desenho do texto de batalha: 1993 $81:E187 (TH $82:D97B); mesma estrutura, endereços de fonte diferentes.
  Palavras do texto: <$1000 = coluna de glifo 8x16 (16 B, 1bpp) em WRAM $7E:A000+cod*16 (TH: $9000);
  $1000-$1FFF = kanji 16x16 (32 B) em $7E:B000+idx*32 (TH: $A000); >=$2000 = furigana (16 B) em $7F:E000+idx*16 (TH: $E800).
  Saída vai por DMA $2118 (só plano 0 = 1bpp). As tabelas em WRAM são montadas na carga da cena (vazias na tela de senha, preenchidas ao entrar no modo História).
- Ordem na string: <20xx = código do furigana> seguido de <10yy = kanji>. 20xx igual nos dois jogos; 10yy diferente.
- Método (tools: th_map.py, align.py, sheet93.py): extrair as 279 strings de batalha do TH (ROM + comentário japonês do battle_text.txt do stoneboat), montar kana código->caractere (125 códigos, idênticos nos dois jogos) e kanji 10yy->caractere do TH;
  alinhar cada string de 1993 com a do TH de mesma estrutura (esqueleto kana/20xx): 138 de 291 casam exatamente -> mapeia 136 códigos 10yy do 1993 (13 ambíguos).
- Resultado: s93_decoded.txt (texto japonês legível das 291 strings, com [kXX] onde o kanji ainda não foi identificado) e s93_translation.csv (rascunho EN/PT reaproveitando as traduções do TH por casamento: 164 de 291 strings).
- Atenção: as traduções do TH contêm códigos de furigana <$xx><$20> ligados à tabela de furigana do TH; não valem para o 1993, precisam ser regeradas.
- Pendente para inserir: portar o motor VWF (main-vwf.asm do TH) para $81:E187, expandir a ROM (hoje 2 MB), gerar furigana/fonte latina, tratar os kanji restantes (ex.: 力 = k BF) pelas imagens dos glifos (B000) ou pelo texto dos modos História/menus (outras tabelas).

## Etapa 7 - kanji resolvidos por leitura do furigana e contexto (dez/2026)
- O código de furigana 20xx identifica a leitura; cruzando com a lista de kanji do TH para o mesmo 20xx e com o sentido da frase, resolvemos 22 códigos (data/k93_manual.json, chave "confident"):
  力 回 復 高 命 中 率 跳 躍 動 技 封 全 大 車 輪 犬 散 歩 眼 筋 肉. Strings com kanji desconhecido: 120 -> 98.
- Prováveis (conferir nas capturas): 0B=華, DD=禁, DE=止, 00=入, 24=黒.
- OCR (tesseract jpn) nas capturas de 256x224 não funcionou (fonte de 16 px, muito ruído); o caminho é leitura visual das capturas ou comparar bitmaps de glifo.
- Os dados da tabela de glifos de kanji em WRAM ($7E:B000) só aparecem carregados em certas cenas; o dump feito na tela de formato de luta estava fragmentado.

## Etapa 8 — Captura do modo história e busca do roteiro (02/12/2026)
- A captura automática (cap93.py, 115 quadros) só registrou 4 falas da abertura (Hiei/Yusuke) e depois ficou preso na luta/tela de senha: 11 imagens únicas. Para capítulos posteriores é preciso entrar pelas senhas (docs/GAMEFAQS_NOTAS.md) ou usar as 106 telas enviadas pelo usuário.
- Busca no ROM das falas já transcritas (かんちがい…, さしあたり, ありがとう, しかたない) com a tabela de kana da batalha, em bytes e palavras LE/BE: nenhum acerto. Só strings de batalha (ex.: おまえは em 0x3E901) aparecem.
- Conclusão: o texto da história NÃO está em claro no formato de batalha; provavelmente comprimido (LZ, rotina lzp.py) ou com outra tabela. Próximo passo: varrer ponteiros para blocos LZ, descomprimir e procurar os códigos 20xx/10yy.

## Etapa 9 — Onde está a fonte de kana da batalha (02/12/2026)
- A tabela de kana usada pelo texto de batalha é, na WRAM, `$7E:A000 + código*16`: glifos 1bpp de 8x16 (8 px de largura, 16 de altura), códigos 0x00–0x9F (símbolos, ひらがな, カタカナ, dígitos 0–9, %). Os códigos acima de 0xA0 são reescritos dinamicamente (furigana). Kanji ficam em `$7E:B000`, 16x16.
- Não há letras latinas nessa tabela (só dígitos e pontuação) → será preciso desenhar A–Z/a–z como glifos 8x16 em slots livres ou nos de katakana.
- Origem: logo depois do boot (≈ frame 723 após o reset) a tabela aparece em `$7E:4000+` (descompactada ou copiada para lá) e depois é movida para `$A000`. Não aparece em claro no ROM, nem em nenhum dos 78 blocos LZ chamados via `JSL $80:A5DC`, nem nos blocos 06CE87/07B28B/07BA39. Os blocos 07B28B (192 glifos 8x8 2bpp com A–Z, 0–9 e kana) pertencem a outra fonte (provavelmente menus/história).
- Próximo passo: descobrir a rotina que preenche `$7E:4000` (provavelmente cópia com outra compressão ou geração a partir do bloco 8x8) e escolher: (a) substituir glifos na origem, ou (b) gravar glifos latinos na WRAM por um gancho em `$81:E187` (como o VWF do Tokubetsu-hen).

## Etapa 10 — Fonte de batalha localizada e primeira inserção (02/12/2026)
- O bloco real da fonte de kana de batalha é `B4:ACCC` (file `0x1A2CCC`), 3328 B descompactados (208 códigos x 16 B, 1bpp 8x16, código 0 no início), chamado por `JSL $80:A507` (descompressor para `$7F:xxxx`, `LDA #bank / LDY #addr / LDX #dest`) em `$80:8A3C` (dest `$A000`) e em `$80:6005` (dest `$4000`). O stream tem 2154 B e o bloco seguinte começa logo depois (o tamanho comprimido precisa ser exato → preenchimento com grupos de literais).
- O ponto de partida 0x1A2CA4 achado antes era uma ressincronização dentro de outro stream (lição: procurar os chamadores `22 07 A5 80`).
- Decodificador: flags de 7 tokens + sentinela, literal = 1 byte, match = n(0→256), b2 (d = 256-b2, 0→256). Funciona com o codificador `tools/lzp.py` (d,n ≤ 255).
- Inglês inserido: `tools/build_battle_en.py` + `en/battle_en.tsv` (≈190/291 strings). Verificado no emulador (Yusuke, Hiei).
