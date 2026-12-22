# Paletas alternativas na seleção (branch `paletas-alternativas`)

`paletas93.py` aplica-se sobre a ROM já traduzida (ptBR ou enUS):

    python3 tools/paletas/paletas93.py YuYuHakusho1993_ptBR.sfc saida.sfc

- **L / R** sobre um lutador (Um contra Um): alterna paleta 1 / paleta 2. A paleta 2 é a variante que o
  jogo já usa quando os dois escolhem o mesmo lutador. Mesmo lutador com a mesma paleta: o outro
  recebe o tom que sobra, como no original.
- **Toguro (irmão mais novo)** é o único com 4 opções, com o segredo ativo (senha do Combate Livre ou
  branch `personagens-secretos`): normal → normal paleta 2 → 100% → 100% paleta 2. Na grade, o 100%
  mostra o retrato do Toguro 100% portado do jogo de 1994 (`toguro100_retrato94.bin`: tiles da célula 20
  da seleção de 1994 + paleta normal e paleta 2 com moldura). Lutador $22 = normal, $26 = 100%.
- Retorno na grade: retrato recolorido com as cores da paleta 2 e moldura dourada. Só um retrato por vez
  (a paleta de objeto 5 é a única livre na seleção).

Técnico: código em `$EE:8000`; ganchos em `$8B:C4A6` (entrada da seleção) e `$8B:ADDE` (monta
`$1012`/`$1192` depois de `$1018`/`$1198`); variáveis em `$7F:FE00-$7F:FE13` (WRAM sem uso, inclusive no modo super).

Código secreto do original (Combate Livre → senha, segurando L+R no **controle 2** ao confirmar):
`XXXXXXXX` ou `BABABABA` = todos os lutadores; `YABAYABA` = todos + modo super (`$7E:FFF8`).
Sem L+R aparece a mensagem `大会の記録がちがいませんか?` (texto 0x0416, ainda sem tradução).
