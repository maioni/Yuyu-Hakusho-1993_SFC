#!/usr/bin/env bash
# Abre o jogo no RetroArch com o filtro HD / Opens the game in RetroArch with the HD filter
# uso / usage: jogar_mac.command [jogo.sfc] [0|1|2|3]
cd "$(dirname "$0")" || exit 1
D="$PWD"; ROM="$1"; N="$2"
if [ -z "$ROM" ]; then for f in "$D"/*.sfc "$D"/*.smc; do [ -f "$f" ] && { ROM="$f"; break; }; done; fi
if [ ! -f "$ROM" ]; then echo "Coloque o jogo (.sfc) nesta pasta. / Put the game (.sfc) in this folder."; read -r _; exit 1; fi
if [ -z "$N" ]; then
  echo "0 sem filtro/no filter  1 HD suave/smooth  2 HD neural  3 HD nitido/sharp"; read -r -p "> " N
fi
case "$N" in 0) F="";; 2) F=2_HD_neural;; 3) F=3_HD_nitido;; *) F=1_HD_suave;; esac

if [ "$(uname)" = Darwin ]; then
  RA=(/Applications/RetroArch.app/Contents/MacOS/RetroArch); EXT=dylib; DRV=vulkan
  CORES=("$HOME/Library/Application Support/RetroArch/cores")
else
  EXT=so; DRV=glcore
  if command -v retroarch >/dev/null; then RA=(retroarch); else RA=(flatpak run --filesystem=host org.libretro.RetroArch); fi
  CORES=("$HOME/.config/retroarch/cores" "$HOME/.var/app/org.libretro.RetroArch/config/retroarch/cores" /usr/lib/libretro /usr/lib/*/libretro /usr/lib64/libretro)
fi
command -v "${RA[0]}" >/dev/null || { echo "RetroArch nao encontrado / not found: https://www.retroarch.com"; read -r _; exit 1; }
CORE=""; for c in "${CORES[@]}"; do [ -f "$c/snes9x_libretro.$EXT" ] && { CORE="$c/snes9x_libretro.$EXT"; break; }; done
if [ -z "$CORE" ]; then echo "Falta o nucleo Snes9x: no RetroArch, Load Core > Download a Core > Snes9x. / Missing Snes9x core."; read -r _; exit 1; fi

# config so desta partida; a do usuario nao e gravada
C="$(mktemp)"; trap 'rm -f "$C"' EXIT
[ -n "$F" ] && S=true || S=false
printf 'video_driver = "%s"\nvideo_shader_enable = "%s"\nconfig_save_on_exit = "false"\n' "$DRV" "$S" > "$C"
if [ -n "$F" ]; then "${RA[@]}" -L "$CORE" --appendconfig "$C" --set-shader "$D/filtros/$F.slangp" "$ROM"
else "${RA[@]}" -L "$CORE" --appendconfig "$C" "$ROM"; fi
