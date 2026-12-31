#!/usr/bin/env python3
"""Mais velocidade nos dois jogos (1993 e 1994), com o mesmo resultado na tela.

O motor precisa terminar a conta de cada cena dentro de um quadro. Em várias cenas ele passava do limite por pouco e então esperava
um quadro inteiro: o jogo caía para metade da velocidade (ex.: 1994, Purgatório das Chamas do Hiei).
Aqui as rotinas mais pesadas são refeitas em espaço livre ($F9:8000) e as antigas viram um salto:
1. onda do fundo (seno x amplitude, 96 linhas, duas tabelas): multiplica uma vez só por linha;
2. descompactadores de gráficos, o que trabalha durante a cena e o das trocas de cena: grupos de 7 bytes literais copiados de 2 em 2,
   repetições com MVN e menos voltas;
4. círculos de luz (Rei Gan e outros): a mesma conta com metade das voltas à memória;
5. limpeza dos sprites não usados, de 16 em 16;
3. só 1994: para mandar cada pedaço de voz, o jogo avisava o chip de som e ficava parado até a resposta, às vezes mais de um quadro.
   Agora avisa, segue o jogo e entrega os dados quando a resposta chega (espera na hora só se sobrar tempo no quadro).
uso: patch_veloz.py rom.sfc   (altera no lugar; não mexe na soma de verificação)"""
import re
import sys

H = bytes.fromhex
LIMITE = 0xB4                       # última linha em que ainda cabe um pedaço de voz (cerca de 42 linhas) antes do fim do quadro
AVISO = '3CFE7F'                    # $7F:FE3C, sem uso no jogo: 1 = aviso mandado, falta a resposta
PULOS = '3DFE7F'                    # quadros seguidos em que a voz ficou para depois por falta de tempo (no máximo 3)
BASE = 0x3C8000                     # $F9:8000


def monta(fonte, org):
    """montador mínimo: 'rótulo:' marca, 'XX>rótulo' é salto relativo de 8 bits ('>>' de 16), o resto é hexadecimal"""
    toks = fonte.split()
    lab, pc = {}, org
    for t in toks:
        if t.endswith(':'): lab[t[:-1]] = pc
        else: pc += 3 if '>>' in t else 2 if '>' in t else len(t) // 2
    out, pc = b'', org
    for t in toks:
        if t.endswith(':'): continue
        if '>>' in t:
            op, l = t.split('>>')
            out += H(op) + (lab[l] - pc - 3 & 0xFFFF).to_bytes(2, 'little')
        elif '>' in t:
            op, l = t.split('>')
            d = lab[l] - pc - 2
            assert -128 <= d < 128, (t, d)
            out += H(op) + (d & 255).to_bytes(1, 'little')
        else: out += H(t)
        pc = org + len(out)
    return out


def onda(amp, base, fase, passo, masc, seno, ini, destino, fim):
    """amp = LDA amplitude; base = ponto de partida (já com o ajuste próprio); passo/masc = avanço da fase"""
    prox = f'8A 18 6D{passo} {masc} AA'                         # TXA CLC ADC passo AND máscara TAX (dá o tempo da multiplicação)
    soma = f'18 6550 99{destino} C8C8 C0{fim} D0>laco 6B'
    return f'''{amp} 29FF00 8530 {base} 8550 E220 A530 8D0242 C220 {fase} AA A0{ini}
 laco: BF{seno} 30>neg 890001 D0>cheio 8D0342 {prox} AD1742 29FF00 {soma}
 cheio: {prox} A530 {soma.replace("D0>laco", "D0>laco2")}
 laco2: 80>laco
 neg: 49FFFF 1A 890001 D0>ncheio 8D0342 {prox} AD1742 29FF00 49FFFF 1A {soma.replace("D0>laco", "D0>laco3")}
 laco3: 80>laco
 ncheio: {prox} A530 49FFFF 1A {soma.replace("D0>laco", "D0>laco3")}'''


def lz(cont, ctl):
    return f'''A9{cont} 8530
 grupo: C630 10>vai 18 6B
 vai: B90000 D0>tem 38 6B
 tem: C8 C9FF F0>sete 85{ctl}
 bit: 46{ctl} F0>grupo 90>copia
 lit: B90000 C8 9F00007F E8 46{ctl} F0>grupo B0>lit
 copia: C220 B90000 C8C8 5A 8534 EB 0900FF 8636 18 6536 9B AA A534 3A 29FF00 8B 547F7F AB BB 7A E220 80>bit
 sete: C220 B90000 9F00007F B90200 9F02007F B90400 9F04007F B90500 9F05007F 8A 18 690700 AA 98 690700 A8 E220 80>grupo'''


def carga(resto):
    """descompactador das trocas de cena: origem no banco A, destino no banco DB ($7E ou $7F; outro banco volta à rotina antiga)"""
    def corpo(n, bk):
        return f'''g{n}: B90000 F0>fim C8 C9FF F0>sete{n} 8533
 b{n}: 4633 F0>g{n} 90>copia{n}
 lit{n}: B90000 C8 9F0000{bk} E8 4633 F0>g{n} B0>lit{n}
 copia{n}: C220 B90000 C8C8 5A 48 EB 0900FF DA 18 6301 FA 9B AA 68 3A 29FF00 8B 54{bk}{bk} AB BB 7A E220 80>b{n}
 sete{n}: C220 B90000 9F0000{bk} B90200 9F0200{bk} B90400 9F0400{bk} B90500 9F0500{bk} 8A 18 690700 AA 98 690700 A8 E220 80>g{n}'''
    return f'''6430 6431 8532 8B 48 A302 C97E F0>e C97F F0>f 68 AB A532 5C{resto}
 e: AB 80>g1
 f: AB 80>salta
 {corpo(1, '7E')}
 fim: AB 6B
 salta: 80>g2
 {corpo(2, '7F').replace('F0>fim', 'F0>fim2')}
 fim2: AB 6B'''


def circulo(tab, sai):
    """laço que desenha os círculos de luz, duas linhas por volta. tab = tabela do cosseno; INV = a mesma tabela de trás para a frente"""
    poe = 'C02000 30>{0} C0DF00 10>{0} 9132 {0}:'
    return f'''laco: A450 C8C8 8450 A552 3A3A 8552 A55C C900FF F0>grava
 E220 A557
 s: DF{tab} B0>achou CA DF{tab} B0>achou CA 80>s
 achou: BFINVINV C55A F0>igual 855A 8D0342 C220 A450 EA AD1742 29FF00 8558
 49FFFF 38 6538 10>pos A90000 pos: 855C A538 18 6558 C90001 30>cabe A9FF00 cabe: E220 855D C220 A55C 80>poe
 igual: C220 A55C
 grava: A450
 poe: {poe.format('p1')} A452 {poe.format('p2')}
 38 A556 E554 8556 A9DE00 C550 30>fim C02000 30>fim C450 F0>fim 80>volta
 fim: 5C{sai}
 volta: 82>>laco'''


def esconde(volta):
    """tira da tela os sprites não usados (Y deles a partir do X): de 16 em 16"""
    lote = ' '.join(f'9D{(0x0A01 + 4 * i).to_bytes(2, "little").hex()}' for i in range(16))
    return f'''A9F0
 q: C01000 90>resto {lote} C220 8A 18 694000 AA 98 38 E91000 A8 E220 A9F0 80>q
 resto: C00000 F0>fim
 r: 9D010A E8E8E8E8 88 D0>r
 fim: 5C{volta}'''


AVISA = f'4980 8DB901 8DA801 A908 8F402100 A901 8F{AVISO}'
LINHA = 'AF3F2100 AF372100 AF3D2100 EB AF3D2100 EB'
VOZ = f'''8B 08 E220 B9CA01 291E C90A F0>voz 5CA0F680
 voz: AF{AVISO} D0>espera AF402100 8901 D0>depois {AVISA}
 espera: C220 AF402100 C90108 F0>pronto E220 {LINHA} C9{LIMITE:02X} 90>espera
 depois: 28 AB 6B
 pronto: E220 A50E C902 B0>vai {LINHA} C9{LIMITE:02X} 90>vai AF{PULOS} 1A 8F{PULOS} C904 90>depois
 vai: A900 8F{PULOS} 5CA0F680'''
SEGUINTE = f'''E220 ACC601 CCC801 F0>fim B9CA01 291E C90A D0>fim AF{AVISO} D0>fim AD4021 8901 D0>fim {AVISA}
 fim: 28 AB 6B'''                   # depois de cada comando de som: se o próximo é voz, já avisa para o quadro seguinte
ENVIO = f'''AF{AVISO} F0>novo A900 8F{AVISO} 5C1CF880
 novo: A540 8901 D0>novo 4980 8DB901 8DA801 A908 8540 A20108
 ok: E440 D0>ok 5C1CF880'''
DIRETO = f'''AF{AVISO} F0>novo A900 8F{AVISO} 80>fim
 novo: A540 8901 D0>novo 4980 8DB901 A908 8540
 fim: A20108
 ok: E440 D0>ok 5C59F980'''


def aplica(r):
    jogo = 1994 if r[0x2A1C:0x2A1F] == H('ad0305') or r[0x2A1C] == 0x5C else 1993
    if jogo == 1994:
        L = [(0x2A1C, 'ad030529ff', onda('AD0305', 'B500', 'AD0805 29FE01', '0605', '29FE01', '0EFC83', '0003', '0012', 'C003')),
             (0x2A94, 'ad0b0529ff', onda('AD0B05', 'B500', 'AD1005 2D1205', '0E05', '2D1205', '0EFC83', '0002', '0012', 'C002')),
             (0x1E79, 'a9308530c6', lz('30', '32')),
             (0x1DF5, '6430643185', carga('FB9D80')),
             (0x145A, 'a9f09d010a', esconde('669480')),
             (0x2CA8, 'e650e650c6', circulo('6DAD80', 'CCAC80')),
             (0x769C, '8b08e22020', VOZ), (0x7803, 'a5408901d0', ENVIO), (0x7943, 'a5408901d0', DIRETO),
             (0x7807, 'd0fa49808d', SEGUINTE)]
    else:
        L = [(0x2C1C, 'adf30429ff', onda('ADF304', 'B500', 'ADF804 29FE01', 'F604', '29FE01', '3AF088', '0003', '0013', 'C003')),
             (0x2C94, 'adfb0429ff', onda('ADFB04', 'B500 A68E E09389 D0>sem 38 E91000 sem:', 'AD0005 2D0205', 'FE04', '2D0205', '3AF088', '0004', '0013', 'C004')),
             (0x258B, 'a9388530c6', lz('38', '33')),
             (0x2507, '6430643185', carga('0DA580')),
             (0x198B, 'a9f09d010a', esconde('979980')),
             (0x5DB15, 'e650e650c6', circulo('DADB8B', '39DB8B'))]
    pos = BASE
    for a, velho, fonte in L:
        inv = b''
        if 'INVINV' in fonte:
            t = int.from_bytes(H(fonte.split('DF')[1][:6]), 'little')
            t = (t >> 16 & 0x7F) * 0x8000 + (t & 0x7FFF)
            inv = bytes(r[t:t + 256])[::-1]
            r[pos:pos + 256] = inv
            fonte = fonte.replace('INVINV', (0xF98000 + pos - BASE).to_bytes(3, 'little').hex())
            pos += 256
        cod = monta(fonte, 0x8000 + pos - BASE)
        salto = b'\x5c' + (0xF98000 + pos - BASE).to_bytes(3, 'little')
        if r[a:a + 4] != salto:
            assert r[a:a + 5] == H(velho), hex(a)
            assert not any(r[pos:pos + len(cod)]), 'espaço ocupado'
        r[pos:pos + len(cod)] = cod
        r[a:a + 4] = salto
        pos += len(cod)
    if jogo == 1994:
        for a, v, n in ((0x76AD, '620200', '625601'),      # volta dos comandos de som passa por SEGUINTE ($80:F807)
                        (0x78F7, '4c03f8', '4c0df9')):     # um pedaço por quadro
            assert r[a:a + 3] in (H(v), H(n)), hex(a)
            r[a:a + 3] = H(n)
    return pos - BASE


if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read())
    n = aplica(r)
    open(sys.argv[1], 'wb').write(r)
    print('velocidade:', n, 'bytes')
