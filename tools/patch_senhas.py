"""1993: L / R do controle 1 preenche a senha anterior / seguinte (telas de senha da História e do Combate Livre).

História: os 11 códigos das fases, na ordem. Combate Livre: XXXXXXXX, BABABABA, YABAYABA.
A troca acontece ao soltar L ou R sozinho: L + R juntos continua movendo o mascote. O controle 2 não é lido aqui,
e a checagem original do L + R dele (modo super) continua igual.
Também corrige um erro da v2.0 a v3.1: o atalho dos personagens secretos (INICIAR com qualquer senha) valia para as duas
telas, e toda senha da História começava o jogo do zero. Agora ele só vale no Combate Livre, e lá não trava mais a seleção quando a senha é uma das três do jogo.
uso: python3 tools/patch_senhas.py rom.sfc   (altera no lugar; com ou sem MSU-1)"""
import sys

H = bytes.fromhex
le = lambda v, n: v.to_bytes(n, 'little')
BANCO = 0xF2
SENHA = 0x7EFFFA                    # 8 letras de 2 bits (A 0, B 1, X 2, Y 3), a 1ª nos bits baixos
VISTO = 0x7FFE38                    # WRAM sem uso: L/R vistos desde a última vez que os dois estavam soltos
letras = lambda v: ''.join('ABXY'[v >> 2 * i & 3] for i in range(8))


def tabela(r, lista):
    """Senhas aceitas pelo jogo: lista de ponteiros até 0, cada registro começa pelo código."""
    t = []
    while p := int.from_bytes(r[lista:lista + 2], 'little'):
        t.append(int.from_bytes(r[0x50000 + p:0x50002 + p], 'little')); lista += 2
    return t


def rotina(t, org):
    """A, X e Y em 16 bits. org = endereço da rotina no banco; a tabela vem logo depois do código."""
    fim2 = 2 * len(t) - 2
    def mont(tab):
        lda = b'\xbf' + le(tab, 2) + bytes([BANCO])
        troca = H('8550a2') + le(fim2, 2) + lda + b'\xcf' + le(SENHA, 3) + H('f004caca10f2')     # procura a senha atual
        troca += H('a550c91000f009caca100fa2') + le(fim2, 2) + H('800ae8e8e0') + le(fim2 + 2, 2) + H('9003a20000')
        troca += lda + b'\x8f' + le(SENHA, 3) + H('a920008d2802a90e008d3202a902008506')        # som, cursor em INICIAR
        solto = b'\xaf' + le(VISTO, 3) + H('48a90000') + b'\x8f' + le(VISTO, 3) + H('682930 00'.replace(' ', ''))
        solto += b'\xf0' + bytes([5 + len(troca)]) + H('c93000') + b'\xf0' + bytes([len(troca)]) + troca + b'\x6b'
        return H('a568293000f009') + b'\x0f' + le(VISTO, 3) + b'\x8f' + le(VISTO, 3) + b'\x6b' + solto
    n = len(mont(0))
    return mont(org + n) + b''.join(le(v, 2) for v in t)


def patch(r):
    hist = [v for v in tabela(r, 0x5D2C2) if v]                 # sem AAAAAAAA, que é a tela vazia
    livre = tabela(r, 0x5D38E)
    assert [letras(v) for v in livre] == ['XXXXXXXX', 'BABABABA', 'YABAYABA'] and len(hist) == 11, 'tabela inesperada'
    base = (BANCO & 0x7F) << 15; code = bytearray()

    def chama(corpo):
        o = 0x8000 + len(code); code.extend(corpo); return b'\x22' + le(o, 2) + bytes([BANCO])

    def troca(o, velho, novo):
        velho = H(velho); assert r[o:o + len(velho)] == velho, hex(o)
        r[o:o + len(velho)] = novo.ljust(len(velho), b'\xea')

    zera = H('9c3202a568293000f003a93000') + b'\x8f' + le(VISTO, 3) + b'\x6b'                   # L/R já apertado ao entrar não conta
    troca(0x5CFF8, '9c1c029c3202', chama(H('9c1c02') + zera))
    troca(0x5D069, '8d74029c3202', chama(H('8d7402') + zera))
    s = 0x8000 + len(code) + 3
    troca(0x5D08F, 'a6066202007ca7d09c1c0260', chama(H('9c1c02') + rotina(hist, s)) + H('a6067ca7d0'))
    troca(0x5D09B, '2058d3a6066202007ca7d060', chama(rotina(livre, 0x8000 + len(code))) + H('2058d3a6067ca7d0'))
    if r[0x5D1A4:0x5D1A7] == H('4ce5d1'):       # ROM com o atalho de tools/paletas/paletas93.py
        # $04 = 6 na tela da História: caminho original (procura a fase); senão volta em $8B:D1E5, o ramo do modo super
        # sem L + R no controle 2 o jogo põe $021C = 8 (recusado), que não existe nas tabelas de $8B:A4FC e $8B:BA75 e trava
        # a seleção de lutadores: troca pelo valor da própria senha (X 2, BABABABA 4, YABAYABA 6)
        valor = H('ad1c02c90800d01aa20200') + b'\xaf' + le(SENHA, 3) + H('c9aaaaf00ba20400c91111f003a206008e1c02')
        livre_ = valor + H('a9e4d183016b')
        c = H('a504c90600f0') + bytes([len(livre_)]) + livre_ + H('a900008ff8ff7e22d797802287d28b6b')
        troca(0x5D1A4, '4ce5d18ff8ff7e22d797802287d28b', chama(c) + H('8009'))
    assert not any(r[base:base + len(code)]), 'banco ocupado'
    r[base:base + len(code)] = code
    r[0x7FDC:0x7FE0] = H('ffff0000'); s = sum(r) & 0xFFFF
    r[0x7FDC:0x7FE0] = le(s ^ 0xFFFF, 2) + le(s, 2)
    return hist, livre


if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read())
    h, l = patch(r)
    print('senhas: História', *map(letras, h), '| Combate Livre', *map(letras, l))
    open(sys.argv[1], 'wb').write(r)
