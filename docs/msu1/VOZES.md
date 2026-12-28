# Vozes de 1993 com a música do MSU-1

As vozes tocam no SPC e a música no MSU-1. As vozes ficam no arquivo `.msu`, lido pela porta de dados. O patch não contém áudio.

```
TOOLS94=<repo 1994>/tools/msu1 python3 tools/msu1/vozes93.py rom_jp_1993.sfc rom_jp_1994.sfc pasta_pcm_do_CD wav/
python3 tools/msu1/mkvoz93.py wav/ rom_jp_1993.sfc jogo.msu
python3 tools/msu1/msu93_voz.py rom_MSU-1.sfc jogo.sfc        # entrada = saída da msu93.py
```

- As 119 vozes de 1993 (4 kHz) são as mesmas gravações das de 1994 (6 kHz) e do CD, achadas por correlação. 24 usam o CD, 27 a amostra de 1994, 68 a própria.
- Taxas: 16000 Hz (CD), 10667 Hz (1994) e 8000 Hz (1993), ou 150, 100 e 75 bytes por quadro.
- No original, as 16 vozes da luta ficam na memória do SPC (`$6C00-$D3FF`) e o jogo pede uma pelo efeito `$10-$1F` (ou `$3E/$3F`) nas portas 1 a 3. Aqui o pedido vira envio para esse espaço, no tempo livre do quadro, e a voz começa com 8 quadros de reserva.
- O jogo pede quase sempre a mesma voz em duas portas ao mesmo tempo: só uma cópia é enviada e as duas portas tocam dela.
- Reserva baixa (menos de 500 bytes): até 2 blocos por quadro são enviados mesmo sem tempo livre. Menor reserva medida nos testes: 297 bytes.
- Vale só depois que os bancos de voz são carregados; música nova desliga até o próximo carregamento.
