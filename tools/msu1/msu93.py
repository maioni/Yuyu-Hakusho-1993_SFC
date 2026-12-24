"""MSU-1 para o Yū Yū Hakusho (1993): música em PCM de qualidade de CD, com o SPC original de reserva.

uso: python3 tools/msu1/msu93.py entrada.sfc saida.sfc
Sem MSU-1 (ou sem a faixa .pcm) o jogo toca a música do SPC como sempre.

O driver do 1993 começa a tocar sozinho quando acaba de receber a música ($80:A447 -> $80:A471).
Ganchos:
  $80:A447  envio da música (DB:Y = dados)  ->  JML msu_up: acha a faixa pela tabela do teste de som
  $80:A46B  JSL $80:A471 (fim do envio)      ->  JSL msu_go: com faixa MSU-1, manda 0 ao SPC (silêncio) e toca o PCM
  $80:A362  comando cru ao SPC; 0 = parar, 1 = tocar ->  JML msu_raw: 0 para também o MSU-1; 1 não toca o SPC com MSU-1
  $80:A326  comando ao SPC (81/82 = recomeçar) ->  JML msu_c26: com MSU-1 a tocar, não recomeça o SPC
  $80:A343  comando com $C4 (84/85 = tocar)   ->  JML msu_cmd: com MSU-1 a tocar, não manda tocar no SPC
Faixa MSU-1 = número da música no teste de som (1..28).
"""
import sys
BANK, ORG = 0xEC, 0x8000
FLAG, NEXT, BNK, PTR = 0x7FFE40, 0x7FFE42, 0x7FFE44, 0x7FFE46
ONCE = {5, 23, 24, 25, 28}           # vinhetas curtas que não repetem
NTRACK = 28
TBL = (0x8B, 0xD8BF)                 # tabela do teste de som: ptr(2) banco(1) cmd(1)
fo = lambda b, a: ((b & 0x7F) << 15) | (a & 0x7FFF)
le3 = lambda v: bytes([v & 255, (v >> 8) & 255, v >> 16])
L = lambda v: le3(v).hex()

def build(r):
    code = bytearray(); lab = {}; fix = []
    here = lambda: BANK << 16 | (ORG + len(code))
    def emit(h): code.extend(bytes.fromhex(h.replace(' ', '')))
    def br(op, name): fix.append((len(code), name)); code.extend([op, 0])
    t = fo(*TBL)
    tab = here(); emit(''.join(r[t + 4 * i:t + 4 * i + 3].hex() for i in range(NTRACK)))
    ctl = here(); emit(''.join('01' if i + 1 in ONCE else '03' for i in range(NTRACK)))
    msu = lambda miss: (emit('af022000 c953'), br(0xD0, miss), emit('af032000 c92d'), br(0xD0, miss),
                        emit('af042000 c94d'), br(0xD0, miss))
    # --- msu_up (no lugar de "PHP SEP#20 LDA #$83" em $80:A447)
    lab['up'] = here()
    emit('08 c230 48 da 5a 98 8f' + L(PTR) + ' 8b e220 68 c220 29ff00 8f' + L(BNK))
    emit('a90000 8f' + L(NEXT) + ' a20000 a00100')
    lab['lp'] = len(code)
    emit('bf' + L(tab) + ' cf' + L(PTR)); br(0xD0, 'nx')
    emit('bf' + L(tab + 2) + ' 29ff00 cf' + L(BNK)); br(0xD0, 'nx')
    emit('98 8f' + L(NEXT)); br(0x80, 'fim')
    lab['nx'] = len(code)
    emit('e8 e8 e8 c8 c0' + f'{NTRACK + 1:02x}00'); br(0xD0, 'lp')
    lab['fim'] = len(code)
    emit('7a fa 68 28 08 e220 a983 5c4ca480')                                # JML $80:A44C
    # --- msu_go (no lugar de JSL $80:A471 em $80:A46B)
    lab['go'] = here()
    emit('2271a480 08 c230 48 da af' + L(NEXT)); br(0xF0, 'nomsu')
    emit('e220'); msu('nomsu')
    emit('c220 af' + L(NEXT) + ' 8f042000 e220')
    lab['wait'] = len(code)
    emit('af002000 8940'); br(0xD0, 'wait')
    emit('8908'); br(0xD0, 'nomsu')
    emit('a9ff 8f062000 c220 af' + L(NEXT) + ' 3a aa e220 bf' + L(ctl) + ' 8f072000')
    emit('a901 8f' + L(FLAG) + ' a900 8f402100')                         # SPC em silêncio (comando 0)
    lab['ack'] = len(code)
    emit('cf402100'); br(0xD0, 'ack'); br(0x80, 'out')                    # espera o SPC confirmar
    lab['nomsu'] = len(code)
    emit('e220 af' + L(FLAG)); br(0xF0, 'out')
    emit('a900 8f072000 8f' + L(FLAG))
    lab['out'] = len(code)
    emit('c230 fa 68 28 6b')
    # --- msu_raw (no lugar de $80:A362: PHP SEP#20 STA $2140 PLP RTL)
    lab['raw'] = here()
    emit('08 e220 c901'); br(0xD0, 'r0')                                  # 1 = tocar: com MSU-1 a tocar, fica no MSU-1
    emit('48 af' + L(FLAG)); br(0xF0, 'r1')
    emit('68 28 6b')
    lab['r1'] = len(code)
    emit('68')
    lab['r0'] = len(code)
    emit('8f402100 c900'); br(0xD0, 'rr')
    emit('48 af' + L(FLAG)); br(0xF0, 'r2')
    emit('a900 8f072000 8f' + L(FLAG))
    lab['r2'] = len(code)
    emit('68')
    lab['rr'] = len(code)
    emit('28 6b')
    # --- msu_cmd (no lugar de $80:A343: PHP SEP#20 STA $C4 ...): com MSU-1 a tocar, 84/85 (tocar) não vão ao SPC
    lab['cmd'] = here()
    emit('08 e220 85c4 48 af' + L(FLAG)); br(0xF0, 'cgo')
    emit('68 48 c984'); br(0xF0, 'cskip')
    emit('c985'); br(0xF0, 'cskip')
    lab['cgo'] = len(code)
    emit('68 5c48a380')                                                    # JML $80:A348 (XBA ... envia)
    lab['cskip'] = len(code)
    emit('68 28 6b')
    # --- msu_c26 (no lugar de $80:A326): com MSU-1 a tocar, 81/82 (recomeçar a música, mono/estéreo) não vão ao SPC
    lab['c26'] = here()
    emit('08 e220 48 af' + L(FLAG)); br(0xF0, 'dgo')
    emit('68 48 c981'); br(0xF0, 'dskip')
    emit('c982'); br(0xF0, 'dskip')
    lab['dgo'] = len(code)
    emit('68 eb 5c2aa380')                                                 # XBA; JML $80:A32A
    lab['dskip'] = len(code)
    emit('68 28 6b')
    for pos, name in fix:
        d = lab[name] - (pos + 2); assert -128 <= d < 128, name
        code[pos + 1] = d & 255
    o = fo(BANK, ORG)
    assert not any(r[o:o + len(code)]), 'espaço do MSU-1 ocupado'
    r[o:o + len(code)] = code
    for a, old, new in ((0xA447, '08e220a983', b'\x5c' + le3(lab['up']) + b'\xea'),
                        (0xA46B, '2271a480', b'\x22' + le3(lab['go'])),
                        (0xA362, '08e2208f', b'\x5c' + le3(lab['raw'])),
                        (0xA343, '08e22085', b'\x5c' + le3(lab['cmd'])),
                        (0xA326, '08e220eb', b'\x5c' + le3(lab['c26']))):
        o = fo(0x80, a); assert r[o:o + len(new)] == bytes.fromhex(old), hex(a); r[o:o + len(new)] = new
    return len(code)

if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read())
    print('MSU-1:', build(r), 'bytes em', hex(BANK))
    open(sys.argv[2], 'wb').write(r)
