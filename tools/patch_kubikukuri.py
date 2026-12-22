#!/usr/bin/env python3
"""Legenda do letreiro vermelho 熱闘!激闘!! / 首くくり島!!! (abertura da ilha Kubikukuri, modo $10).
A tela e BG puro (nenhum sprite); a legenda vai em sprites 16x16 (fonte latina 8x16 da traducao, branco
com contorno preto, paleta de objeto 7): uma linha acima da frase de cima e outra abaixo da de baixo.
Gancho no passo $14 do modo $10 ($80:DA84, espera do letreiro), que roda a cada quadro depois do
montador de OAM. Tiles nos tiles de objeto livres $140-$19F (VRAM $6800, OBSEL base $4000).
uso: patch_kubikukuri.py <rom.sfc> <enUS|ptBR>"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import patch_headers as ph  # noqa: E402

BANK = 0xED                       # banco livre da ROM traduzida ($ED:8000 = arquivo 0x368000)
FLAG = 0x7FFE30                   # 1 = tiles ja enviados neste letreiro
TXT = {'ptBR': ('Luta ardente! Luta feroz!!', 'Ilha Kubikukuri!!!'),
       'enUS': ('Fierce fight! Furious fight!!', 'Hanging Neck Island!!!')}
Y = (68, 162)                     # topo de cada linha (letreiro: linhas 88-118 e 128-158)
T0 = 0x140                        # 1o tile de objeto
PAL = [0x0000, 0x7FFF, 0x0000] + [0] * 13   # cor 1 branco, cor 2 contorno preto


def fo(b, a):
    return ((b & 0x7f) << 15) | (a & 0x7fff)


def le(v, n=2):
    return bytes((v >> (8 * i)) & 255 for i in range(n))


def linha(txt):
    """pixels -> (lista de sprites 16x16 em 4bpp, n sprites)"""
    P, wd = ph.layout(txt, 0)
    n = (wd + 2 + 15) // 16
    assert n <= 16, (txt, wd)
    ox = (n * 16 - wd) // 2
    ink = {(x + ox, y) for x, y in P}
    edge = {(x + dx, y + dy) for x, y in ink for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - ink
    px = lambda x, y: 1 if (x, y) in ink else (2 if (x, y) in edge else 0)

    def tile(x0, y0):
        out = bytearray(32)
        for y in range(8):
            for x in range(8):
                c = px(x0 + x, y0 + y)
                for k in range(4):
                    if c >> k & 1:
                        out[(k // 2) * 16 + 2 * y + (k & 1)] |= 0x80 >> x
        return bytes(out)
    spr = [[tile(16 * i, 0), tile(16 * i + 8, 0), tile(16 * i, 8), tile(16 * i + 8, 8)] for i in range(n)]
    return spr, n


def main():
    rom = bytearray(open(sys.argv[1], 'rb').read())
    lang = sys.argv[2]
    # tiles: sprite global s -> tile T0 + 2*(s%8) + 32*(s//8) (16x16 = t, t+1, t+16, t+17)
    vram = bytearray(32 * 0x60)                       # tiles $140-$19F
    oam = []
    s = 0
    for li, txt in enumerate(TXT[lang]):
        spr, n = linha(txt)
        x0 = (256 - 16 * n) // 2
        for i in range(n):
            t = 2 * (s % 8) + 32 * (s // 8)
            for k, (dx, dy) in enumerate(((0, 0), (1, 0), (0, 16), (1, 16))):
                o = (t + dx + dy) * 32
                vram[o:o + 32] = spr[i][k]
            tt = T0 + t
            oam.append(bytes([x0 + 16 * i, Y[li], tt & 255, 0x30 | (7 << 1) | (tt >> 8)]))
            s += 1
    assert s <= 24, s
    oamb = b''.join(oam)
    pal = b''.join(le(c) for c in PAL)

    base = fo(BANK, 0x8000)
    assert all(x == 0 for x in rom[base:base + 0x4000]), 'banco $ED ocupado'
    code_at = 0x8000
    data_at = 0x8200
    d_vram, d_oam, d_pal = data_at, data_at + len(vram), data_at + len(vram) + len(oamb)
    f = le(FLAG, 3).hex()
    nb = len(oamb)
    hi = (s + 3) // 4                                  # bytes da tabela alta (tamanho grande)
    code = bytes.fromhex(''.join(x.replace(' ', '') for x in [
        'af' + f, 'd0 2b',                                  # tiles ja enviados? -> pula
        'e220 a901 8d1043 a918 8d1143 a980 8d1201 a9%02x 8d1443 a902 0488 c220' % BANK,
        'a9' + le(len(vram)).hex() + ' 8d1543 a90034 8dd200 a9' + le(d_vram).hex() + ' 8d1243',   # -> VRAM $6800
        'a90100 8f' + f,
        # esta tela desliga os sprites direto no PPU: liga de novo (valor que o jogo guarda em $9A)
        'e220 a59a 8d2c21 c220',
        # paleta de objeto 7 (buffer CGRAM $09E0) e pedido de envio
        'a21e00 bf' + le(d_pal).hex() + '%02x 9de009 ca ca 10f5' % BANK,
        'a9e001 c5bc b002 85bc a90002 c5be 9002 85be',
        # OAM: entradas 0..n-1 (buffer $0A00) e tabela alta (tamanho grande)
        'a2%02x00 bf' % (nb - 1) + le(d_oam).hex() + '%02x e220 9d000a c220 ca 10f2' % BANK,
        'e220 a900 a2%02x00 9d000c ca 10fa c220' % (hi - 1),     # tamanho pequeno: nesta tela o grande é 32x32
        # passo original: A/START avancam, senao conta o tempo ($10)
        'a570 898010 d009 c610 f005 a90000 18 6b',
        'a90000 8f' + f + ' 38 6b',
    ]))
    # o salto 'd0 2b' pula o envio dos tiles: calcula o deslocamento certo
    skip_to = code.index(bytes.fromhex('a21e00'))
    code = code[:4] + bytes([0xd0, skip_to - 6]) + code[6:]
    assert len(code) < data_at - code_at
    rom[base:base + len(code)] = code
    o = base + (data_at - 0x8000)
    rom[o:o + len(vram) + nb + len(pal)] = vram + oamb + pal
    # $80:DA84: JSR $D8C0 / BCS / DEC $10 / BEQ / RTS -> JSL legenda / BCS $DA8E / RTS
    o = fo(0x80, 0xda84)
    assert rom[o:o + 10] == bytes.fromhex('20c0d8b005c610f00160'), rom[o:o + 10].hex()
    rom[o:o + 7] = bytes([0x22]) + le(code_at) + bytes([BANK]) + bytes.fromhex('b00460')
    open(sys.argv[1], 'wb').write(rom)
    print('legenda Kubikukuri:', lang, s, 'sprites,', len(code), 'bytes de codigo')


if __name__ == '__main__':
    main()
