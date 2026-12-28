#!/usr/bin/env python3
"""Bola do Rei Gan visível o voo todo (Yusuke, Genkai e o lutador do roteiro em $85:9144).
No original ela sai pela borda no quadro 73 de uma cena de 142, e a câmera segue pela arquibancada vazia.
Posição = 48 + v*t + a*t²/2. Original: v = -10, a = 0,25. Aqui: v = -6, a = 0,086, e a bola chega à borda no último quadro.
uso: patch_voo.py entrada.sfc saida.sfc"""
import sys

VOO = (0x186D1, 0x222CF, 0x29144)
VELHO, NOVO = bytes.fromhex('00f600004000'), bytes.fromhex('00fa00001600')
CAMADA = 0x186D1 + 26           # Yusuke: "04 10 00" desliga a camada da bola 88 quadros depois


def aplica(rom):
    b = bytearray(rom)
    for o in VOO:
        assert b[o:o + 6] == VELHO, hex(o)
        b[o:o + 6] = NOVO
    assert b[CAMADA:CAMADA + 3] == b'\x04\x10\x00'
    b[CAMADA + 1] = 0x11
    b[0x7FDC:0x7FE0] = b'\xff\xff\0\0'
    s = sum(b) & 0xFFFF
    b[0x7FDC:0x7FE0] = (s ^ 0xFFFF).to_bytes(2, 'little') + s.to_bytes(2, 'little')
    return bytes(b)


if __name__ == '__main__':
    open(sys.argv[2], 'wb').write(aplica(open(sys.argv[1], 'rb').read()))
