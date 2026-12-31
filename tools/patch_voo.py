#!/usr/bin/env python3
"""Bola do Rei Gan visível o voo todo (Yusuke, Genkai e Chu), Rei Gan do Yusuke de amarelo sem sumir no meio e lâmina do Jin visível até o fim.
No original ela sai pela borda no quadro 73 de uma cena de 142, e a câmera segue pela arquibancada vazia.
Posição = 48 + v*t + a*t²/2. Original: v = -10, a = 0,25. Aqui: v = -6, a = 0,086, e a bola chega à borda no último quadro.
uso: patch_voo.py entrada.sfc saida.sfc"""
import sys

VOO = (0x186D1, 0x222CF, 0x29144)
VELHO, NOVO = bytes.fromhex('00f600004000'), bytes.fromhex('00fa00001600')
CAMADA = 0x186D1 + 26           # Yusuke: "04 10 00" desliga a camada da bola 88 quadros depois


# Yusuke de amarelo ($83:9456): a bola cruza a tela, faz a curva e cresce até cobrir tudo. No meio o jogo ligava uma máscara na metade esquerda,
# contra o lixo que gira por ali; no Snes9x (libretro) o modo 7 com máscara à esquerda é desenhado deslocado: some a bola e aparece o lixo.
# Agora a máscara é desligada e o giro só começa quando a bola já está grande, e o lixo não chega à tela.
# O quadro com faixa branca e chão inclinado antes da bola também sumia daqui: a troca de máscara vinha 2 quadros antes de a cena nova carregar.
# Jin ($84:F6B4): a lâmina passava em 33 quadros de uma cena de 83.
OUTROS = [(0x19429, '04110022220162010050ff8002002800000040400040003c4000003e0008e8ff020006000a0000d0fff8ff021762018010ff80021d3ce0000854e0ff30000209',
           '041000020022220162010050ff802800000040400040003c4000003e0008e8ff020104110006000a0000d0fff8ff0216220000021d54e0ff300002093c380008'),
          (0x276B4, '3e8001f9ff06000400ff4000', '3e8001fdff068001a0ff0c00')]


def outros(b):
    for o, v, n in OUTROS:
        v, n = bytes.fromhex(v), bytes.fromhex(n)
        assert len(v) == len(n) and b[o:o + len(v)] in (v, n), hex(o)
        b[o:o + len(v)] = n


def aplica(rom):
    b = bytearray(rom)
    for o in VOO:
        assert b[o:o + 6] == VELHO, hex(o)
        b[o:o + 6] = NOVO
    assert b[CAMADA:CAMADA + 3] == b'\x04\x10\x00'
    b[CAMADA + 1] = 0x11
    outros(b)
    b[0x7FDC:0x7FE0] = b'\xff\xff\0\0'
    s = sum(b) & 0xFFFF
    b[0x7FDC:0x7FE0] = (s ^ 0xFFFF).to_bytes(2, 'little') + s.to_bytes(2, 'little')
    return bytes(b)


if __name__ == '__main__':
    open(sys.argv[2], 'wb').write(aplica(open(sys.argv[1], 'rb').read()))
