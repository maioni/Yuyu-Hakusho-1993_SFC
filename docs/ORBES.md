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

## Nomes das barras (desde a v4.2)
| Barra | Japonês | PT-BR | EN |
|---|---|---|---|
| Topo | 体力 | VIDA (vermelho) | LIFE |
| Vermelha | 闘気 (*tōki*, espírito de luta) | GARRA (branco) | GUTS |
| Azul | 技 | TÉCNICA | TECHNIQUE |
| Amarela | 霊 | ENERGIA | ENERGY |

Os orbes e a configuração de botões continuam com as siglas HP / TEC / MP. Os kanji 技 e 霊 do painel são os originais.

Como funciona (`tools/patch_hud.py`, função `letras`):
- As letras ficam na BG3, a camada das barras coloridas, por cima do painel original: mapa $3C00, linha 1 (VIDA), 19 (GARRA), 21 (TÉCNICA) e 25 (ENERGIA).
- Tiles $1F0-$1FF (dígitos de depuração que o jogo não mostra) e $1EE. As barras usam até $1ED com energia até 25; acima de 28, valor que não ocorre em jogo, leriam os tiles das letras.
- Rotina em $80:EA20 (gancho em $80:83BC), contador em $7F:FE20: na cena parada da luta repõe quatro itens da tabela por quadro.
- Cores: a 5 (sombra da estrela vermelha) passa a branco; a 9 (sombra laranja da barra amarela) passa a castanho escuro, contorno de ENERGIA.
- **Não usar a cor 11** (paleta 2 da BG3, cor 3): tinge o cenário quando há aura ativa (ex.: ↑ + A do Shishi) e pulsa. Em lutas reais só mudaram as cores 0 e 11.

Histórico: até a v4.0 eram tiles da BG1 com a paleta 7 refeita a cada quadro. Os golpes que carregam essa paleta pintavam quadrados à volta das letras.

## Como funcionam em jogo (medido no Snes9x em 30/12/2026, v4.7)
1. O orb surge na esfera do meio do painel.
2. Fica com ele quem acertar o próximo golpe; passa para a esfera daquele lado.
3. Usa-se com **Y ou A sem direção**. X, B, L e R não o usam.

| Orb | Redondo | Quadrado |
|---|---|---|
| HP | "HP recuperado!!" | "HP muito recuperado!!" |
| TEC | +6 na TÉCNICA | +12 na TÉCNICA |
| MP | +6 na ENERGIA | +12 na ENERGIA |

Luzes em volta da esfera: seis para cada jogador (esquerda 1J, direita 2J), acendem com a troca de golpes. Sem direção, X gasta uma e dá 1 de TÉCNICA; B gasta uma e dá 1 de ENERGIA. As duas barras vão até 20.

Memória: vida `$101E` (1J) e `$119E` (2J); TÉCNICA `$1022` / `$11A2`; ENERGIA `$1024` / `$11A4`.
