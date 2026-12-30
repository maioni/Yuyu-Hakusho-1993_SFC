#!/bin/sh
# uso: tools/build_all.sh <rom_jp.sfc> <saida_dir>   (batalha + historia, EN e PT-BR)
set -e
JP=$1;OUT=$2;mkdir -p "$OUT";cd "$(dirname "$0")/.."
python3 tools/build_battle_en.py "$JP" "$OUT/b_en.sfc"
python3 tools/build_battle_en.py "$JP" "$OUT/b_pt.sfc" pt/battle_pt.tsv
python3 tools/build_story.py "$OUT/b_en.sfc" "$OUT/enUS.sfc" en "$JP"
python3 tools/build_story.py "$OUT/b_pt.sfc" "$OUT/ptBR.sfc" pt "$JP"
# rotulos do HUD (barras 技/霊) e orbes (HP / TEC / MP)
python3 tools/patch_hud.py "$OUT/enUS.sfc" enUS - HP TEC MP
python3 tools/patch_hud.py "$OUT/ptBR.sfc" ptBR - HP TEC MP
# telas iniciais (Produzido por / Apresentando o ... PROJETO): so ptBR; enUS mantem o original
python3 tools/patch_intro.py "$OUT/ptBR.sfc"
# placas dos menus (botoes do modo de jogo)
python3 tools/patch_menus.py "$OUT/enUS.sfc" enUS
python3 tools/patch_menus.py "$OUT/ptBR.sfc" ptBR
python3 tools/patch_pwlabel.py "$OUT/ptBR.sfc"
# cabecalhos dos menus (faixa do topo)
python3 tools/patch_headers.py "$OUT/enUS.sfc" enUS
python3 tools/patch_headers.py "$OUT/ptBR.sfc" ptBR
# rotulos do modo (selecao de personagens)
python3 tools/patch_label.py "$OUT/enUS.sfc" enUS
python3 tools/patch_label.py "$OUT/ptBR.sfc" ptBR
# 'VS' vermelho da tela de inicio da luta
python3 tools/patch_vs.py "$OUT/enUS.sfc"
python3 tools/patch_vs.py "$OUT/ptBR.sfc"
python3 tools/patch_keysnd.py "$OUT/enUS.sfc" enUS
python3 tools/patch_keysnd.py "$OUT/ptBR.sfc" ptBR
python3 tools/patch_title.py "$OUT/enUS.sfc" enUS
python3 tools/patch_title.py "$OUT/ptBR.sfc" ptBR
python3 tools/patch_order.py "$OUT/enUS.sfc" enUS
python3 tools/patch_order.py "$OUT/ptBR.sfc" ptBR
python3 tools/patch_tpos.py "$OUT/ptBR.sfc" ptBR
python3 tools/patch_cap.py "$OUT/enUS.sfc" enUS
python3 tools/patch_cap.py "$OUT/ptBR.sfc" ptBR
python3 tools/patch_result.py "$OUT/enUS.sfc" enUS
python3 tools/patch_result.py "$OUT/ptBR.sfc" ptBR
# 1P/2P -> 1J/2J (etiquetas de personagem/luta e teclas) - so ptBR
python3 tools/patch_jogador.py "$OUT/ptBR.sfc"
python3 tools/patch_cursor.py "$OUT/ptBR.sfc"   # banners 1P/2P/COM do cursor -> 1J/2J/CPU (so ptBR)
# Toguro 100% em cinza (como no 1994; so o 100%)
python3 tools/patch_toguro.py "$OUT/enUS.sfc"
python3 tools/patch_toguro.py "$OUT/ptBR.sfc"
# legenda do letreiro 熱闘!激闘!! / 首くくり島!!! (abertura da ilha Kubikukuri)
python3 tools/patch_kubikukuri.py "$OUT/enUS.sfc" enUS
python3 tools/patch_kubikukuri.py "$OUT/ptBR.sfc" ptBR
# círculo de luz do Rei Gan sem cortes (erro do jogo original)
python3 tools/patch_circulo.py "$OUT/enUS.sfc"
python3 tools/patch_circulo.py "$OUT/ptBR.sfc"
# paletas alternativas (L/R), Toguro 100% e transformações sem código, torneio com placa "Torneio"
python3 tools/secretos/secretos93.py "$OUT/enUS.sfc" "$OUT/enUS.sfc" --enUS
python3 tools/secretos/secretos93.py "$OUT/ptBR.sfc" "$OUT/ptBR.sfc"
# erros gráficos do motor original: cena pela metade quando o jogo atrasa, efeito de recorte cortado
python3 tools/patch_motor.py "$OUT/enUS.sfc"
python3 tools/patch_motor.py "$OUT/ptBR.sfc"
# L/R preenche as senhas; senhas da História voltam a abrir a fase certa (depois de secretos93)
python3 tools/patch_senhas.py "$OUT/enUS.sfc"
python3 tools/patch_senhas.py "$OUT/ptBR.sfc"
# bola do Rei Gan visível o voo todo
for l in enUS ptBR; do python3 tools/patch_voo.py "$OUT/$l.sfc" "$OUT/$l.sfc"; done
# v4.8: Rinku, nomes das barras desde o começo da luta, FIM; tela de Game Over
for l in enUS ptBR; do python3 tools/patch_v48.py "$OUT/$l.sfc" $l; python3 tools/patch_gameover.py "$OUT/$l.sfc" $l; done
