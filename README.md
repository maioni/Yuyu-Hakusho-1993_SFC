# Yū Yū Hakusho (SFC, Namco, 1993) — análise e tradução

Projeto de análise e tradução (inglês e português do Brasil) de *Yū Yū Hakusho* (Super Famicom, 12/12/1993). Trabalho em andamento, irmão do projeto [Yuyu-Hakusho-Tokubetsuhen_SFC](https://github.com/maioni/Yuyu-Hakusho-Tokubetsuhen_SFC) (o jogo de 1994 usa o mesmo motor de texto).

**Estado:** análise. Ainda não há patch. A ROM japonesa **não** está neste repositório; use a sua (2 MB, sem header, MD5 `7c1b4a78dca0a2cd3acd23b419213601`).

## O que já foi feito
- Descompressor LZ e rotina de texto de batalha localizados (`$80:A5DC`, `$81:E187`); 57 recursos gráficos extraídos (`tools/assets.py`).
- Tabela de 291 strings de batalha em `$87:CDDB`; decodificação para texto japonês por alinhamento com o Tokubetsu-hen (`tools/th_map.py`, `align.py`, `sheet93.py`): 125 códigos de kana e 158 de kanji (136 por alinhamento + 22 por leitura/contexto).
- `data/s93_decoded.txt` (texto japonês legível, `[kXX]` = kanji ainda não identificado) e `data/s93_translation.csv` (rascunho EN/PT reaproveitando as linhas do Tokubetsu-hen; revisar os casamentos `fuzzy`).

## Próximos passos
1. Identificar os kanji restantes (98 strings ainda têm `[kXX]`) com as capturas de tela do original.
2. Portar o motor de fonte de largura variável (VWF) do Tokubetsu-hen para `$81:E187` e expandir a ROM.
3. Regerar furigana/fonte latina e inserir as primeiras falas para teste.
4. Menus, modo História e gráficos com texto.

## Notas
Veja `docs/` (análise por etapas, roteiro transcrito do modo História, tabela parcial de caracteres). Os scripts em `tools/` usam caminhos `/tmp/...`; ajuste antes de rodar.
