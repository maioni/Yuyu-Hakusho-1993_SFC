# Passwords (Yū Yū Hakusho SFC, 1993) / Senhas

Conferido no emulador (Snes9x), na ROM japonesa e na tradução. / Checked in Snes9x on the Japanese ROM and on the translation.

Desde a v3.2, **L / R no controle 1** preenche a senha anterior / seguinte. / Since v3.2, **L / R on controller 1** fills in the previous / next password.

## Modo História / Story mode

Menu: História > Senha. Cada senha começa a História naquele ponto. / Each password starts the Story at that point.

| # | Senha | Onde começa | Starts at |
|---|---|---|---|
| 1 | `AXBBYBXY` | Koenma manda o Yusuke atrás do Kurama; luta contra o Kurama | Koenma sends Yusuke after Kurama; Kurama fight |
| 2 | `BYYABYXX` | Botan conta do demônio fugitivo; luta contra o Suzaku | Botan reports the escaped demon; Suzaku fight |
| 3 | `XAXYAXYB` | Sakyo faz a proposta ao Yusuke; luta contra o Toguro | Sakyo's offer to Yusuke; Toguro fight |
| 4 | `YYXXABYA` | "Dois meses depois": viagem de barco até a ilha do torneio | "Two months later": boat trip to the tournament island |
| 5 | `BBBXYBYY` | Começa o Torneio das Trevas; primeira luta contra o Rinku | Dark Tournament begins; first fight against Rinku |
| 6 | `AYXXXYBA` | Luta contra os ninjas; primeiro o Touya | Fights against the ninjas; Touya first |
| 7 | `XAYBABYX` | Semifinal; Genkai passa a Esfera de Luz Espiritual ao Yusuke | Semifinal; Genkai passes the Spirit Light Orb to Yusuke |
| 8 | `AXBXYBYA` | Antes da final; encontro da Genkai com o Toguro | Before the final; Genkai meets Toguro |
| 9 | `BBXAYBAB` | Começa a final do torneio | The tournament final begins |
| 10 | `XYABBAYX` | Luta final: Yusuke contra o Toguro | Final fight: Yusuke against Toguro |
| 11 | `BABYBABY` | Depois da luta final: a arena explode e vem o encerramento | After the final fight: the arena blows up, then the ending |

## Combate Livre / Free Battle

Menu: Combate Livre.

| Senha | O que faz | What it does |
|---|---|---|
| `XXXXXXXX` | Libera os 18 lutadores | Unlocks all 18 fighters |
| `BABABABA` | Libera os 18 e troca o Yusuke pela versão de camiseta amarela; na ROM japonesa também troca o Toguro mais novo pela forma 100% | Unlocks all 18 and swaps Yusuke for his yellow-shirt version; on the Japanese ROM it also swaps Younger Toguro for his 100% form |
| `YABAYABA` | Libera os 18 e liga o modo super, que dá acesso ao torneio escondido | Unlocks all 18 and turns on super mode, which gives access to the hidden tournament |

**Na ROM japonesa** é preciso segurar **L + R no controle 2** ao confirmar; sem isso o jogo recusa a senha. / **On the Japanese ROM**, hold **L + R on controller 2** while confirming, or the game rejects the password.

**Na tradução (v2.0 em diante)** não é preciso segurar nada: qualquer senha, até `AAAAAAAA`, libera os 18 lutadores e o modo super. Na prática só `BABABABA` muda algo a mais (o Yusuke de amarelo). O Toguro 100% se escolhe com L / R sobre o Toguro mais novo. / **In the translation (v2.0 on)** nothing needs to be held: any password, even `AAAAAAAA`, unlocks all 18 fighters and super mode. In practice only `BABABABA` adds something (yellow-shirt Yusuke). Toguro 100% is picked with L / R on Younger Toguro.

**Desde a v4.0** a camiseta também se escolhe com L / R sobre o Yusuke, sem senha; com `BABABABA` ele já começa de camiseta. / **Since v4.0** the shirt can also be picked with L / R on Yusuke, no password needed; with `BABABABA` he starts in the shirt.

**Torneio escondido / hidden tournament:** Um contra Um, 1J vs CPU, mesmo lutador com a mesma paleta dos dois lados. / One-on-one, 1P vs CPU, same fighter with the same palette on both sides.

**Mascote / mascot** (de guias, não conferido / from guides, not checked)**:** na tela de senha, segurar L + R no controle 1 e usar o direcional move o mascote. / On the password screen, hold L + R on controller 1 and use the D-pad to move the mascot.

**Aviso / warning:** da v2.0 à v3.1 as senhas da História começavam o jogo do zero, e da v2.0 à v3.2 as três senhas do Combate Livre travavam depois da escolha dos lutadores (sem L + R no controle 2). Use a v3.3. / From v2.0 to v3.1 Story passwords restarted the game, and from v2.0 to v3.2 the three Free Battle codes froze after character select (without L + R on controller 2). Use v3.3.

# Códigos Game Genie / Pro Action Replay (fornecidos, não verificados)
Fonte indicada: almarsguides.com (Game Genie e Pro Action Replay de Yū Yū Hakusho).

| Efeito | Código |
|---|---|
| Energia infinita | Game Genie `CBBB-4460` |
| Derrotar com 1 golpe | Game Genie `B3BA-3FD5` (usar junto com a energia infinita) |
| Jogar como Karasu (P1) | PAR `7E024E:1C` |
| Jogar como Makintaro (P1) | PAR `7E024E:1E` |
| Jogar como Toguro mais velho (P1) | PAR `7E024E:20` |
| Jogar como Toguro mais novo (P1) | PAR `7E024E:22` |
| Jogar como Yusuke (P1) | PAR `7E024E:24` |

Nota técnica: `$7E:024E` parece guardar o personagem do jogador 1 (valor par = índice x 2). No emulador, escrever nesse endereço permite forçar a luta com qualquer lutador, útil para capturar o texto e as tabelas de fonte de cada golpe. Os códigos Game Genie podem servir para localizar a rotina de energia/dano na ROM.

# Menu dos desenvolvedores / Developer menu ("STORY CONTE CHECK")

Existe na ROM japonesa e na tradução, mas nenhum caminho normal conhecido chega nele. Lista as cenas da História e o encerramento. / It is in the Japanese ROM and in the translation, but no known normal path leads to it. It lists the Story scenes and the staff roll.

**Passo a passo no Snes9x / step by step in Snes9x**
1. Chegue à tela "Qual modo de jogo?". / Go to the game mode screen.
2. Cheat > Game Genie, Pro-Action Replay Codes: adicione `7E000018` e `7E000200` e marque os dois. / Add both codes and tick them.
3. Volte ao jogo: a tela fica preta. / Return to the game: the screen goes black.
4. Desmarque os dois códigos. O menu aparece. / Untick both codes. The menu appears.
5. Direcional escolhe a cena, Start toca. Para sair, reinicie o jogo. / D-pad picks a scene, Start plays it. To leave, reset the game.

Direto na memória / straight in memory: `$7E:0000 = 18`, `$7E:0002 = 00` (uma vez / once). Direcional escolhe, Start toca / D-pad selects, Start plays. Código / code: `$87:F337`.

Outros endereços / other addresses: `$7E:0128` = arena (0 estádio / stadium, 1 floresta / forest, 2 domo / dome). `$7E:024E` aceita valores até `36` (10 variantes além dos 18 lutadores / 10 variants beyond the 18 fighters).
