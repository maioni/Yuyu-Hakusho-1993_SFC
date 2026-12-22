# Paletas alternativas na seleção (branch `paletas-alternativas`)

`paletas93.py` aplica-se sobre a ROM já traduzida (ptBR ou enUS):

    python3 tools/paletas/paletas93.py YuYuHakusho1993_ptBR.sfc saida.sfc

- **L / R** sobre um lutador (Um contra Um): alterna paleta 1 / paleta 2. A paleta 2 é a variante que o
  jogo já usa quando os dois escolhem o mesmo lutador. Mesmo lutador com a mesma paleta: o outro
  recebe o tom que sobra, como no original.
- O jogo de 1993 não tem lutadores transformados na seleção (as formas como o Toguro 100% aparecem
  durante a luta), por isso em 1993 o L/R só troca a paleta.

Técnico: código em `$EE:8000`; ganchos em `$8B:C4A6` (entrada da seleção) e `$8B:ADDE` (monta
`$1012`/`$1192` depois de `$1018`/`$1198`); variáveis em `$7F:F000-$7F:F007` (WRAM sem uso).

Código secreto do original (Combate Livre → senha, segurando L+R no **controle 2** ao confirmar):
`XXXXXXXX` ou `BABABABA` = todos os lutadores; `YABAYABA` = todos + modo super (`$7E:FFF8`).
Sem L+R aparece a mensagem `大会の記録がちがいませんか?` (texto 0x0416, ainda sem tradução).
