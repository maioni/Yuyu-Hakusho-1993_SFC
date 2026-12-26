"""MSU-1 para o Yū Yū Hakusho (1993): música em PCM, com o SPC original de reserva.

uso: python3 tools/msu1/msu93.py entrada.sfc saida.sfc
Sem MSU-1 (ou sem a faixa .pcm) o jogo toca a música do SPC como sempre.

O jogo envia a música e depois vários bancos de sons, e só começa a tocar no comando cru 1 (~4 s depois).
Ganchos:
  $80:A447  envio de dados ao SPC (DB:Y)  ->  msu_up: cala o MSU-1; se for música (tabela do teste de som), guarda a faixa
  $80:A362  comando cru ao SPC            ->  msu_raw: 1 = tocar, 0 = parar, A2..AA = fade (também no MSU-1)
  $80:8293  NMI                           ->  passo do fade
Faixa MSU-1 = número da música no teste de som (1..28); 32 = Ending e 33 = abertura (não estão no teste de som).
29, 30 e 31 (logo inicial) não existem no CD: sem .pcm, tocam no SPC.
"""
import sys
BANK, ORG = 0xEC, 0x8000
FLAG, NEXT, BNK, PTR, VOL, STEP = (0x7FFE40 + 2 * i for i in range(6))
ONCE = {5, 23, 24, 25, 28, 29, 30, 31, 32, 33}    # não repetem
EXTRA = ((0xB6, 0xE148), (0xB6, 0xE252), (0xB8, 0x8000), (0xB9, 0x8000), (0xB6, 0xD868))   # músicas fora do teste de som
NTRACK = 28 + len(EXTRA)
TBL = (0x8B, 0xD8BF)                 # tabela do teste de som: ptr(2) banco(1) cmd(1)
FADE = (0x01E0, 0x0270, 0x0368, 0x0520, 0x1000)   # A2 A4 A6 A8 AA: volume/quadro (8.8), medido no jogo original
fo = lambda b, a: ((b & 0x7F) << 15) | (a & 0x7FFF)
le3 = lambda v: bytes([v & 255, (v >> 8) & 255, v >> 16])
L = lambda v: le3(v).hex()

class Asm:
    def __init__(s): s.code = bytearray(); s.lab = {}; s.fix = []
    def emit(s, h): s.code.extend(bytes.fromhex(h.replace(' ', '')))
    def br(s, op, name): s.fix.append((len(s.code), name)); s.code.extend([op, 0])
    def at(s, name): s.lab[name] = len(s.code)
    def adr(s, name): return BANK << 16 | (ORG + s.lab[name])
    def link(s):
        for pos, name in s.fix:
            d = s.lab[name] - (pos + 2); assert -128 <= d < 128, name
            s.code[pos + 1] = d & 255

def start(a, ok, fail):
    """X (16 bits) = faixa; entra com A/X de 16 bits, sai com A de 8 bits em ok/fail."""
    a.emit('e220')
    for r, c in ((0x2002, 'S'), (0x2003, '-'), (0x2004, 'M')):
        a.emit('af' + L(r) + f'c9{ord(c):02x}'); a.br(0xD0, fail)
    a.emit('c220 8a 8f042000 e220')
    a.at('wait'); a.emit('af002000 8940'); a.br(0xD0, 'wait')
    a.emit('8908'); a.br(0xD0, fail)                                        # faixa .pcm em falta
    a.emit('c220 a90000 8f' + L(STEP) + ' a900ff 8f' + L(VOL) + ' e220 a9ff 8f062000')
    a.emit('bf' + L(a.ctl - 1) + ' 8f072000 a901 8f' + L(FLAG)); a.br(0x80, ok)

def nmi(a):
    """Fade do MSU-1, um passo por quadro (no NMI, no lugar de LDA #0 / TCD)."""
    a.at('nmi'); a.emit('af' + L(STEP)); a.br(0xF0, 'nd')
    a.emit('af' + L(VOL) + ' 38 ef' + L(STEP)); a.br(0x90, 'ne')
    a.emit('8f' + L(VOL) + ' eb e220 8f062000 c220'); a.br(0x80, 'nd')
    a.at('ne'); a.emit('e220 a900 8f062000 8f072000 8f' + L(FLAG) + ' c220 a90000 8f' + L(STEP))
    a.at('nd'); a.emit('a90000 5b 6b')

def apply(r, a, hooks):
    a.link(); o = fo(BANK, ORG)
    assert not any(r[o:o + len(a.code)]), 'espaço do MSU-1 ocupado'
    r[o:o + len(a.code)] = a.code
    for adr, old, op, name in hooks:
        new = bytes([op]) + le3(a.adr(name)); o = fo(0x80, adr)
        assert r[o:o + 4] == bytes.fromhex(old), hex(adr)
        r[o:o + 4] = new
    return len(a.code)

def build(r):
    a = Asm(); emit, br, at = a.emit, a.br, a.at
    t = fo(*TBL)
    at('tab'); emit(''.join(r[t + 4 * i:t + 4 * i + 3].hex() for i in range(28)) + ''.join(p.to_bytes(2, 'little').hex() + f'{b:02x}' for b, p in EXTRA))
    at('ctl'); a.ctl = a.adr('ctl'); emit(''.join('01' if i + 1 in ONCE else '03' for i in range(NTRACK)))
    at('fade'); emit(''.join(v.to_bytes(2, 'little').hex() for v in FADE))
    tab, fade = a.adr('tab'), a.adr('fade')
    # --- msu_up (no lugar de PHP / SEP #$20 / LDA #$83)
    at('up'); emit('08 c230 48 da 5a 98 8f' + L(PTR) + ' 8b e220 68 c220 29ff00 8f' + L(BNK))
    emit('a20000 a00100')
    at('lp'); emit('bf' + L(tab) + ' cf' + L(PTR)); br(0xD0, 'nx')
    emit('bf' + L(tab + 2) + ' 29ff00 cf' + L(BNK)); br(0xD0, 'nx')
    emit('98 8f' + L(NEXT)); br(0x80, 'quiet')
    at('nx'); emit(f'e8 e8 e8 c8 c0{NTRACK + 1:02x}00'); br(0xD0, 'lp')
    at('quiet'); emit('e220 a900 8f072000 8f' + L(FLAG))
    emit('c230 7a fa 68 28 08 e220 a983 5c4ca480')                          # JML $80:A44C
    # --- msu_raw (no lugar de PHP / SEP #$20 / STA $2140 / PLP / RTL)
    at('raw'); emit('08 e220 c901'); br(0xF0, 'play')
    emit('c900'); br(0xF0, 'stop')
    emit('c9a2'); br(0x90, 'send')
    emit('c9ab'); br(0xB0, 'send')
    emit('c230 da 48 29fe00 38 e9a200 aa af' + L(FLAG) + ' 29ff00'); br(0xF0, 'nofd')
    emit('bf' + L(fade) + ' 8f' + L(STEP))
    at('nofd'); emit('68 fa e220')
    at('send'); emit('8f402100 28 6b')
    at('stop'); emit('48 a900 8f072000 8f' + L(FLAG) + ' 68'); br(0x80, 'send')
    at('play'); emit('c230 da af' + L(NEXT) + ' aa')
    start(a, 'pok', 'pno')
    at('pok'); emit('c230 fa 28 6b')                                       # o SPC não recebe o 1: fica calado
    at('pno'); emit('c230 fa e220 a901 8f402100 28 6b')
    nmi(a)
    return apply(r, a, ((0xA447, '08e220a9', 0x5C, 'up'), (0xA362, '08e2208f', 0x5C, 'raw'), (0x8293, 'a900005b', 0x22, 'nmi')))

if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read())
    print('MSU-1:', build(r), 'bytes em', hex(BANK))
    open(sys.argv[2], 'wb').write(r)
