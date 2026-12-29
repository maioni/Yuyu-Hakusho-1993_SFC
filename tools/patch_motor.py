"""Corrige três erros do motor original (1993 e 1994).

1. Cena montada pela metade: na luta, a interrupção que separa a barra do cenário lia modo, mapas e rolagem ao vivo,
   enquanto cores, sprites e gráficos só sobem com o quadro pronto ($0E = 0). Quando o jogo atrasava, metade da cena nova
   entrava um quadro antes da outra (1993: fundo arco-íris/listrado na troca de cena; 1994: triângulo azul do Karasu).
   Em 1994, cena que precisa de 2 quadros para subir (Kamiya, Itsuki) mostrava sprites embaralhados no 1º: agora ficam
   invisíveis nesse quadro.
   Agora o NMI guarda uma cópia desses valores junto com o envio, e a interrupção lê a cópia.

2. Efeito de recorte: ao ligar um efeito de recorte (círculo, faixa, onda) com outro ainda
ativo no mesmo canal, o jogo muda o modo do canal HDMA no meio da tela e o resto daquele quadro sai errado
(ex.: 1994, planta do Kurama some pela metade por um quadro).
Os 5 pontos que ligam efeitos passam a anotar o modo; o NMI aplica junto com o $420C, entre um quadro e outro.

3. Onda com a rolagem da cena anterior (1994: a aura do Bui surgia em blocos por um quadro). A tabela da onda soma a rolagem
do fundo; se a cena troca antes de o jogo refazer a tabela, a onda fica desligada só nesse quadro.

4. Só 1994: no fim do NMI a tradução envia os desenhos da tela de comandos ($E0:9025) em fatias de $400 bytes, sem folga.
Com o tempo gasto pelas correções acima, o fim de cada fatia perdia-se (lixo amarelo, v11.1 a v12.0). Fatias de $200.
5. Só 1994 (v12.7), função ajustes: nas cenas em modo 7 a floresta é feita de sprites, então eles não são escondidos (Jin ↓+X e
Bui ↓+Y tinham um quadro preto); o mesmo personagem voltando com gráficos novos também fica escondido até eles chegarem
(Itsuki ↓+A); e a cor da aura (cor 31) espera um quadro quando o escurecimento termina (quadro verde do Shishiwakamaru ↑+A, também
no jogo japonês). Numa ROM que já tem o resto, o script aplica só esta parte.
6. Só 1993 (v4.5), função corrida: quando o jogo termina cedo, ele grava as posições da cena nova entre o envio dos gráficos e a
interrupção que as usa, e um quadro sai com a cena nova sobre os gráficos da antiga (bloco azul no ↓+X do Toguro, com MSU-1).
Se os mapas ($97) já não são os do último envio, a interrupção usa a cópia. Numa ROM que já tem o resto, só esta parte entra.
7. Só 1993 (v4.6), função chegada: desenhos novos de sprites que não cabem num envio só: os sprites esperam um quadro
(o corpo da Genkai saía embaralhado no ↓+A, e em outros golpes, também no jogo japonês). Numa ROM que já tem o resto, só esta parte entra.
uso: python3 tools/patch_motor.py rom.sfc   (altera no lugar; aceita os dois jogos, com ou sem MSU-1)"""
import sys

VAR = 0x7FFE30                      # WRAM sem uso: modo pendente do canal 5 (+0) e do canal 4 (+2)
ONDA = VAR + 4                      # 1994: rolagem usada na última tabela de onda ($1500)
COPIA = 0x7FFFA0                    # valores de vídeo do último quadro enviado (26 bytes)
USA = COPIA + 0x1E                  # a interrupção deve usar a cópia (quadro atrasado)
ATRASO = COPIA + 0x1A               # 1993: a barra não enviou nada neste quadro; 1994: enviou só parte dos sprites
H = bytes.fromhex
le = lambda v, n: v.to_bytes(n, 'little')
# (arquivo, 0 = canal 5 / 2 = canal 4, instrução seguinte, que vai para a rotina)
JOGOS = {
    1993: dict(banco=0xF1, joy=0x303, cenas=[(0x6E9, 0x772, 0x80), (0x909, 0x990, 0)], barra=0x8ED,
               nmi=(0x43C, 'a58a'), pontos=[(0xCA24, 0, 'a2f013'), (0xCA6C, 2, 'a2f017'), (0xCE20, 2, 'a2f017'),
                                            (0xD0BA, 0, 'a920'), (0xD0D2, 2, 'a910')]),
    1994: dict(banco=0xED, joy=0x29E, cenas=[(0x60C, 0x677, 0x80), (0x82F, None, 0)], barra=None, oam=0x353,
               nmi=(0x3D3, 'a588'), pontos=[(0x13E59, 0, 'a2f012'), (0x13E98, 2, 'a2f016'), (0x14281, 2, 'a2f014'),
                                            (0x14512, 0, 'a920'), (0x1452A, 2, 'a910')])}


def cena(r, jogo, d, chama):
    # (registrador, origem na página zero, bytes); a página zero de 1994 fica 2 bytes antes a partir de $83
    k = 0 if jogo == 1993 else -2
    pares = [(0x2107, 0x97 + k), (0x212C, 0x9A + k), (0x212E, 0x9C + k), (0x2130, 0x9E + k)]
    soltos = [(0x2105, 0x95 + k), (0x2101, 0x94 + k)] if jogo == 1993 else [(0x2106, 0x82), (0x2105, 0x95 + k)]
    cor = 0x84 if jogo == 1993 else 0x83
    pos = {}                                    # origem -> endereço na cópia; tudo copiado de 2 em 2 bytes
    copia = b''
    for i, o in enumerate([p[1] for p in pares] + [0x94 + k, 0x96 + k, 0x82, cor, cor + 2, 0xA2, 0xA6, 0xAA, 0xAE]):
        for j in 0, 1: pos.setdefault(o + j, COPIA + 2 * i + j)    # o par inteiro vale mais que a sobra de outro
        copia += bytes([0xA5, o]) + (b'\x3a' if o in (0xA6, 0xAE) else b'') + b'\x8f' + le(COPIA + 2 * i, 3)

    # leitura do controle no NMI: LDA #1 / AND $4212 / BNE  ->  copia (se o quadro foi enviado) e espera
    velho = H('a9012d1242d0fb'); o = d['joy']
    assert r[o:o + 7] == velho, hex(o)
    if d['barra']:                              # 1993: a barra anota se não enviou nada; aí o NMI não copia
        teste = b'\xaf' + le(ATRASO, 3) + H('050e48a900') + b'\x8f' + le(ATRASO, 3) + H('68')   # atraso | $0E, e zera
        corpo = H('c220') + copia + H('e220a900')
        b = d['barra']; assert r[b:b + 4] == H('a9028590')
        chama(b, 4, H('a50e') + b'\x8f' + le(ATRASO, 3) + H('a9028590'))
    else:                                       # 1994: envio de mais de $1800 bytes leva 2 quadros; esconde os sprites no 1º
        teste = H('a50e')
        b = d['oam']; assert r[b:b + 6] == H('9c02219c0321')
        # cores do personagem (4 da linha 8) diferentes das últimas enviadas = outro personagem; sem isso ele piscaria à toa
        soma = b'\x8f' + le(ATRASO + 2, 3)
        # e, na luta ($0122), 1º item ($0C80) da fila ($0120) maior que $1800: anota
        fila = H('ad220129ff00f017ad200129ff00f00fac800cc001189007a90100') + b'\x8f' + le(ATRASO, 3)
        chama(b, 6, H('9c02219c0321c22018ad04096d0a096d14096d1c09') + b'\xcf' + soma[1:] + b'\xf0' + bytes([4 + len(fila)]) + soma + fila + H('e220'))
        tela = b'\xaf' + le(pos[pares[1][1]], 3) + H('29efef') + b'\x8f' + le(pos[pares[1][1]], 3)
        limpa = H('a90000') + b'\x8f' + le(ATRASO, 3)
        corpo = H('c220') + copia + b'\xaf' + le(ATRASO, 3) + b'\xf0' + bytes([len(tela + limpa) + 6]) + tela + limpa + H('e220a901') + b'\x80\x04' + H('e220a900')
        # ^ BEQ cai no segundo SEP; A = 1 manda a interrupção usar a cópia
    assert len(corpo) < 128
    # quadro atrasado: A != 0 e nada é copiado
    chama(o, 7, teste + b'\xd0' + bytes([len(corpo)]) + corpo + b'\x8f' + le(USA, 3) + velho)

    for ini, fim, eor in d['cenas']:
        assert r[ini:ini + 3] == H('9c0021'), hex(ini)
        if fim is None: fim = r.index(H('a5808d0021c22060'), ini) + 5
        assert r[fim - 5:fim + 3] == H('a5808d0021c22060'), hex(fim)
        lda = lambda dp: b'\xaf' + le(pos[dp], 3)
        sta = lambda reg: b'\x8d' + le(reg, 2)
        original = bytes(r[ini + 3:fim])        # quadro em dia: leitura ao vivo, junto com as janelas de efeito
        c = H('c220') + b''.join(lda(dp) + sta(reg) for reg, dp in pares) + H('e220')
        for reg, dp in soltos + [(0x210B, 0x96 + k)]: c += lda(dp) + sta(reg)
        for reg, dp in ((0x210D, 0xA2), (0x210E, 0xA6), (0x210F, 0xAA), (0x2110, 0xAE)):
            c += lda(dp) + (bytes([0x49, eor]) if eor and dp == 0xAA else b'') + sta(reg) + lda(dp + 1) + sta(reg)
        for i in range(3): c += lda(cor + i) + sta(0x2132)
        if jogo == 1993: c += H('a26e008e0942a9068590')
        c += H('ad12428940f0f9a5808d0021')      # espera o fim da linha e reacende a tela
        c = H('9c0021') + b'\xaf' + le(USA, 3) + b'\xd0\x03\x82' + le(len(c) + 1, 2) + c + b'\x6b' + original
        chama(ini, 4, c)
        r[ini + 4:ini + 7] = b'\x82' + le(fim - ini - 7, 2)     # BRL fim (passa de 127 bytes)


def soma_rom(r):
    r[0x7FDC:0x7FE0] = H('ffff0000')            # soma de verificação
    s = sum(r) & 0xFFFF
    r[0x7FDC:0x7FE0] = le(s ^ 0xFFFF, 2) + le(s, 2)


def ajustes(r):
    base = (JOGOS[1994]['banco'] & 0x7F) << 15
    fim = base + 0x8000
    while r[fim - 1] == 0: fim -= 1
    soma, tm, antes = le(ATRASO + 2, 3), le(COPIA + 2, 3), COPIA + 0x20     # antes: $88 e $84 (cor da aura) do quadro anterior
    trocas = [
        # LDA $0122 / AND #$00FF: em modo 7 responde 0, como fora da luta
        (H('ad220129ff00') + H('f017ad2001'), 6, H('a593290700490700f006ad220129ff006b')),
        # CMP soma: mesmo personagem só conta como igual se os sprites já estavam na tela
        (b'\xcf' + soma + H('f0'), 4, b'\xcf' + soma + H('d012') + b'\xaf' + tm + H('291000491000f006') + b'\xaf' + soma + H('c2026b')),
        # STA USA: o escurecimento terminou ($88 de $38 a 0) e a aura já mudou de cor -> cor 31 preta neste quadro
        (b'\x8f' + le(USA, 3) + H('a9012d1242'), 4, b'\x8f' + le(USA, 3) + b'\xaf' + le(antes, 3) + H('c938d017a588d013') + b'\xaf' + le(antes + 1, 3)
         + H('c584f00ba91f8d21219c22219c2221') + H('a588') + b'\x8f' + le(antes, 3) + H('a584') + b'\x8f' + le(antes + 1, 3) + H('6b'))]
    for velho, tam, rotina in trocas:
        o = r.index(velho, base, fim); assert r.find(velho, o + 1, fim) < 0
        r[o:o + tam] = b'\x22' + le(0x8000 + fim - base, 2) + bytes([JOGOS[1994]['banco']]) + b'\xea' * (tam - 4)
        r[fim:fim + len(rotina)] = rotina; fim += len(rotina)
    soma_rom(r)
    return 1994, fim - base


AMOSTRA = 0x4C, 0x112, 0x1E8, 0x2D2, 0x40C, 0x4E8, 0x5D2, 0x68C
# soma da amostra e dos mapas do cenário ($97) nas cenas em que o corpo saía embaralhado (18 lutadores x 8 golpes, vistos na tela); nas outras a parte
# atrasada não aparece, e esconder os sprites faria o lutador piscar
CORPOS = (0x3DCC, 0x6682, 0x984C, 0xEAEF, 0x66DA, 0xDFBA, 0x4811, 0x64F4, 0x08D3, 0x863C, 0x67F4, 0x0C71, 0x651A,
          0xD707, 0x735C, 0x76F6, 0x25B8, 0x27C5, 0x4612, 0x636E, 0x44AB, 0xFCDF, 0x2F31, 0x356A, 0xBFEE, 0x764E, 0x09B2,
          0x2682, 0x36CC, 0xA298, 0xC9D9, 0x27BA, 0xCFC7)


def chegada(r):
    base = (JOGOS[1993]['banco'] & 0x7F) << 15
    fim = base + 0x8000
    while r[fim - 1] == 0: fim -= 1
    velho = b'\x8f' + le(USA, 3) + H('a9012d1242')
    o = r.index(velho, base, fim); assert r.find(velho, o + 1, fim) < 0
    r[o:o + 4] = b'\x22' + le(0x8000 + fim - base, 2) + bytes([JOGOS[1993]['banco']])
    amostra, tm = le(COPIA + 0x20, 3), le(COPIA + 2, 3)     # soma de 8 palavras da parte que fica para o 2º envio
    some = b'\xaf' + tm + H('29efef') + b'\x8f' + tm + H('e220a901') + b'\x8f' + le(USA, 3) + H('6b')
    rotina = b'\x8f' + le(USA, 3) + H('f0046be2206b')      # quadro atrasado: sai
    nao = len(rotina) - 3
    # 1º item da fila ($0C80: tamanho, origem, destino) maior que $1800, de $7F:A000 para $2000 (os sprites)
    for teste in H('c220ad800cc9011890'), H('ad850cc90020d0'), H('ad820cc900a0d0'), \
            H('a90000') + b''.join(b'\x18\x6f' + le(0x7FB800 + a, 3) for a in AMOSTRA) + b'\xcf' + amostra + b'\xf0':
        rotina += teste + bytes([nao - len(rotina) - len(teste) - 1 & 0xFF])
    rotina += b'\x8f' + amostra + H('186597')
    antes, depois = CORPOS[:20], CORPOS[20:]
    for i, c in enumerate(antes): rotina += b'\xc9' + le(c, 2) + b'\xf0' + bytes([5 * (len(antes) - 1 - i) + 2])
    rotina += b'\x80' + bytes([len(some)]) + some
    for i, c in enumerate(depois): rotina += b'\xc9' + le(c, 2) + b'\xf0' + bytes([-(5 * (i + 1) + len(some)) & 0xFF])
    rotina += H('e2206b')
    r[fim:fim + len(rotina)] = rotina
    soma_rom(r)
    return 1993, fim + len(rotina) - base


def corrida(r):
    base = (JOGOS[1993]['banco'] & 0x7F) << 15
    fim = base + 0x8000
    while r[fim - 1] == 0: fim -= 1
    velho = b'\xaf' + le(USA, 3) + H('d00382')     # LDA USA / BNE cópia
    assert r.count(velho, base, fim) == 2
    chama = b'\x22' + le(0x8000 + fim - base, 2) + bytes([JOGOS[1993]['banco']])
    r[base:fim] = r[base:fim].replace(velho, chama + velho[4:])
    rotina = b'\xaf' + le(USA, 3) + H('d006a597cf') + le(COPIA, 3) + H('6b')     # Z = 0: usa a cópia
    r[fim:fim + len(rotina)] = rotina
    return chegada(r)


def patch(r):
    if r[JOGOS[1993]['nmi'][0]] == 0x22: return corrida(r) if b'\xaf' + le(USA, 3) + H('d00382') in r else chegada(r)
    if r[JOGOS[1994]['nmi'][0]] == 0x22: return ajustes(r)
    jogo = next(j for j, d in JOGOS.items() if r[d['nmi'][0]:d['nmi'][0] + 5] == H(d['nmi'][1] + '8d0c42'))
    d = JOGOS[jogo]; banco = d['banco']; base = (banco & 0x7F) << 15
    code = bytearray()

    def chama(o, tam, corpo):
        r[o:o + tam] = b'\x22' + le(0x8000 + len(code), 2) + bytes([banco]) + b'\xea' * (tam - 4)
        code.extend(corpo + b'\x6b')

    for o, ch, prox in d['pontos']:             # A 8 bits, X/Y 16; A não é usado depois
        velho = H('8e5043' if ch == 0 else '8e4043') + H(prox)
        assert r[o:o + len(velho)] == velho, hex(o)
        chama(o, len(velho), H('c2208a8f') + le(VAR + ch, 3) + H('e220' + prox))
    cena(r, jogo, d, chama)
    nmi = H('c220')
    for ch, reg in ((0, '5043'), (2, '4043')):  # LDA var / BEQ fim / STA $43x0 / LDA #0 / STA var
        nmi += b'\xaf' + le(VAR + ch, 3) + H('f00a8d' + reg + 'a90000') + b'\x8f' + le(VAR + ch, 3)
    if jogo == 1994:
        assert r[0x15335:0x15339] == H('221caa80')      # refaz a tabela; X = rolagem do fundo ($A2 ou $AA)
        chama(0x15335, 4, H('48b500') + b'\x8f' + le(ONDA, 3) + H('68221caa80'))
        # onda ligada no fundo 2 ($0580) ou 1 ($0540)? rolagem atual a 16 px ou mais da tabela -> liga os canais sem o 3
        nmi += H('ad8005898000d00cad4005898000f01ea5a28002a5aa38') + b'\xef' + le(ONDA, 3) + H('18691000c92000900ae220a58829f78d0c426b')
    if jogo == 1994:                            # $E0:9025, fatia em bytes ($400 -> $200) e em palavras ($200 -> $100)
        for o, v, n in ((0x30103D, 'c90004', 'c90002'), (0x301043, 'e90004', 'e90002'), (0x30104F, '690004', '690002'),
                        (0x301056, 'a90002', 'a90001'), (0x301062, 'a90004', 'a90002')):
            assert r[o:o + 3] == H(v), hex(o)
            r[o:o + 3] = H(n)
    chama(d['nmi'][0], 5, nmi + H('e220' + d['nmi'][1] + '8d0c42'))
    assert not any(r[base:base + len(code)]) and len(code) < 0x8000, 'banco ocupado'
    r[base:base + len(code)] = code
    return ajustes(r) if jogo == 1994 else corrida(r)


if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read())
    print('motor: jogo %d, %d bytes' % patch(r))
    open(sys.argv[1], 'wb').write(r)
