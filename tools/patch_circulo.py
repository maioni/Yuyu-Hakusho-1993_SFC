"""Corrige um erro do jogo original: o círculo de luz (Rei Gan etc.) aparecia cortado em faixas.
O jogo desenha o recorte num de dois buffers ($1300/$1400; 2º círculo $1700/$1800), mas grava a troca em $13F1 (faixa
do topo) e não em $13F4 (a faixa visível): mostrava sempre $1300, mesmo a meio do desenho.
Agora desenha no buffer que não está na tela e só o mostra depois de pronto.
uso: python3 tools/patch_circulo.py rom.sfc   (altera no lugar)"""
import sys

H = bytes.fromhex
#        LDA ptr / EOR (outro buffer, sem o +$20) / TAX / JSR $DA65 / TXA / ORA #$0020 / STA ptr
TROCA = [(0xDA32, H('a50a4aa90013a200149006a90014a200138df1132065da'), H('adf413492007aa2065da8a0920008df413') + b'\xea' * 6),
         (0xDA51, H('a50a4aa90017a200189006a90018a200178df117'), H('adf41749200faa2065da8a0920008df41760') + b'\xea' * 2)]
r = bytearray(open(sys.argv[1], 'rb').read())
for a, velho, novo in TROCA:
    assert len(velho) == len(novo) and r[a:a + len(velho)] == velho, hex(a)
    r[a:a + len(novo)] = novo
open(sys.argv[1], 'wb').write(r)
