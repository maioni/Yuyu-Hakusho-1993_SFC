#!/usr/bin/env python3
"""v4.8: Rinku na História (estava "Suzuku"), "Rei Gan!" no fim dela e nomes das barras desde o primeiro quadro da luta e, no ptBR, "FIM" (estava
"FIN") no fim do torneio secreto. Aplica-se na ROM pronta.
uso: patch_v48.py <rom.sfc> <enUS|ptBR>   (depois, patch_gameover.py)"""
import sys
sys.path = [d for d in sys.path if not d.endswith('tools')] + [__file__.rsplit('/', 1)[0] or '.']
import lzp
LETRAS = 0x4f9a0                                                   # $89:F9A0, vazio (o descompactador só grava na tela a partir de $80-$BF)
w = lambda b, o: int.from_bytes(b[o:o + 2], 'little')

def rinku(r):
    """um byte por letra; a linha encolhe uma letra e ganha um espaço no fim, antes do próximo comando (< $10)"""
    velho, novo, n, i = bytes([0x54, 0x70, 0x75, 0x70, 0x66, 0x70]), bytes([0x53, 0x64, 0x69, 0x66, 0x70]), 0, 0x3E8000
    while (i := r.find(velho, i, 0x3F8000)) >= 0:
        f = i
        while r[f] >= 0x10: f += 1
        r[i:f] = novo + r[i + 6:f] + b'\x30'; n += 1
    assert n in (0, 5), n                                          # 0: roteiro já montado com o nome certo

def reigan(r):
    """fim da História (cena 45): "Rei Gan!", como nas lutas; o ptBR dizia "Reigan!" e o enUS "Spirit Gun!". A cena vai para depois do roteiro"""
    t = 0x6102C + 2 * 45; a, b = 0x3E8000 + w(r, t), 0x3E8000 + w(r, t + 2); c = bytes(r[a:b]); rg = bytes.fromhex('5360643048 5c69')
    for v in ('5360 64625c69', '546b646d646f 30 487069'):
        if bytes.fromhex(v) in c: c = c.replace(bytes.fromhex(v), rg); break
    else: raise SystemExit('fala do Rei Gan não achada')
    d = max(k for k in range(0x3F0000, 0x3F8000) if r[k]) + 17; assert d + len(c) < 0x3F8000, hex(d); r[d:d + len(c)] = c; r[t:t + 2] = (d - 0x3E8000).to_bytes(2, 'little')

def fim(r):
    """letras grandes do cartucho (página $0B da fonte): F $97, I $8A, N $8F, M $95"""
    o = r.index(bytes.fromhex('0b9707300b8a07300b8f'), 0x3E8000); r[o + 9] = 0x95

def barras(r):
    """os tiles $1F0-$1FF chegam com os dígitos de teste do cartucho ($8F:F523) e os nomes só vêm depois: troca o bloco pelos nomes"""
    dig = bytearray(256)
    P = 0x6A20 + 0x70; n = 0
    itens = w(r, 0x6A20 + r[0x6A20:0x6A90].index(bytes.fromhex('af20fe7fc9')) + 5); D = P + 2 * itens
    for i in range(itens):
        o = D + w(r, P + 2 * i); a, q = w(r, o), w(r, o + 2)
        if 0x1000 + 0x1F0 * 8 <= a < 0x2000: dig[(a - 0x1F80) * 2:(a - 0x1F80) * 2 + q * 2] = r[o + 4:o + 4 + 2 * q]; n += 1
    assert n in (14, 16), n
    b = lzp.enc(bytes(dig)); assert set(r[LETRAS:LETRAS + len(b)]) <= {0xFF}; r[LETRAS:LETRAS + len(b)] = b
    for o in (0x82B9, 0x3F3B8):
        assert r[o:o + 8] == bytes.fromhex('f48f8fababa223f5'), hex(o); r[o:o + 8] = bytes.fromhex('f48989ababa2a0f9')

if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read()); rinku(r); reigan(r); barras(r)
    if sys.argv[2] == 'ptBR': fim(r)
    open(sys.argv[1], 'wb').write(r); print('v4.8', sys.argv[2])
