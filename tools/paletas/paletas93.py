"""Paletas alternativas na seleção (1993): L/R alternam a paleta 1/2 do lutador sob o cursor (um contra um).

A paleta 2 é a variante que o jogo já usa no espelho (dois jogadores com o mesmo lutador):
flag $1012 (lutador da esquerda, $1000) / $1192 (direita, $1180) -> tabela $81:858C + 0x20.
Mesmo lutador com a mesma paleta: o da direita recebe a outra, como no original.
Com secretos=True: qualquer senha no Combate Livre libera todos os lutadores e o modo super
(o mesmo efeito de YABAYABA com L+R no controle 2), sem digitar código.

Uso: python3 tools/paletas/paletas93.py ROM_traduzida.sfc saida.sfc [--secretos]
"""
import sys

BANK = 0xEE                     # banco livre ($EE:8000 = arquivo 0x370000)
VAR = 0x7FF000                  # +p: paleta (0/1); +4+p: célula escolhida (p = 0 lista $024E, 2 lista $0258)


def fo(b, a):
    return ((b & 0x7f) << 15) | (a & 0x7fff)


def le(v, n=2):
    return bytes((v >> (8 * i)) & 255 for i in range(n))


class Asm:
    def __init__(self, org):
        self.org, self.items = org, []

    def __call__(self, *xs):
        for x in xs:
            self.items.append(bytes.fromhex(x.replace(' ', '')) if isinstance(x, str) else x)
        return self

    def build(self):
        pos, labels = self.org, {}
        for it in self.items:
            if isinstance(it, tuple) and it[0] == ':':
                labels[it[1]] = pos
            else:
                pos += len(it) if isinstance(it, bytes) else 2
        out = bytearray()
        for it in self.items:
            if isinstance(it, bytes):
                out += it
            elif it[0] == 'b':
                off = labels[it[2]] - (self.org + len(out) + 2)
                assert -128 <= off < 128, it
                out += bytes([it[1], off & 255])
        return bytes(out), labels


def L(name):
    return (':', name)


def build(r, secretos=False):
    a = Asm(0x8000)
    v, c = le(VAR, 3).hex(), le(VAR + 4, 3).hex()
    # ---- $8B:C4A6 (A = botões recém-apertados, ($50) = cursor, $52 = lista de destino; X/Y do chamador)
    a(L('lr'), '48 293000', ('b', 0xf0, 'nada'),
      'da a552 c94e02', ('b', 0xf0, 'p0'), 'a20200', ('b', 0x80, 'px'))
    a(L('p0'), 'a20000')
    a(L('px'), 'b250 df' + c, ('b', 0xf0, 'mesma'),
      '9f' + c + ' a90000 9f' + v)                                   # célula nova: paleta 1
    a(L('mesma'), 'bf' + v + ' 490100 9f' + v, 'fa')                 # alterna 1 <-> 2
    a(L('nada'), '68 890008', ('b', 0xd0, 'dpad'), '5cabc48b')       # BIT #$0800 original
    a(L('dpad'), '5cc8c48b')
    # ---- $8B:ADDE (um contra um, depois de $1018/$1198): flags de paleta + regra do espelho
    a(L('conf'), 'ad4e02 cf' + c, ('b', 0xd0, 'e0'), 'af' + v, ('b', 0xf0, 'e0'), 'a9ffff', ('b', 0x80, 'e1'))
    a(L('e0'), 'a90000')
    a(L('e1'), '8d1210', 'ad5802 cf' + le(VAR + 6, 3).hex(), ('b', 0xd0, 'd0'),
      'af' + le(VAR + 2, 3).hex(), ('b', 0xf0, 'd0'), 'a9ffff', ('b', 0x80, 'd1'))
    a(L('d0'), 'a90000')
    a(L('d1'), '8d9211 ad9811 cd1810', ('b', 0xd0, 'fim'),
      'ad1210 49ffff 8d9211 ad9811 cd1810')                          # mesmo lutador: o outro tom
    a(L('fim'), '6b')
    code, lab = a.build()

    base = fo(BANK, 0x8000)
    assert all(x == 0 for x in r[base:base + len(code)]), 'banco $EE ocupado'
    r[base:base + len(code)] = code
    o = fo(0x8b, 0xc4a6)
    assert r[o:o + 5] == bytes.fromhex('890008d01d')
    r[o:o + 5] = bytes([0x5c]) + le(lab['lr']) + bytes([BANK]) + b'\xea'
    o = fo(0x8b, 0xadde)
    assert r[o:o + 8] == bytes.fromhex('cd1810d021ce9211')
    r[o:o + 8] = bytes([0x22]) + le(lab['conf']) + bytes([BANK]) + bytes.fromhex('d020eaea')
    if secretos:
        # $8B:D1A4 (INICIAR no Combate Livre): vai direto ao ramo do código YABAYABA+L+R
        # ($7E:FFF8 = FFFF, $021A = $12: todos os lutadores) qualquer que seja a senha
        o = fo(0x8b, 0xd1a4)
        assert r[o:o + 7] == bytes.fromhex('a900008ff8ff7e')
        r[o:o + 3] = bytes.fromhex('4ce5d1')
    return r


if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read())
    open(sys.argv[2], 'wb').write(build(r, secretos='--secretos' in sys.argv))
