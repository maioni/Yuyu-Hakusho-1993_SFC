#!/bin/sh
# uso: tools/build_all.sh <rom_jp.sfc> <saida_dir>   (batalha + historia, EN e PT-BR)
set -e
JP=$1;OUT=$2;mkdir -p "$OUT";cd "$(dirname "$0")/.."
python3 tools/build_battle_en.py "$JP" "$OUT/b_en.sfc"
python3 tools/build_battle_en.py "$JP" "$OUT/b_pt.sfc" pt/battle_pt.tsv
python3 tools/build_story.py "$OUT/b_en.sfc" "$OUT/enUS.sfc" en "$JP"
python3 tools/build_story.py "$OUT/b_pt.sfc" "$OUT/ptBR.sfc" pt "$JP"
