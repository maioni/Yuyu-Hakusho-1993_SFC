# Paletas alternativas na seleção (branch `paletas-alternativas`)

`paletas93.py` aplica-se sobre a ROM já traduzida (ptBR ou enUS):

    python3 tools/paletas/paletas93.py YuYuHakusho1993_ptBR.sfc saida.sfc            # ptBR
    python3 tools/paletas/paletas93.py YuYuHakusho1993_enUS.sfc saida.sfc --enUS     # enUS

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

Modo torneio escondido (original, só no 1P vs CPU: no 1P vs 2P `$0202 = 2`): com o modo super, escolher o mesmo lutador dos dois lados leva a uma
sequência de lutas contra 12 adversários sorteados na ilha Kubikukuri (modo $10, `$0202 = $0A`,
lista em `$0180`, `$80:DB19`). Aviso: na 2ª escolha, o cursor sobre o lutador da 1ª escolha mostra o
retrato "?" (lutador aleatório, de 1994: `aleatorio_retrato94.bin`, tiles livres $160, paleta 3).
A placa do CPU mostra "Torneio" (enUS "Tourney"; bloco 20 dos nomes, BG tile $370, VRAM $F700). L/R nessa célula (paleta 2) tira o aviso e a luta vira espelho normal. Na branch de secretos o Toguro
100% fica sempre disponível; o modo super segue a regra original (o jogo apaga-o depois de uma luta
normal, `$8B:AE04`, e usa-o em `$81:8E89` para seguir no torneio).
