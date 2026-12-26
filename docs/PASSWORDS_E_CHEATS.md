# Passwords do Modo História (Yū Yū Hakusho SFC, 1993)

Fonte: lista fornecida pelo autor do projeto (referências: IGN Wikis e GameFAQs). Os botões são os da tela de password (A, B, X, Y). Verificado no emulador: as 11 abrem a mesma fase que na ROM japonesa.

| Fase | Password |
|---|---|
| 1 | `AXBBYBXY` |
| 2 (Suzaku) | `BYYABYXX` |
| 3 (Toguro) | `XAXYAXYB` |
| 4 (Torneio das Trevas) | `YYXXABYA` |
| 5 (Rinku, Zeru e Juu) | `BBBXYBYY` |
| 6 (Touya, Jin e Risho) | `AYXXXYBA` |
| 7 (Shishiwakamaru e Suzuki) | `XAYBABYX` |
| 8 (preparação antes da ronda final) | `AXBXYBYA` |
| 9 (Garasu, Bui e Toguro Mais Velho) | `BBXAYBAB` |
| 10 (Toguro a 80% e 100%) | `XYABBAYX` |
| 11 / Final e Créditos | `BABYBABY` |

## Códigos especiais
- Desbloquear todas as personagens: `B A B Y B A B Y` na tela de password.
- Super Personagens: `B A B A B A B A` na tela de password, segurando L + R no controle 2.

Uso no projeto: chegar às cenas de texto de cada fase no emulador para capturar os diálogos e as tabelas de fonte carregadas (kanji ainda sem identificação).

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
