"""Vozes a 16 kHz no próprio SPC (1993), junto com a música do MSU-1.

uso: python3 tools/msu1/msu93_voz.py rom_MSU-1.sfc saida.sfc      (entrada = saída da msu93.py)
As vozes vêm do arquivo .msu (mkvoz93.py), lido pela porta de dados $2001 enquanto a música toca.
.msu vazio ou sem MSU-1: tocam as vozes originais.

No original, as 16 vozes dos dois lutadores (4 kHz) ficam na memória do SPC ($6C00-$D3FF) durante a luta e o jogo
pede uma pelo número $10-$1F (ou $3E/$3F, versão curta da primeira) numa das portas 1 a 3. Aqui o pedido é trocado:
a voz é enviada para aquele espaço no tempo livre do quadro e começa a tocar depois de THR bytes.
Ganchos na CPU:
  $80:A447  envio de dados ao SPC   ->  banco  anota de quem são as vozes; música nova = nenhuma
  portas 1-3 (6 rotinas + $8B:D7F6)  ->  porta  pedido de voz vira envio; o resto segue igual
  $80:8E13  espera do quadro        ->  livre  envia blocos de 96 bytes
Programa do SPC (cópia em $E4:8000): recepção rápida em $1D00, chamada na espera do temporizador ($087C).
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import msu93
from msu93 import Asm, L, fo, le3
from mkvoz93 import bancos, HZS
ORG, V = 0x9000, 0x7FFE50
VAL, PEND, BNK, ALLOC, CUR, SL = V, V + 4, V + 8, V + 10, V + 12, V + 16          # SL: 3 x 16 bytes (estado, pos(4), falta, destino, enviado, taxa*2, reserva)
PT, T1, T2, T3, N, CNT, TK, SH, AD, DT = (V + 64 + 2 * i for i in (0, 1, 2, 3, 4, 5, 6, 7, 9, 10))
LF, BX, BV, NX, FB = V + 14, V + 88, V + 90, V + 92, V + 94
VN, PAR = V + 96, V + 98                                                           # por porta (de 16 em 16): número da voz; outras portas que pediram a mesma voz
BPF = [round(h * 9 / 16 / 60.0988) for h in HZS]                                   # bytes por quadro que cada taxa gasta
ESPERA, MINIMO = 8, 500                                                            # quadros de reserva para começar; reserva em que a voz que já toca passa na frente
INI, FIM = 0x6C00, 0xD400
CODE, SRC, ID = 0x1D00, 0x2C, 0x2E                                                 # SPC: código, 1ª amostra livre, efeito livre
SEQ = CODE + 0xA0

def spc(r):
    o = fo(0xB7, 0x8000); p = o
    while (l := int.from_bytes(r[p:p + 2], 'little')): p += 4 + l
    d = bytearray(r[o:p]); fim = bytes(r[p:p + 4])
    def w(ad, old, new):
        q = 0
        while True:
            l, a = struct.unpack('<HH', d[q:q + 4])
            if a <= ad < a + l and l > 0x100: break
            q += 4 + l
        q += 4 + ad - a; assert d[q:q + len(new)] == bytes.fromhex(old), hex(ad); d[q:q + len(new)] = new
    c = bytearray(); lab = {}; fix = []
    e = lambda h: c.extend(bytes.fromhex(h.replace(' ', '')))
    def br(h, n): e(h); fix.append((len(c), n)); c.append(0)
    def at(n): lab[n] = len(c)
    at('poll'); e('e4f4 68e7'); br('f0', 'rx'); e('ebfd'); br('f0', 'poll'); e('6f')
    at('rx'); e('8fe8f4'); at('w1'); e('78e9f4'); br('d0', 'w1'); e('baf5 da14 f8f7 8fe9f4 8d00')
    for t, u in (('e8', 'a'), ('e9', 'b')):
        at('w' + u); e(f'78{t}f4'); br('d0', 'w' + u); e(f'e4f5 d714 fc e4f6 d714 fc e4f7 d714 fc 8f{t}f4 1d'); br('f0', 'fim')
    br('2f', 'wa')
    at('fim'); e('e4f4 64f4'); br('d0', 'fim'); e('68e8'); br('f0', 'fim'); e('68e9'); br('f0', 'fim')
    e('ebf5cbf5 ebf6cbf6 ebf7cbf7 c4f4'); br('2f', 'poll')
    at('p0'); e('e4f4 64f4'); br('d0', 'p0'); e('68e7'); br('f0', 'pr'); e('5f8a09'); at('pr'); e('6f')      # comando na porta 0: ignora o pedido de recepção
    for q, n in fix: k = lab[n] - q - 1; assert -128 <= k < 128; c[q] = k & 255
    assert len(c) <= SEQ - CODE; c.extend(bytes(SEQ - CODE - len(c)))
    for i in range(3): e(f'edff e4 ec f3 f400 e10a e0{SRC + i:02x} 60 7f ad c8 00')
    while len(c) % 17: c.append(0)
    w(0x087C, 'ecfd00f0fb', b'\x3f' + CODE.to_bytes(2, 'little') + b'\0\0')
    w(0x095E, '3f8209', b'\x3f' + (CODE + lab['p0']).to_bytes(2, 'little'))
    ins = b''.join(bytes([SRC + i]) + bytes.fromhex('ffe0b80246') for i in range(3))                    # 16 kHz na mesma nota das vozes originais
    for ad, b in ((CODE, c), (0x1E00 + 6 * SRC, ins)): d += struct.pack('<HH', len(b), ad) + b
    d += fim; n = fo(0xE4, 0x8000); assert len(d) <= 0x8000 and not any(r[n:n + len(d)]); r[n:n + len(d)] = d
    q = fo(0x80, 0xA431); assert r[q:q + 8] == bytes.fromhex('f4b7b7ababa00080'); r[q:q + 3] = bytes.fromhex('f4e4e4')

def build(r):
    spc(r); a = Asm(); e, br, at = a.emit, a.br, a.at; bk = msu93.BANK
    longe = []
    def brl(n): e('82'); longe.append((len(a.code), n)); e('0000')
    def jsr(n): e('20'); longe.append((len(a.code), '!' + n)); e('0000')
    b16 = lambda v: f'{v & 255:02x}{v >> 8:02x}'
    B = bancos(r)
    at('tmus'); t = fo(*msu93.TBL)
    e(''.join(r[t + 4 * i:t + 4 * i + 3].hex() for i in range(28)) + ''.join(le3(b << 16 | p).hex() for b, p in msu93.EXTRA)); nm = 28 + len(msu93.EXTRA)
    at('tvoz'); e(''.join(le3(b << 16 | p).hex() for p, b, _ in B))
    tmus, tvoz = L(ORG + a.lab['tmus'] | bk << 16), L(ORG + a.lab['tvoz'] | bk << 16)
    mais = lambda h, k: L(int.from_bytes(bytes.fromhex(h), 'little') + k)
    # --- sinal: Z = 1 se o .msu tem as vozes (A 8 bits, X/Y 16)
    at('sinal')
    for reg, c in ((0x2002, 'S'), (0x2003, '-'), (0x2004, 'M')): e('af' + L(reg) + f'c9{ord(c):02x}'); br(0xD0, 'sf')
    e('c220 a90000 8f002000 8f022000 e220'); at('sw'); e('af002000'); br(0x30, 'sw')
    e(f'af012000 c9{ord("V"):02x}'); at('sf'); e('60')
    # --- banco (antes da rotina original): DB:Y = dados que vão para o SPC
    at('banco'); e('08 c230 48 da 5a 8b e220 68 8f' + L(T1) + ' a900 8f' + L(T1 + 1) + ' c220')
    e('a90000 8f' + L(VAL) + ' 8f' + L(VAL + 2) + ' 8f' + L(PEND) + ' 8f' + L(PEND + 2) + ' 3a 8f' + L(CUR) + ' 1a')
    for i in range(3): e('8f' + L(SL + 16 * i))
    e('a20000'); at('bm'); e('98 df' + tmus); br(0xD0, 'bn'); e('bf' + mais(tmus, 2) + ' 29ff00 cf' + L(T1)); br(0xF0, 'bmus')
    at('bn'); e('e8e8e8 e0' + b16(3 * nm)); br(0xD0, 'bm')
    e('a90100 8f' + L(T2) + ' a20000')
    at('bv'); e('bf' + mais(tvoz, 2) + ' 29ff00 cf' + L(T1)); br(0xD0, 'bw')
    e('98 df' + tvoz); br(0xF0, 'b1'); e('38 e90400 df' + tvoz); br(0xF0, 'b2')
    at('bw'); e('e8e8e8 af' + L(T2) + ' 1a 8f' + L(T2) + ' e0' + b16(3 * 19)); br(0xD0, 'bv'); br(0x80, 'bfim')
    at('bmus'); e('a90000 8f' + L(BNK)); br(0x80, 'bfim')
    at('b1'); e('a20000'); br(0x80, 'bx'); at('b2'); e('a20100')
    at('bx'); e('e220'); jsr('sinal'); br(0xD0, 'bfim'); e('af' + L(T2) + ' 9f' + L(BNK) + ' c220 a9' + b16(INI) + ' 8f' + L(ALLOC))
    at('bfim'); e('c230 7a fa 68 28'); e('5c' + le3(bk << 16 | 0).hex()); p_up = len(a.code) - 3
    # --- porta: pedido na porta 1, 2 ou 3 (A = número)
    for p in (1, 2, 3): at(f'p{p}'); e(f'08 c230 48 da 5a a9{p:02x}00'); brl('com')
    at('com'); e('8f' + L(PT) + ' 3a 0a0a0a0a 8f' + L(T3))              # T3 = (porta-1)*16
    e('a305 29ff00 c93e00'); br(0xD0, 'c1'); e('a91000'); at('c1'); e('c93f00'); br(0xD0, 'c2'); e('a91800')
    at('c2'); e('c91000'); br(0x90, 'n1'); e('c92000'); br(0xB0, 'n1')
    e('38 e91000 8f' + L(T1) + ' 4a4a4a aa bf' + L(BNK) + ' 29ff00'); br(0xF0, 'n1')
    e('3a 0a0a0a 8f' + L(T2) + ' af' + L(T1) + ' 290700 0f' + L(T2) + ' 8f' + L(T2) + ' a22000')
    at('g1'); e('bf' + L(SL)); br(0xF0, 'g2'); e('bf' + L(VN) + ' cf' + L(T2)); br(0xD0, 'g2'); e('8a cf' + L(T3)); br(0xF0, 'g2')
    e('af' + L(PT) + ' a8 a90000 38'); at('g3'); e('2a 88'); br(0xD0, 'g3'); e('1f' + L(PAR) + ' 9f' + L(PAR)); brl('mudo'); at('n1'); brl('norm')      # o jogo pede a mesma voz em duas portas: uma cópia só
    at('g2'); e('8a 38 e91000 aa'); br(0x10, 'g1'); e('af' + L(T2) + ' 0a0a0a 8f002000 a90000 8f022000 e220')
    at('cw'); e('af002000'); br(0x30, 'cw'); e(f'af012000 c9{ord("V"):02x}'); br(0xF0, 'c3')
    at('n0'); brl('norm')
    at('c3'); e('c220 af' + L(T3) + ' aa e220 af012000 290f 0a 9f' + L(SL + 12) + ' a900 9f' + L(SL + 13))
    for i in range(6): e('af012000 9f' + L(SL + 2 + i))
    e('c220 af' + L(ALLOC) + ' 18 7f' + L(SL + 6)); br(0xB0, 'cv'); e('c9' + b16(FIM + 1)); br(0x90, 'cd')
    at('cv'); e('a9' + b16(INI) + ' 8f' + L(ALLOC))
    at('cd'); e('af' + L(ALLOC) + ' 9f' + L(SL + 8) + ' 18 7f' + L(SL + 6) + ' 8f' + L(ALLOC))
    e('a90000 9f' + L(SL + 10) + ' 9f' + L(SL + 14) + ' 1a 9f' + L(SL) + ' a9ffff 8f' + L(CUR))
    e('af' + L(T2) + ' 9f' + L(VN) + ' a90000 9f' + L(PAR)); br(0x80, 'md')
    at('mudo'); e('af' + L(T3) + ' aa a90000 9f' + L(SL)); at('md'); e('af' + L(PT) + ' aa e220 a900'); br(0x80, 'cs')
    at('norm'); e('c220 af' + L(T3) + ' aa bf' + L(SL) + ' c90100'); br(0xD0, 'nk'); e('bf' + L(PAR)); br(0xD0, 'nk'); e('9f' + L(SL))      # outro som na porta: só desiste da voz que ainda não toca (a gêmea pode estar tocando)
    at('nk'); e('af' + L(PT) + ' aa e220 a305')
    at('cs'); e('9f402100 9f' + L(VAL) + ' a904 9f' + L(PEND) + ' c230 7a fa 68 28 6b')
    at('w0'); e('08 e220 8f402100 8f' + L(VAL) + ' 48 a904 8f' + L(PEND) + ' 68 28 6b')
    # --- livre: tempo livre do quadro (DB = $80, D = 0; volta com $0E != 0)
    at('livre'); e('c230 a20300 e220')
    at('lp'); e('bf' + L(PEND)); br(0xF0, 'ln'); e('3a 9f' + L(PEND) + ' bf402100 df' + L(VAL)); br(0xD0, 'ln'); e('a900 9f' + L(PEND))
    at('ln'); e('ca'); br(0x10, 'lp')
    e('a508 38 ef' + L(LF) + ' c908'); br(0x90, 'l8'); e('a908'); at('l8'); e('8f' + L(NX) + ' a508 8f' + L(LF) + ' a902 8f' + L(FB) + ' a900 8f' + L(NX + 1) + ' 8f' + L(FB + 1) + ' c220')
    e('a22000'); at('lr'); e('bf' + L(SL) + ' c90200'); br(0xD0, 'lt'); e('af' + L(NX) + ' a8'); br(0xF0, 'lt')      # gasta a reserva de cada voz tocando
    e('da bf' + L(SL + 12) + ' aa bf'); longe.append((len(a.code), '#tbpf')); e('000000'); e('8f' + L(T1) + ' fa')
    at('ls'); e('bf' + L(SL + 14) + ' 38 ef' + L(T1) + ' 9f' + L(SL + 14) + ' 88'); br(0xD0, 'ls')
    at('lt'); e('8a 38 e91000 aa'); br(0x10, 'lr')
    at('laco'); e('c230 a9ffff 8f' + L(BX) + ' 8f' + L(NX) + ' a9ff7f 8f' + L(BV) + ' a22000')
    at('es'); e('bf' + L(SL)); br(0xF0, 'ep'); e('4a'); br(0xB0, 'en')
    e('bf' + L(SL + 14) + ' 38 ef' + L(BV)); br(0x10, 'ep'); e('bf' + L(SL + 14) + ' 8f' + L(BV) + ' 8a 8f' + L(BX)); br(0x80, 'ep')
    at('en'); e('8a 8f' + L(NX))
    at('ep'); e('8a 38 e91000 aa'); br(0x10, 'es')
    e('a50e'); br(0xD0, 'cheio')
    e('af' + L(NX) + ' aa'); br(0x30, 'e2'); e('af' + L(BX)); br(0x30, 'vai0'); e(f'af' + L(BV) + ' 38 e9' + b16(MINIMO)); br(0x10, 'vai0')
    at('e2'); e('af' + L(BX) + ' aa'); br(0x10, 'vai0')
    br(0x80, 'nada')
    at('cheio'); jsr('forca'); br(0xB0, 'vaif')                                                         # quadro cheio: só manda se a voz for acabar
    at('sai'); e('6b')
    at('nada'); e('a50e'); br(0xF0, 'nada'); br(0x80, 'sai')
    at('lx'); brl('laco')
    at('vaif'); e('a90000'); br(0x80, 'v0')
    at('vai0'); e('a90100'); at('v0'); e('8f' + L(T2) + ' 9b e220 a20300'); at('vp'); e('bf' + L(PEND)); br(0xF0, 'vn'); e('bf402100 df' + L(VAL)); br(0xD0, 'lx')
    at('vn'); e('ca'); br(0x10, 'vp')
    e('af' + L(T2)); br(0xF0, 'linha'); e('ad3f21 ad3721 ad3d21 eb ad3d21 2901'); br(0xD0, 'linha'); e('eb c9d2'); br(0x90, 'linha'); e('c9e1'); br(0xB0, 'linha'); e('c230'); jsr('forca'); br(0x90, 'lx'); e('9b')
    at('linha'); e('bb c220 bf' + L(SL + 6) + ' c96000'); br(0x90, 'q1'); e('a96000'); at('q1'); e('8f' + L(N) + ' a00000')
    at('q2'); e('c8 38 e90300'); br(0xD0, 'q2')                                                         # Y = N / 3
    e('8a cf' + L(CUR)); br(0xF0, 'sk'); e('8f' + L(CUR) + ' bf' + L(SL + 2) + ' 8d0020 bf' + L(SL + 4) + ' 8d0220 e220')
    at('sb'); e('ad0020'); br(0x30, 'sb'); e('c220')
    at('sk'); e('bf' + L(SL + 8) + ' 8f' + L(AD)); jsr('abre'); br(0xB0, 'dados')
    e('c220 a90000 9f' + L(SL)); brl('laco')                                                            # o SPC não respondeu
    at('dados'); e('ad0120 8d4121 ad0120 8d4221 ad0120 8d4321 af' + L(TK) + ' 4901 8f' + L(TK) + ' 8d4021')
    at('dw'); e('cd4021'); br(0xD0, 'dw'); e('88'); br(0xD0, 'dados'); jsr('fecha')
    e('c220')
    for k, op in ((2, 0), (8, 0), (10, 0), (14, 0)): e('bf' + L(SL + k) + ' 18 6f' + L(N) + ' 9f' + L(SL + k))
    e('bf' + L(SL + 2) + ' cf' + L(N)); br(0xB0, 'sc'); e('bf' + L(SL + 4) + ' 1a 9f' + L(SL + 4)); at('sc')
    e('bf' + L(SL + 6) + ' 38 ef' + L(N) + ' 9f' + L(SL + 6) + ' 8f' + L(N))
    e('bf' + L(SL) + ' c90100'); br(0xD0, 'fv'); e('af' + L(N)); br(0xF0, 'toca'); jsr('pronta'); br(0x90, 'fv')
    at('toca'); jsr('inicio')
    at('fv'); e('bf' + L(SL) + ' c90200'); br(0xD0, 'fg'); e('bf' + L(PAR)); br(0xF0, 'fg'); jsr('gemea'); at('fg'); e('af' + L(N)); br(0xD0, 'fz'); e('9f' + L(SL)); at('fz'); brl('laco')
    at('pronta'); e('da bf' + L(SL + 12) + ' 48 bf' + L(SL + 10) + ' 8f' + L(T1) + ' fa af' + L(T1) + ' df'); longe.append((len(a.code), '#tesp')); e('000000'); e('fa 60')
    for n, t in (('tbpf', BPF), ('tesp', [ESPERA * b for b in BPF])): at(n); e(''.join(b16(v) for v in t))
    at('ttom'); e(''.join(f'{int(m):02x}{round(m % 1 * 256):02x}' for m in (h * 4096 / 32000 / 901.1 for h in HZS)))
    # C = 1 e X = voz se alguma que está tocando tem pouca reserva (até 2 blocos por quadro)
    at('forca'); e('af' + L(BX) + ' aa'); br(0x30, 'fn'); e('af' + L(BV) + ' 38 e9' + b16(MINIMO)); br(0x10, 'fn'); e('af' + L(FB)); br(0xF0, 'fn'); e('3a 8f' + L(FB) + ' 38 60'); at('fn'); e('18 60')
    # --- inicio: aponta a amostra e o efeito para a voz e pede o efeito
    at('inicio'); e('da bf' + L(SL + 8) + ' 38 ff' + L(SL + 10) + ' 8f' + L(DT) + ' 8f' + L(DT + 2) + ' a90200 9f' + L(SL) + ' da bf' + L(SL + 12) + ' aa bf'); longe.append((len(a.code), '#ttom')); e('000000'); e('8f' + L(BV) + ' fa')
    e('8a 4a4a4a4a aa 1a 8f' + L(PT) + ' 8a 0a 0a 18 69' + b16(0x1C00 + 4 * SRC) + ' 8f' + L(AD)); jsr('tres')
    e('c220 af' + L(PT) + ' 3a 0a 8f' + L(T1) + ' 0a 18 6f' + L(T1) + ' 69' + b16(0x1E00 + 6 * SRC + 4) + ' 8f' + L(AD) + ' af' + L(BV) + ' 8f' + L(DT) + ' af' + L(PT) + f' 18 69' + b16(SRC) + ' 8f' + L(DT + 2)); jsr('tres')   # tom da taxa (e a amostra do próximo instrumento, igual)
    e('c220 af' + L(PT) + ' 3a aa')
    e('bf'); longe.append((len(a.code), '#tseq')); e('000000'); e(' 29ff00 09' + b16(SEQ & 0xFF00) + ' 8f' + L(DT))
    e('af' + L(PT) + ' 3a eb 18 69' + b16(0xD404 + 2 * ID) + ' 8f' + L(AD)); jsr('tres')
    e(f'c220 af' + L(PT) + f' aa e220 a9{ID:02x} 9f402100 9f' + L(VAL) + ' a904 9f' + L(PEND) + ' c220 fa 60')
    at('gemea'); e('8f' + L(T1) + ' a90000 9f' + L(PAR) + ' 8f' + L(PT))
    at('gl'); e('af' + L(PT) + ' 1a 8f' + L(PT) + ' c90400'); br(0xF0, 'gf'); e('af' + L(T1) + ' 4a 8f' + L(T1)); br(0x90, 'gl')
    e('da 8a 4a4a4a4a aa bf'); longe.append((len(a.code), '#tseq')); e('000000'); e(' 29ff00 09' + b16(SEQ & 0xFF00) + ' 8f' + L(DT))
    e('af' + L(PT) + ' 3a eb 18 69' + b16(0xD404 + 2 * ID) + ' 8f' + L(AD)); jsr('tres')
    e(f'c220 af' + L(PT) + f' aa e220 a9{ID:02x} 9f402100 9f' + L(VAL) + ' a904 9f' + L(PEND) + ' c220 fa'); brl('gl')
    at('gf'); e('60')
    at('tseq'); e(''.join(f'{(SEQ + 16 * i) & 255:02x}' for i in range(3)))
    at('tres'); e('a00100'); jsr('abre'); br(0x90, 'tf')
    e('af' + L(DT) + ' 8d4121 af' + L(DT + 1) + ' 8d4221 af' + L(DT + 2) + ' 8d4321 af' + L(TK) + ' 4901 8d4021')
    at('tw'); e('cd4021'); br(0xD0, 'tw'); jsr('fecha'); at('tf'); e('60')
    # --- abre: AD = destino, Y = grupos de 3 bytes; C = 1 se o SPC respondeu; sai com A de 8 bits
    at('abre'); e('da c220 ad4021 8f' + L(SH) + ' ad4221 8f' + L(SH + 2) + ' e220 a9e7 8d4021 a20000 a9e8')
    at('a1'); e('cd4021'); br(0xF0, 'a2'); e('ca'); br(0xD0, 'a1'); e('af' + L(SH) + ' 8d4021 fa 18 60')
    at('a2'); e('af' + L(AD) + ' 8d4121 af' + L(AD + 1) + ' 8d4221 98 8d4321 a9e9 8f' + L(TK) + ' 8d4021')
    at('a3'); e('cd4021'); br(0xD0, 'a3'); e('fa 38 60')
    # --- fecha: devolve as portas como estavam
    at('fecha')                                                                                        # valor que o SPC ainda não leu (PEND) vale mais que o eco
    for q in (1, 2, 3, 0): e('af' + L(PEND + q) + ' f006 af' + L(VAL + q) + ' 8004 af' + L(SH + q) + f' 8d4{q}21')
    at('fw'); e('cd4021'); br(0xD0, 'fw'); e('60')
    # ligações
    for pos, n in list(a.fix):                                                                          # desvios curtos que não alcançam
        d = a.lab[n] - (pos + 2); assert -128 <= d < 128, (n, d)
    for pos, n in longe:
        if n[0] == '!': a.code[pos:pos + 2] = (ORG + a.lab[n[1:]]).to_bytes(2, 'little')
        elif n[0] == '#': a.code[pos:pos + 3] = le3(a.adr(n[1:]) - msu93.ORG + ORG)
        else: a.code[pos:pos + 2] = ((a.lab[n] - pos - 2) & 0xFFFF).to_bytes(2, 'little')
    a.link()
    h = fo(0x80, 0xA447); assert r[h] == 0x5C; a.code[p_up:p_up + 3] = r[h + 1:h + 4]
    adr = lambda n: le3(bk << 16 | ORG + a.lab[n]); r[h + 1:h + 4] = adr('banco')
    o = fo(bk, ORG); assert not any(r[o:o + len(a.code)]), 'espaço ocupado'; r[o:o + len(a.code)] = a.code
    def w(ad, old, new):
        q = fo(0x80, ad); assert r[q:q + len(new)] == bytes.fromhex(old), hex(ad); r[q:q + len(new)] = new
    for p, pts in ((1, (0xA37A, 0xA3C1)), (2, (0xA38F, 0xA3E2)), (3, (0xA3A0, 0xA3FF))):
        for ad in pts: w(ad, f'8f4{p}2100', b'\x22' + adr(f'p{p}'))
    w(0x8E13, 'a50ef0fc', b'\x22' + adr('livre'))
    q = fo(0x8B, 0xD7F6); assert r[q:q + 8] == bytes.fromhex('8f4221008f432100'); r[q:q + 8] = b'\x22' + adr('p2') + b'\x22' + adr('p3')      # teste de som (v4.7)
    q = fo(bk, msu93.ORG); n = 0
    while (q := r.find(bytes.fromhex('8f402100286b'), q, fo(bk, ORG))) >= 0: r[q:q + 4] = b'\x22' + adr('w0'); n += 1
    q = r.find(bytes.fromhex('8f402100286b'), fo(bk, msu93.ORG)); assert n == 2, n
    return len(a.code)

if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read())
    print('vozes no .msu:', build(r), 'bytes em $EC:9000')
    c = sum(r[:0x7FDC]) + 510 + sum(r[0x7FE0:]) & 0xFFFF; r[0x7FDC:0x7FE0] = (c ^ 0xFFFF).to_bytes(2, 'little') + c.to_bytes(2, 'little')
    open(sys.argv[2], 'wb').write(r)
