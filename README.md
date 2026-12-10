# Yū Yū Hakusho (SFC, Namco, 1993) — English & Brazilian Portuguese translation

🇬🇧 English | 🇧🇷 [Português](#português)

![Preview of the translation](docs/preview.png)

## English

Fan translation (English and Brazilian Portuguese) of *Yū Yū Hakusho* (Super Famicom, 12/12/1993). Sister project of [Yuyu-Hakusho-Tokubetsuhen_SFC](https://github.com/maioni/Yuyu-Hakusho-Tokubetsuhen_SFC) (the 1994 game uses the same text engine). Move names are kept consistent between both games.

**Current version: enUS v1.1 / ptBR v1.4.** This repository does **not** contain the ROM. You need your own Japanese ROM (2 MB, headerless, MD5 `7c1b4a78dca0a2cd3acd23b419213601`).

### Patches
- English: `en/patch/YuYuHakusho1993_enUS_v1.1.ips`
- Brazilian Portuguese: `pt/patch/YuYuHakusho1993_ptBR_v1.4.ips`

Apply the IPS to the Japanese ROM (Lunar IPS, Floating IPS, etc.). The patched ROM is 4 MB. Older patches are kept in the same folders.

### What is translated
Battle text (speech and move names), Story mode script, menus, headers, HUD labels, title/intro screens, ending credits, password screen labels. Details per version in `docs/RELEASE_NOTES.md`.

### Building
`sh tools/build_all.sh <jp_rom.sfc> <out_dir>` produces `enUS.sfc` and `ptBR.sfc` (Python 3, Pillow). Text lives in `en/battle_en.tsv`, `pt/battle_pt.tsv` and `story/`. Analysis notes are in `docs/`.

## Português

Tradução de fãs (inglês e português do Brasil) de *Yū Yū Hakusho* (Super Famicom, 12/12/1993). Projeto irmão do [Yuyu-Hakusho-Tokubetsuhen_SFC](https://github.com/maioni/Yuyu-Hakusho-Tokubetsuhen_SFC) (o jogo de 1994 usa o mesmo motor de texto). Os nomes dos golpes são os mesmos nos dois jogos.

**Versão atual: enUS v1.1 / ptBR v1.4.** O repositório **não** contém a ROM. Use a sua ROM japonesa (2 MB, sem header, MD5 `7c1b4a78dca0a2cd3acd23b419213601`).

### Patches
- Inglês: `en/patch/YuYuHakusho1993_enUS_v1.1.ips`
- Português do Brasil: `pt/patch/YuYuHakusho1993_ptBR_v1.4.ips`

Aplique o IPS na ROM japonesa. A ROM resultante tem 4 MB. Patches antigos ficam nas mesmas pastas.

### O que está traduzido
Textos de batalha (falas e golpes), roteiro do modo História, menus, cabeçalhos, rótulos do HUD, telas de título/abertura, créditos do encerramento e rótulos da tela de senha. Detalhes por versão em `docs/RELEASE_NOTES.md`.

### Compilar
`sh tools/build_all.sh <rom_jp.sfc> <pasta_saida>` gera `enUS.sfc` e `ptBR.sfc` (Python 3, Pillow). Os textos ficam em `en/battle_en.tsv`, `pt/battle_pt.tsv` e `story/`. Notas de análise em `docs/`.
