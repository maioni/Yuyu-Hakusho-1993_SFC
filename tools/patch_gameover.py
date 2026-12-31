#!/usr/bin/env python3
"""Tela de Game Over (あなたは GAME OVER ですわ。 / つづける / おわる), fundo de 2 bits: tiles $B1:C6EC e mapa $B5:D13C.
Outras duas telas carregam os mesmos blocos, por isso a tradução fica em cópias e só o carregamento do Game Over ($80:E26C)
aponta para elas.
uso: patch_gameover.py <rom.sfc> <enUS|ptBR> [fim]      fim = "FIM DE JOGO" no lugar de GAME OVER"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path = [d for d in sys.path if os.path.abspath(d) != HERE]   # tools/dis.py esconde o dis do Python, que o numpy usa
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.append(HERE)
import lzp
TILES, MAPA, CARGA = 0x18c6ec, 0x1ad13c, 0x626c
CODIGO, LIVRE2 = 0x6d00, 0x5f560                                  # espaços vazios nos bancos $80 e $8B
FONTE = os.environ.get('FONTE_GO', '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf')
# (texto, x, linha de tiles, alinhado à direita)
TXT = {'ptBR': (('Lamento, mas é', 12, 4, 0), ('para você.', 125, 10, 1), ('Continuar', 57, 23, 0), ('Sair', 162, 23, 0)),
       'enUS': (('I’m afraid it’s', 16, 4, 0), ('for you.', 125, 10, 1), ('Continue', 57, 23, 0), ('Quit', 162, 23, 0))}

TITULO = ('FIM DE JOGO', int(os.environ.get('TAM_TIT', 19))); FONTE_T = os.environ.get('FONTE_TIT', '/usr/share/fonts/truetype/freefont/FreeSerif.ttf')

def tinta(txt, tam, fonte=FONTE, base=12):
    f = ImageFont.truetype(fonte, tam); im = Image.new('L', (256, 48)); d = ImageDraw.Draw(im); d.fontmode = '1'
    d.text((4, 24), txt, font=f, fill=255, anchor='ls'); a = np.array(im) > 0; c = np.flatnonzero(a.any(0)); return a[24 - base:40 - base, c[0]:c[-1] + 1]      # linha de base em y = 12 de 16

def tela(rom):
    T = np.frombuffer(lzp.dec(rom[TILES:TILES + 0x4000]), 'u1').reshape(-1, 16); M = np.frombuffer(lzp.dec(rom[MAPA:MAPA + 0x1000]), '<u2').copy()
    return T, M

def main():
    p, l = sys.argv[1:3]; r = bytearray(open(p, 'rb').read()); T, M = tela(bytes(r)); M = M.reshape(32, 32).astype(int); T = [bytes(t) for t in T]
    alvo = [(y, x) for y in range(32) for x in range(32) if y in (4, 5, 10, 11, 23, 24)]
    cel = {}
    for y, x in alvo:                                              # apaga o japonês: só as células das paletas 1 (amarelo) e 3 (branco)
        if M[y, x] >> 10 & 7 in (1, 3): cel[y, x] = np.full((8, 8), 0 if y < 20 else 3, 'u1')      # fundo: 0 bege, 3 preto
    for t, x0, y0, dir_ in TXT[l]:
        a = tinta(t, 13 if y0 < 20 else 14); h, w = a.shape; x0 = x0 - w if dir_ else x0; pal = 1 if y0 < 20 else 3
        assert x0 >= 0 and (y0 >= 20 or x0 + w <= 128), (t, x0, w)
        C = np.full((h, 256), 0 if pal == 1 else 3, 'u1'); C[:, x0:x0 + w][a] = 3 if pal == 1 else 1
        if pal == 3: C[9:][C[9:] == 1] = 2                         # base cinza, como no original
        for cy in range(2):
            for cx in range(x0 // 8, (x0 + w - 1) // 8 + 1):
                assert (y0 + cy, cx) in cel or T[M[y0 + cy, cx] & 1023] == (bytes(16) if pal == 1 else b'\xff\0' * 8), (t, cy, cx)   # só sobre fundo liso
                cel[y0 + cy, cx] = C[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8]
                M[y0 + cy, cx] = M[y0 + cy, cx] & ~0x1C00 | pal << 10
    if 'fim' in sys.argv[3:]:                                      # título em azul sobre a faixa clara, células da paleta 1
        a = tinta(*TITULO, FONTE_T, 14); h, w = a.shape; x0 = (128 - w) // 2 + 1; assert w <= 118, w
        C = np.zeros((16, 256), 'u1'); C[6:10, 8:128] = 2; C[:, x0:x0 + w][a] = 1
        for y in (7, 8):
            for x in range(1, 16): assert M[y, x] >> 10 & 7 == 1; cel[y, x] = C[(y - 7) * 8:(y - 7) * 8 + 8, x * 8:x * 8 + 8]
    usados = {int(M[y, x]) & 1023 for y in range(32) for x in range(32) if (y, x) not in cel}
    livre = [n for n in range(len(T)) if n not in usados and n]; idx = {}
    for (y, x), c in cel.items():
        b = b''.join(bytes([np.packbits(c[i] & 1)[0], np.packbits(c[i] >> 1)[0]]) for i in range(8))
        if b not in idx:
            if livre: idx[b] = livre.pop(0)
            else: idx[b] = len(T); T.append(b'')
            T[idx[b]] = b
        M[y, x] = M[y, x] & 0x3C00 | idx[b]
    # o descompactador grava na tela pelo banco dos dados: só serve $80-$BF. Os desenhos vão em dois blocos
    T = b''.join(T); corte = next(n for n in range(len(T) - 256 & ~15, 0, -256) if len(lzp.enc(T[:n])) <= 4700)
    partes = [(lzp.enc(T[:corte]), 0x2000), (lzp.enc(T[corte:]), 0x2000 + corte // 2), (lzp.enc(M.astype('<u2').tobytes()), 0x5800)]
    assert [lzp.dec(d) for d, _ in partes] == [T[:corte], T[corte:], M.astype('<u2').tobytes()] and len(T) <= 0x2000
    livre, cod = [CODIGO + 48, LIVRE2, 0], b''
    for k, (d, v) in enumerate(partes):
        o = livre[k] or livre[1] + len(partes[1][0]); assert set(r[o:o + len(d)]) <= {0xFF} and o >> 15 == o + len(d) - 1 >> 15, hex(o)
        r[o:o + len(d)] = d; bk = o >> 15 | 0x80
        cod += bytes([0xF4, bk, bk, 0xAB, 0xAB, 0xA2]) + (o & 0x7FFF | 0x8000).to_bytes(2, 'little') + b'\xA0' + v.to_bytes(2, 'little') + bytes.fromhex('22dca580')
    cod += b'\x6B'; assert len(cod) <= 48 and set(r[CODIGO:CODIGO + 48]) == {0xFF}; r[CODIGO:CODIGO + len(cod)] = cod
    a = bytes.fromhex('f4b5b5ababa23cd1a0005822dca580f4b1b1ababa2ecc6a0002022dca580'); assert r[CARGA:CARGA + 30] == a
    r[CARGA:CARGA + 30] = b'\x22' + (CODIGO | 0x808000).to_bytes(3, 'little') + bytes([0x80, 24]) + b'\xEA' * 24
    r[0x7FDC:0x7FE0] = bytes(4); c = sum(r) + 510 & 0xFFFF; r[0x7FDC:0x7FE0] = (c ^ 0xFFFF).to_bytes(2, 'little') + c.to_bytes(2, 'little')
    open(p, 'wb').write(r); print('game over', l, len(T) // 16, 'tiles,', [len(d) for d, _ in partes], 'bytes')

if __name__ == '__main__': main()
()
