# Orbes do HUD de batalha (1993 SFC)

Decisão: os orbes usam os símbolos que aparecem nas barras e nos itens do jogo de 1993 (A ou Y). Confirmado por imagens e pela lista do usuário.

Origem: imagens de batalha e lista de itens do usuário (A ou Y). A regra do Tokubetsu-hen (気 no teal) foi descartada para este jogo, porque aqui o teal traz 技.

| Orbe (cor) | Símbolo (TH) | Significado | Rótulo PT-BR | Rótulo EN |
|---|---|---|---|---|
| Vermelho | 愛 | vitalidade (HP) | 体力 HP (Pontos de Vida) | 体力 HP (Life Points) |
| Teal | 技 | técnica (ataques) | 技 Técnica | 技 Technique |
| Amarelo | 霊 | energia espiritual (Reiki, MP) | 霊 MP (Energia Espiritual) | 霊 EnergyMP |

Barras (retangulares): 技 em cima e 霊 embaixo. Já traduzido como "Técnica" e "Espírito" na configuração de teclas.

Estado: feito (v0.12/v0.7). Orbes: bloco LZ $8F:D8C4 (arquivo 0x7D8C4), sprites 16x16 (quadrado e redondo); tools/patch_hud.py troca o glifo por HP/TEC/MP.

## Legendas do HUD (1993 SFC)

Mesmo padrão do Tokubetsu-hen (kanji + palavra + sigla, nas cores das barras), com uma diferença: a barra azul é Técnica, e não Prumo.

| Barra (cor) | Kanji | Rótulo PT-BR | Sigla |
|---|---|---|---|
| Vermelha | 体力 | Vida | HP |
| Azul | 技 | Técnica | TEC |
| Amarela | 霊 | Energia | MP |

Notas:
- A sigla da barra azul fica como "TEC", para não confundir com "BP" do Tokubetsu-hen.
- Feito: bloco do painel $8E:8000 (tiles em VRAM $E800, ids 64-214) e mapa $8E:FD28 (linhas 16-31, VRAM $FC00); a legenda usa a linha 30 do mapa e os tiles 215-222. Os bancos $C0+ não funcionam como origem do descompressor $80:A5DC, por isso os blocos novos ficam em $80:EA20 e $80:FD00. Cores disponíveis no BG: paleta 2 índice 1 (vermelho), paleta 1 índice 6 (azul-claro), paleta 2 índice 9 (claro).

## Experimento: legenda na faixa preta inferior (não funcionou)
As linhas 216-223 (e as 8 primeiras) da tela de batalha ficam pretas e nenhuma camada aparece ali: nem o fundo (testado preenchendo todo o mapa), nem sprites (testado com 5 sprites OBJ via gancho no NMI $80:03BC escrevendo nos slots 123-127 do OAM sombra $7E:0A00, paleta OBJ 15; aparecem em qualquer y menos em y>=216). A máscara não é janela HDMA do canal 5 (tabela em $7E:13F0, entradas de janela) nem IRQ (batalha só usa NMI). Causa ainda não encontrada. Os tiles livres para sprites no bloco dos orbes ($8F:D8C4) são 36-43 e 52-59.

## Letras das barras na BG3 (v4.1)
As letras TEC / MP / HP eram tiles da BG1 com a paleta 7 refeita a cada quadro; os golpes que carregam a paleta 7 pintavam quadrados à volta delas. Agora ficam na BG3 (mapa $3C00, linhas 21 e 25 e cantos da linha 1, sempre vazias), com as cores das próprias barras e contorno preto, nos tiles $1F0-$1FF (dígitos de depuração sem uso). O painel e o mapa voltam a ser os originais. Rotina em $80:EA20 (gancho em $80:83BC), contador em $7F:FE20. Teste: 20 lutadores x 20 comandos no Snes9x, nenhum quadrado (antes, 27 combinações acusavam diferença).
A barra vermelha do meio é a 闘気 (tōki, "espírito de luta").

Nomes escolhidos (v4.2, os mesmos nos dois jogos): topo VIDA / LIFE; vermelha GARRA / GUTS (branco); azul TÉCNICA / TECHNIQUE (1994: PRUMO / STANCE); amarela ENERGIA / ENERGY. A cor 1 da paleta 1 da BG3 passa a branco.
Cuidado: a cor 11 do CGRAM (BG3, paleta 2, cor 3) tinge o cenário quando há aura ativa (ex.: ↑+A do Shishi) e pulsa. Não usar na barra; o contorno de ENERGIA usa a cor 9, escurecida. Nas lutas testadas só mudaram as cores 0 e 11 (1994: 0 e 31).
