"""Paletas alternativas na seleção (1993): L/R alternam a paleta 1/2 do lutador sob o cursor (um contra um).

A paleta 2 é a variante que o jogo já usa no espelho (dois jogadores com o mesmo lutador):
flag $1012 (lutador da esquerda, $1000) / $1192 (direita, $1180) -> tabela $81:858C + 0x20.
Mesmo lutador com a mesma paleta: o da direita recebe a outra, como no original.
No modo história, as telas "Quem luta?" também aceitam L/R (só o lutador do jogador).
Com secretos=True: qualquer senha no Combate Livre libera todos os lutadores e o modo super
(o mesmo efeito de YABAYABA com L+R no controle 2), sem digitar código.

Uso: python3 tools/paletas/paletas93.py ROM_traduzida.sfc saida.sfc [--secretos] [--enUS]
"""
import os
import sys

BANK = 0xEE                     # banco livre ($EE:8000 = arquivo 0x370000)
VAR = 0x7FFE00                  # +p: paleta (0/1); +4+p: célula escolhida (p = 0 lista $024E, 2 lista $0258)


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
                pos += len(it) if isinstance(it, bytes) else (3 if it[0] == 'J' else 2)
        out = bytearray()
        for it in self.items:
            if isinstance(it, bytes):
                out += it
            elif it[0] == 'b':
                off = labels[it[2]] - (self.org + len(out) + 2)
                assert -128 <= off < 128, it
                out += bytes([it[1], off & 255])
            elif it[0] == 'J':
                out += b'\x4c' + le(labels[it[1]])
            elif it[0] == 'w':
                out += le(labels[it[1]])
        return bytes(out), labels


def L(name):
    return (':', name)


RETRATOS = 0x7F2B9                 # paletas de objeto 0-4 dos retratos da seleção
ATTR = [0x36] * 7 + [0x34, 0x38, 0x34, 0x36, 0x38, 0x38, 0x30, 0x36, 0x32, 0x36, 0x36]   # atributo dos objetos $04CB+$20k
TILE9 = [0x00, 0x08, 0x20, 0x28, 0x40, 0x48, 0x60, 0x68, 0x80, 0x88, 0xa0, 0xa8, 0xc0, 0xc8, 0xe0, 0xe8,
         0x100, 0x108]   # 1º tile (9 bits) das peças de cada retrato
CIANO = 0x7F80                     # moldura do Yusuke com a outra roupa
MOLDURA = 0x3BBF                   # moldura do retrato (cor 1, branca) em dourado claro: sinal da paleta 2


def w16(r, o):
    return r[o] | r[o + 1] << 8


def retratos_pal2(r):
    """paleta de cada retrato (células 0-17) com as cores da paleta 2 do lutador (tabela $81:858C, +$20);
    shortcut: usa o lutador da célula no modo normal (no modo BABABABA o Yusuke usa outra entrada)"""
    ch = lambda c: (c & 31, (c >> 5) & 31, (c >> 10) & 31)
    dist = lambda a, b: max(abs(x - y) for x, y in zip(ch(a), ch(b)))
    tbl = bytearray(18 * 32)
    for k in range(18):
        base = [w16(r, RETRATOS + 32 * ((ATTR[k] >> 1) & 7) + 2 * i) for i in range(16)]
        q = fo(r[0x858e + 3 * k], w16(r, 0x858c + 3 * k))
        n = [w16(r, q + 2 * i) for i in range(16)]
        al = [w16(r, q + 0x20 + 2 * i) for i in range(16)]
        new = list(base)
        for i in range(2, 16):
            j = min(range(1, 16), key=lambda j: dist(base[i], n[j]))
            if dist(base[i], n[j]) <= 2 and n[j] != al[j]:
                d = [x - y for x, y in zip(ch(base[i]), ch(n[j]))]
                c = [min(31, max(0, x + y)) for x, y in zip(ch(al[j]), d)]
                new[i] = c[0] | c[1] << 5 | c[2] << 10
        new[1] = MOLDURA
        tbl[32 * k:32 * k + 32] = b''.join(le(x) for x in new)
    return bytes(tbl)


def texto_placa(lang):
    """'Torneio' / 'Tourney' com a fonte da tradução, no formato dos nomes (8x2 tiles 2bpp, cor 1)"""
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
    import patch_headers as ph
    txt = 'Tourney' if lang == 'enUS' else 'Torneio'          # 'Tournament' passa de 64 px
    P, wd = ph.layout(txt, 0)
    assert wd <= 64, (txt, wd)
    P = {(a + (64 - wd) // 2, b) for a, b in P}
    out = bytearray(256)
    for t in range(16):
        r_, c_ = divmod(t, 8)
        for y in range(8):
            out[t * 16 + 2 * y] = sum(1 << (7 - x) for x in range(8) if (c_ * 8 + x, r_ * 8 + y) in P)
    return bytes(out)


def build(r, secretos=False, lang='ptBR'):
    a = Asm(0x8000)
    v, c = le(VAR, 3).hex(), le(VAR + 4, 3).hex()
    # ---- $8B:C4A6 (A = botões recém-apertados, ($50) = cursor, $52 = lista de destino; X/Y do chamador)
    a(L('lr'), '48 20', ('w', 'quest'), '68 48 293000', ('b', 0xd0, 'lrsim'), ('J', 'nada'))
    a(L('lrsim'),
      'da a552 c94e02', ('b', 0xf0, 'p0'), 'a20200', ('b', 0x80, 'px'))
    a(L('p0'), 'a20000')
    a(L('px'), 'b250 df' + c, ('b', 0xf0, 'mesma'),
      '9f' + c + ' a90000 9f' + v)                                   # célula nova: paleta 1
    # estado: bit 0 = paleta 2; bit 1 = Toguro 100% (só a célula $22, só com o segredo ativo)
    # Yusuke (célula 0): bit 1 = a outra roupa (uniforme / camiseta), sempre disponível
    a(L('mesma'), 'b250', ('b', 0xf0, 'quatro'), 'c92200', ('b', 0xd0, 'simples'), '20', ('w', 'seg'), ('b', 0xf0, 'simples'))
    a(L('quatro'), 'a303 892000', ('b', 0xd0, 'volta'), 'bf' + v + ' 1a', ('b', 0x80, 'qmask'))   # R avança, L volta
    a(L('volta'), 'bf' + v + ' 3a')
    a(L('qmask'), '290300', ('b', 0x80, 'guarda'))
    a(L('simples'), 'bf' + v + ' 490100')
    a(L('guarda'), '9f' + v, '20', ('w', 'qrest'), 'b250 20', ('w', 'pinta'), 'fa',
      'a552 c95802', ('b', 0xd0, 'gnp'), '20', ('w', 'replate'))
    a(L('gnp'),
      'ad7800 29cfff 8d7800 ad7000 29cfff 8d7000', ('J', 'nada'))                                        # o original não consome L/R: sem isto alterna a cada quadro
    # segredo ativo? ($7E:FFF8 = super/YABAYABA, ou $021C = 4 = BABABABA): A != 0
    a(L('seg'), 'aff8ff7e', ('b', 0xd0, 'segs'), 'ad1c02 490400', ('b', 0xf0, 'seg1'), 'a90000 60')
    a(L('seg1'), 'a90100')
    a(L('segs'), '60')
    a(L('nada'), '68 890008', ('b', 0xd0, 'dpad'), '5cabc48b')       # BIT #$0800 original
    a(L('dpad'), '5cc8c48b')
    # ---- pinta: A = célula, X = p; só um retrato por vez usa a paleta de objeto 5 (a única livre)
    # T_C = célula pintada + 2 (0 = nenhuma); T_A = atributo original; objeto do retrato em $04C0 + $10*célula
    tc, ta = le(0x7FFE0C, 3).hex(), le(0x7FFE0E, 3).hex()
    st4 = 'e220 9dcb04 9eca04 c220'                                   # atributo + base de tile 0
    a(L('pinta'), '48 da af' + tc, ('b', 0xf0, 'pnova'),
      '3a 3a 0a 0a 0a 0a aa af' + ta, st4, 'a90000 8f' + tc)              # devolve a anterior
    a(L('pnova'), 'a301 aa bf' + v, ('b', 0xf0, 'psai0'), 'a303', ('b', 0xd0, 'poutro'),
      'bf' + v + ' 290200', ('b', 0xf0, 'poutro'), ('J', 'pyus'))
    a(L('psai0'), ('J', 'psai'))
    a(L('poutro'), 'bf' + v + ' 290200', ('b', 0xf0, 'pnorm'), ('J', 'p100'))
    a(L('pnorm'), 'bf' + v, ('b', 0xf0, 'psai'),
      'a303 0a 0a 0a 0a aa bdcb04 29ff00 8f' + ta,
      'a303 0a 0a 0a 0a aa a0a009')
    a(L('pcp'), 'bf', ('w', 'rtbl'), bytes([BANK]), 'da bb 9f00007e fa e8 e8 c8 c8 8a 291f00', ('b', 0xd0, 'pcp'),
      'a9a001 c5bc', ('b', 0xb0, 'pd1'), '85bc')
    a(L('pd1'), 'a9c001 c5be', ('b', 0x90, 'pd2'), '85be')
    a(L('pd2'), 'a303 0a 0a 0a 0a aa af' + ta + ' 29f100 090a00', st4,
      'a303 1a 1a 8f' + tc)
    a(L('psai'), 'fa 68 60')
    # Toguro 100%: retrato de 1994 nos tiles livres $120 (VRAM $3200) e paleta 5 (normal ou bege)
    a(L('p100'), 'a303 0a 0a 0a 0a aa bdcb04 29ff00 8f' + ta,
      'a301 aa bf' + v + ' 290100 0a 0a 0a 0a 0a aa a0a009')
    a(L('p1cp'), 'bf', ('w', 'pal100'), bytes([BANK]), 'da bb 9f00007e fa e8 e8 c8 c8 c0c009', ('b', 0xd0, 'p1cp'),
      'a9a001 c5bc', ('b', 0xb0, 'p1d1'), '85bc')
    a(L('p1d1'), 'a9c001 c5be', ('b', 0x90, 'p1d2'), '85be')
    a(L('p1d2'), 'e220 a901 8d0043 a918 8d0143 a980 8d1001 a9' + '%02x' % BANK + ' 8d0443 a901 0488 c220',
      'a90003 8d0543 a90032 8dd000 a9', ('w', 'til100'), '8d0243',
      'a303 0a 0a 0a 0a aa af' + ta + ' 29f100 090a00 e220 9dcb04 a918 9dca04 c220',
      'a303 1a 1a 8f' + tc, ('J', 'psai'))
    # Yusuke com a outra roupa: o mesmo retrato com a moldura ciano, numa cor só dela (15) para não mudar os olhos.
    # Usa os tiles livres do Toguro 100% e a paleta 5; com a cor alternativa, também as cores do retrato dourado.
    a(L('pyus'), 'adcb04 29ff00 8f' + ta, 'bf' + v + ' 290100 0a 0a 0a 0a 0a aa a0a009')
    a(L('pycp'), 'bf', ('w', 'palyus'), bytes([BANK]), 'da bb 9f00007e fa e8 e8 c8 c8 c0c009', ('b', 0xd0, 'pycp'),
      'a9a001 c5bc', ('b', 0xb0, 'pyd1'), '85bc')
    a(L('pyd1'), 'a9c001 c5be', ('b', 0x90, 'pyd2'), '85be')
    a(L('pyd2'), 'a9', ('w', 'tilyus'), '8d0243',
      'e220 a901 8d0043 a918 8d0143 a980 8d1001 a9%02x 8d0443 a901 0488 c220' % BANK, 'a90003 8d0543 a90032 8dd000',
      'af' + ta + ' 29f000 090b00 e220 8dcb04 a920 8dca04 c220 a90200 8f' + tc, ('J', 'psai'))
    # baba: inverte o bit 1 com a senha BABABABA ($021C = 4), em que o Yusuke começa de camiseta
    a(L('baba'), '48 ad1c02 c90400', ('b', 0xd0, 'bab1'), '68 490200 60')
    a(L('bab1'), '68 60')
    # yusid: estado em $7F:FE12 -> A = lutador $00 (uniforme) ou $24 (camiseta)
    a(L('yusid'), 'af12fe7f 20', ('w', 'baba'), '290200', ('b', 0xf0, 'yus0'), 'a92400')
    a(L('yus0'), '60')
    # ---- $8B:ADDE (um contra um, depois de $1018/$1198): flags de paleta + regra do espelho
    a(L('conf'))
    a(L('c1'), 'ad4e02 cf' + le(VAR + 4, 3).hex(), ('b', 0xd0, 'c1x'), 'af' + le(VAR + 0, 3).hex(), ('b', 0x80, 'c1y'))
    a(L('c1x'), 'a90000')
    a(L('c1y'), '8f12fe7f ad4e02', ('b', 0xd0, 'c1t'), '20', ('w', 'yusid'), ('b', 0x80, 'c1i'))
    a(L('c1t'), 'c92200', ('b', 0xd0, 'c1f'), '20', ('w', 'seg'), ('b', 0xf0, 'c1f'),
      'af12fe7f 290200', ('b', 0xf0, 'c1n'), 'a92600', ('b', 0x80, 'c1i'))
    a(L('c1n'), 'a92200')
    a(L('c1i'), '8d1a10 8d1810')                                   # Toguro: normal ($22) ou 100% ($26)
    a(L('c1f'), 'af12fe7f 290100', ('b', 0xf0, 'c1z'), 'a9ffff', ('b', 0x80, 'c1w'))
    a(L('c1z'), 'a90000')
    a(L('c1w'), '8d1210')
    a(L('c2'), 'ad5802 cf' + le(VAR + 6, 3).hex(), ('b', 0xd0, 'c2x'), 'af' + le(VAR + 2, 3).hex(), ('b', 0x80, 'c2y'))
    a(L('c2x'), 'a90000')
    a(L('c2y'), '8f12fe7f ad5802', ('b', 0xd0, 'c2t'), '20', ('w', 'yusid'), ('b', 0x80, 'c2i'))
    a(L('c2t'), 'c92200', ('b', 0xd0, 'c2f'), '20', ('w', 'seg'), ('b', 0xf0, 'c2f'),
      'af12fe7f 290200', ('b', 0xf0, 'c2n'), 'a92600', ('b', 0x80, 'c2i'))
    a(L('c2n'), 'a92200')
    a(L('c2i'), '8d9a11 8d9811')                                   # Toguro: normal ($22) ou 100% ($26)
    a(L('c2f'), 'af12fe7f 290100', ('b', 0xf0, 'c2z'), 'a9ffff', ('b', 0x80, 'c2w'))
    a(L('c2z'), 'a90000')
    a(L('c2w'), '8d9211')
    # torneio (2ª escolha = célula da 1ª, a placa mostra "Torneio"): vale mesmo que o 1P use outra roupa ou o Toguro 100%
    a('aff8ff7e', ('b', 0xf0, 'cmpid'), 'ad0202', ('b', 0xd0, 'cmpid'), 'ad5802 cd4e02', ('b', 0xd0, 'cmpid'),
      'cf' + le(VAR + 6, 3).hex(), ('b', 0xd0, 'copia'), 'af' + le(VAR + 2, 3).hex(), ('b', 0xd0, 'cmpid'))
    a(L('copia'), 'ad1a10 8d9a11 ad1810 8d9811')
    a(L('cmpid'), 'ad9811 cd1810', ('b', 0xd0, 'fim'),
      'ad1210 49ffff 8d9211',                                        # mesmo lutador: o outro tom
      'ad5802 cf' + le(VAR + 6, 3).hex(), ('b', 0xd0, 'torn'), 'af' + le(VAR + 2, 3).hex(), ('b', 0xd0, 'fim'))
    a(L('torn'), 'ad9811 cd1810')                                    # Z=1: torneio do modo super (original)
    a(L('fim'), '6b')
    # ---- aviso do modo torneio: na 2ª escolha (lista $0258), com o modo super, o cursor sobre o mesmo lutador
    # da 1ª escolha mostra o retrato "?" (de 1994, tiles livres $160, paleta 3) = adversários sorteados.
    # L/R nessa célula (paleta 2) tira o aviso e a luta vira espelho normal.
    tq, tqa, tqo = le(0x7FFE14, 3).hex(), le(0x7FFE16, 3).hex(), le(0x7FFE18, 3).hex()
    a(L('quest'), 'da 5a a552 c95802', ('b', 0xd0, 'qoff'), 'aff8ff7e', ('b', 0xf0, 'qoff'),
      'ad0202', ('b', 0xd0, 'qoff'),                                   # torneio só no 1P vs CPU ($0202 = 0)
      'b250 cd4e02', ('b', 0xd0, 'qoff'), 'cf' + le(VAR + 6, 3).hex(), ('b', 0xd0, 'qon1'),
      'af' + le(VAR + 2, 3).hex(), ('b', 0xd0, 'qoff'))
    a(L('qon1'), ('J', 'qon'))
    a(L('qoff'), '20', ('w', 'qrest'))
    a(L('qend'), '7a fa 60')
    a(L('qon'), 'b250 1a 1a cf' + tq, ('b', 0xd0, 'qnew'), ('J', 'qend'))
    # $F0 e não $F1: com a camiseta o retrato já está nos tiles $1xx, e esse bit somado levava a outro desenho
    a(L('qnew'), '20', ('w', 'qrest'),
      'b250 0a 0a 0a 0a aa bdca04 8f' + tqa,
      'b250 aa bf', ('w', 'qofs'), bytes([BANK]), '8f' + tqo,
      'b250 0a 0a 0a 0a aa af' + tqa + ' 2900f0 090006 18 6f' + tqo + ' 9dca04',
      'e220 a901 8d0043 a918 8d0143 a980 8d1001 a9%02x 8d0443 a901 0488 c220' % BANK,
      'a90003 8d0543 a90036 8dd000 a9', ('w', 'tilq'), '8d0243',             # tiles -> VRAM $3600 (tile $160)
      'b250 1a 1a 8f' + tq,
      'e220 a901 8d1043 a918 8d1143 a980 8d1201 a9%02x 8d1443 a902 0488 c220' % BANK,
      'a90001 8d1543 a9807b 8dd200 a9', ('w', 'tilt'), '8d1243',          # texto -> VRAM $7B80 (BG tile $370)
      '20', ('w', 'replate'), ('J', 'qend'))
    a(L('qrest'), 'da af' + tq, ('b', 0xf0, 'qr1'), '3a 3a 0a 0a 0a 0a aa af' + tqa + ' 9dca04 a90000 8f' + tq,
      'a552 c95802', ('b', 0xd0, 'qr1'), '20', ('w', 'replate'))
    a(L('qr1'), 'fa 60')                                               # preserva X (o chamador usa X = p)
    # ---- placa do CPU: "Torneio" (bloco 20, BG tile $370) enquanto o aviso valer
    # tor: A != 0 se a 2ª escolha ($0248) está no lutador da 1ª ($024E), com modo super, 1P vs CPU, paleta 1
    a(L('tor'), 'aff8ff7e', ('b', 0xf0, 'tor0'), 'ad0202', ('b', 0xd0, 'tor0'), 'ad4802 cd4e02', ('b', 0xd0, 'tor0'),
      'cf' + le(VAR + 6, 3).hex(), ('b', 0xd0, 'tor1'), 'af' + le(VAR + 2, 3).hex(), ('b', 0xd0, 'tor0'))
    a(L('tor1'), 'a90100 60')
    a(L('tor0'), 'a90000 60')
    # $8B:BB43 (cálculo do tile da placa): troca pelo bloco do texto na placa do CPU
    a(L('pnm'), '0a 0a 0a 18 693022 48 a552 c92824', ('b', 0xd0, 'pn0'), '20', ('w', 'tor'), ('b', 0xf0, 'pn0'),
      '68 a97023 6b')
    a(L('pn0'), '68 6b')
    # replate: redesenha já a placa do CPU (mesma conta de $8B:BB30) e pede o envio do mapa (canal 3)
    a(L('replate'), 'da 5a ad4802 aa bfe5a58b a8 b90000 aa bd1800', ('b', 0x10, 'rp1'), 'a95023', ('b', 0x80, 'rp2'))
    a(L('rp1'), '0a 0a 0a 18 693022')
    a(L('rp2'), '48 20', ('w', 'tor'), ('b', 0xf0, 'rp3'), '68 a97023 48')
    a(L('rp3'), '68 a20000')
    a(L('rpl'), '9f28247e 48 18 690800 9f68247e 68 1a e8 e8 e01000', ('b', 0xd0, 'rpl'),
      'e220 a901 8d3043 a918 8d3143 a980 8d1601 a97e 8d3443 a908 0488 c220',
      'a98000 8d3543 a90024 8d3243 a9405d 8dd600 7a fa 60')
    # ---- tela de VS ($8B:AE64/AE8A): o original só previa a paleta 2 no espelho (copia o retrato da esquerda)
    # $8B:AED5 (passo seguinte aos retratos): copia as cores alternativas do próprio lutador para a paleta
    # do retrato (pal 0 = esquerda, pal 1 = direita); fonte = $8B:B919[slot] -> [end16][banco] + $20
    a(L('vsc'), 'a540 48 a542 48',
      'ad1210', ('b', 0xf0, 'vs2'), 'ad1810 a00009 20', ('w', 'cp'))
    a(L('vs2'), 'ad9211', ('b', 0xf0, 'vs3'), 'ad9811 cd1810', ('b', 0xf0, 'vs3'),
      'ad9811 a02009 20', ('w', 'cp'))
    a(L('vs3'), 'a90001 c5bc', ('b', 0xb0, 'vs4'), '85bc')
    a(L('vs4'), 'a94001 c5be', ('b', 0x90, 'vs5'), '85be')
    a(L('vs5'), '68 8542 68 8540 a01a03 a25592 6b')
    a(L('cp'), '5a aa bf19b98b aa bf00008b 18 692000', ('b', 0x80, 'cp2'))
    a(L('cp0'), '5a aa bf19b98b aa bf00008b')                         # cores normais
    a(L('cp2'), '8540 bf02008b 29ff00 8542 fa a00000')
    a(L('cpl'), 'b740 9f00007e e8 e8 c8 c8 c02000', ('b', 0xd0, 'cpl'), '60')
    # ---- modo história, telas "Quem luta?" ($8B:B3F6): L/R alternam as cores do lutador sob o cursor
    # T_H = 0/FFFF: escolha em curso; vai para $1012 ao confirmar e volta a 0 ao mover, confirmar ou abrir a tela
    th = le(0x7FFE1A, 3).hex()
    a(L('hent'), 'a90000 8f' + th + ' a90200 8506 9c4a02 6b')
    a(L('hlr'), 'ad7800 893000', ('b', 0xd0, 'hlr1'))
    a(L('hmv'), 'ad7800 890003', ('b', 0xf0, 'hfim'), 'a90000 8f' + th)
    a(L('hfim'), 'ad7800 890002 6b')                                   # LDA $0078 / BIT #$0200 originais
    a(L('hlr1'), 'ad7800 29cfff 8d7800 ad7000 29cfff 8d7000',
      'bd1800', ('b', 0xd0, 'hmv'),                                    # retrato escurecido (já lutou): não muda
      'af' + th + ' 49ffff 8f' + th + ' 20', ('w', 'hpin'), ('b', 0x80, 'hmv'))
    a(L('hpin'), 'da 5a a540 48 a542 48 af' + th + ' f00b ad1810 a00009 20', ('w', 'cp'), ('b', 0x80, 'hcg'),
      'ad1810 a00009 20', ('w', 'cp0'))
    a(L('hcg'), 'a90001 c5bc', ('b', 0xb0, 'hc1'), '85bc')
    a(L('hc1'), 'a92001 c5be', ('b', 0x90, 'hc2'), '85be')
    a(L('hc2'), '68 8542 68 8540 7a fa 60')
    # confirmar passa por $8B:B481, que recarrega as cores normais: pinta de novo
    a(L('hok'), '20', ('w', 'hpin'), 'af' + th + ' 8d1210 a90000 8f' + th + ' 9c0610 6b')
    a(L('vsq'), 'ad9211', ('b', 0xf0, 'vsz'), 'ad9811 cd1810', ('b', 0xd0, 'vsz'),
      'a90100 6b')                                                   # mesmo lutador: caminho do espelho (Z=0)
    a(L('vsz'), 'ad9811 cd9811 6b')                                  # retrato próprio: A=$1198, Z=1
    a(L('rtbl'), retratos_pal2(r))
    t100 = open(os.path.join(os.path.dirname(__file__), 'toguro100_retrato94.bin'), 'rb').read()
    a(L('til100'), t100[:0x300], L('pal100'), t100[0x300:])
    a(L('tilyus'), open(os.path.join(os.path.dirname(__file__), 'yusuke_retrato93.bin'), 'rb').read())
    pn = RETRATOS + 32 * ((ATTR[0] >> 1) & 7)
    a(L('palyus'), bytes(r[pn:pn + 30]) + le(CIANO), retratos_pal2(r)[:30] + le(CIANO))
    a(L('tilt'), texto_placa(lang))
    a(L('tilq'), open(os.path.join(os.path.dirname(__file__), 'aleatorio_retrato94.bin'), 'rb').read())
    a(L('qofs'), b''.join(le(0x160 - t) for t in TILE9))
    code, lab = a.build()

    base = fo(BANK, 0x8000)
    assert all(x == 0 for x in r[base:base + len(code)]), 'banco $EE ocupado'
    r[base:base + len(code)] = code
    o = fo(0x8b, 0xc4a6)
    assert r[o:o + 5] == bytes.fromhex('890008d01d')
    r[o:o + 5] = bytes([0x5c]) + le(lab['lr']) + bytes([BANK]) + b'\xea'
    o = fo(0x8b, 0xbb43)
    assert r[o:o + 7] == bytes.fromhex('0a0a0a18693022')
    r[o:o + 7] = bytes([0x22]) + le(lab['pnm']) + bytes([BANK]) + b'\xea' * 3
    o = fo(0x8b, 0xadde)
    assert r[o:o + 8] == bytes.fromhex('cd1810d021ce9211')
    r[o:o + 8] = bytes([0x22]) + le(lab['conf']) + bytes([BANK]) + bytes.fromhex('d020eaea')
    o = fo(0x8b, 0xaed5)
    assert r[o:o + 6] == bytes.fromhex('a01a03a25592')
    r[o:o + 6] = bytes([0x22]) + le(lab['vsc']) + bytes([BANK]) + b'\xea\xea'
    o = fo(0x8b, 0xae93)
    assert r[o:o + 8] == bytes.fromhex('ad9211d01dad9811')
    r[o:o + 8] = bytes([0x22]) + le(lab['vsq']) + bytes([BANK]) + bytes.fromhex('d01ceaea')
    for addr, orig, alvo in ((0xb3e2, 'a9020085069c4a02', 'hent'), (0xb439, 'ad7800890002', 'hlr'),
                             (0xb4cd, '9c12109c0610', 'hok')):
        o, orig = fo(0x8b, addr), bytes.fromhex(orig)
        assert r[o:o + len(orig)] == orig, hex(addr)
        r[o:o + len(orig)] = (bytes([0x22]) + le(lab[alvo]) + bytes([BANK])).ljust(len(orig), b'\xea')
    if secretos:
        # $8B:D1A4 (INICIAR no Combate Livre): vai direto ao ramo do código YABAYABA+L+R
        # ($7E:FFF8 = FFFF, $021A = $12: todos os lutadores) qualquer que seja a senha
        o = fo(0x8b, 0xd1a4)
        assert r[o:o + 7] == bytes.fromhex('a900008ff8ff7e')
        r[o:o + 3] = bytes.fromhex('4ce5d1')
        # o modo super continua a apagar-se depois de uma luta normal ($8B:AE04), como no original:
        # $81:8E89 usa a mesma flag no fim da luta para seguir no torneio
        seg = lab['seg'] - 0x8000 + base
        r[seg:seg + 4] = bytes.fromhex('a90100 60')                  # Toguro 100% sempre disponível
    return r


if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read())
    open(sys.argv[2], 'wb').write(build(r, secretos='--secretos' in sys.argv,
                                        lang='enUS' if '--enUS' in sys.argv else 'ptBR'))
