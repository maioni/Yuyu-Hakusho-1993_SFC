#!/usr/bin/env python3
"""1993 e 1994: quadro solto na troca de cena (o topo da cena velha com o resto preto, ex.: 1993, Kurama ↓+B).
O comando de máscara dos roteiros (22 e o irmão dele) escrevia $2123/$2125 na hora, mas a cena nova só entra quando o quadro fica pronto.
Agora, se a tela está sendo desenhada (linhas 16 a 224), o valor fica guardado e o NMI o aplica junto com o quadro.
Só 1993: na aura do Toguro (↑+B) a janela do círculo começa fechada; antes sobrava meia tela roxa por um quadro.
uso: patch_mascara.py rom.sfc   (depois do patch_motor; altera no lugar; não mexe na soma de verificação)"""
import sys
from patch_veloz import monta

H = bytes.fromhex
BASE = 0x3CC000                     # $F9:C000
R23, R25, FALTA = '3AFE7F', '3BFE7F', '3EFE7F'      # $7F:FE3A, sem uso no jogo nem no MSU-1 (que usa de FE40 em diante)
APLICA = f'AF{R23} 8D2321 AF{R25} 8D2521 A900 8F{FALTA}'
DECIDE = f'''AF3F2100 AF372100 AF3D2100 EB AF3D2100 2901 EB C220 C91000 90>ja C9E100 B0>ja E220 A901 8F{FALTA} 80>fim
 ja: E220 {APLICA}
 fim:'''
JOGOS = {1993: (0xC95C, 0x43C, 'D2E8'), 1994: (0x13D9A, 0x3D3, '')}


def aplica(r):
    jogo = 1993 if r[0xC97A:0xC97C] == H('29f0') else 1994
    a, nmi, fecha = JOGOS[jogo]
    aura = f'E0{fecha[2:]}{fecha[:2]} D0>nao A9FF 8D2621 A900 8D2721 nao:' if fecha else ''
    assert r[nmi] == 0x22, 'falta o patch_motor'
    partes = [(a, '8d2321290f8d2521', f'8F{R23} 290F 8F{R25} {aura} {DECIDE} 6B'),
              (a + 0x1E, '29f08d2521', f'29F0 8F{R25} 6B'),
              (a + 0x2B, '9c2321a910', f'A900 8F{R23} {DECIDE} A910 6B'),
              (nmi, bytes(r[nmi:nmi + 4]).hex(), f'AF{FALTA} F0>n {APLICA} n: 5C{bytes(r[nmi + 1:nmi + 4]).hex()}')]
    pos = BASE
    for o, v, fonte in partes:
        v = H(v)
        assert r[o:o + len(v)] == v, hex(o)
        cod = monta(fonte, 0x8000 + (pos & 0x7FFF))
        assert not any(r[pos:pos + len(cod)]), 'espaço ocupado'
        r[pos:pos + len(cod)] = cod
        r[o:o + len(v)] = b'\x22' + (0xF98000 + (pos & 0x7FFF)).to_bytes(3, 'little') + b'\xea' * (len(v) - 4)
        pos += len(cod)
    return pos - BASE


if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read())
    print('máscara:', aplica(r), 'bytes')
    open(sys.argv[1], 'wb').write(r)
