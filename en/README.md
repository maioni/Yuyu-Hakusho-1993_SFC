# Yū Yū Hakusho (SFC 1993) — enUS

**English:** English patch folder. Current patch: `patch/YuYuHakusho1993_enUS_v1.0.ips` — apply it to the headerless Japanese ROM (MD5 7c1b4a78dca0a2cd3acd23b419213601). Rebuild with `sh tools/build_all.sh rom_jp.sfc out_dir`. Battle text is in `battle_en.tsv` (`{L}`/`{R}` = 「 」, `<<`/`>>` = 『 』, `{S}` = move label); the speech box fits about 28 fixed-width 8 px characters. See the root README and `docs/RELEASE_NOTES.md`.

**Português:** pasta do patch em inglês. Patch atual: `patch/YuYuHakusho1993_enUS_v1.0.ips`, aplicado na ROM japonesa sem header. Abaixo, as notas técnicas originais (v0.4).

---


Primeira inserção de texto: mensagens de batalha (falas e nomes de golpes) em inglês, 291 das 291 strings.
Aplique `patch/YuYuHakusho1993_enUS_v0.4.ips` na ROM JP original (MD5 7c1b4a78dca0a2cd3acd23b419213601, 2 MB, sem header).

Como funciona: a fonte de kana da batalha (bloco LZ em `0x1A2CCC`, 208 glifos 1bpp 8x16, 16 B/código, carregado em `$7F:A000`) recebe glifos latinos (Unifont 8x16) nos códigos de kana não usados; as strings (ponteiros em `0x3CDDB`, banco `$87`) são reescritas em `0x3D021`. Largura fixa de 8 px (a caixa tem ~28 colunas). Strings sem tradução permanecem em japonês.
Reconstruir: `python3 tools/build_battle_en.py rom_jp.sfc saida.sfc` e `python3 tools/mkips.py rom_jp.sfc saida.sfc patch.ips`. Texto em `en/battle_en.tsv` (`{L}`/`{R}` = 「 」, `<<`/`>>` = 『 』).
Limites conhecidos: apenas modo luta; menus, história, abertura e créditos ainda em japonês; nomes de técnicas com kanji ainda não decifrados ficam em japonês.

## Rodar no Windows
Precisa de Python 3 (sem pacotes extras). Na pasta do projeto, com a ROM JP em `rom\YuYuHakusho_1993_JP.sfc`:
`python tools\build_battle_en.py rom\YuYuHakusho_1993_JP.sfc saida_enUS.sfc`
`python tools\mkips.py rom\YuYuHakusho_1993_JP.sfc saida_enUS.sfc en\patch\v0.4.ips`
Edite as falas em `en\battle_en.tsv` e rode de novo. Os glifos latinos ficam em `en\latin_glyphs.json`.
