# Release notes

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
