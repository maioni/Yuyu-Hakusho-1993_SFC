"""Roteiro do modo historia ($8C:902C ponteiros, scripts em $8C:xxxx). Tokenizador/serializador."""
import struct
BASE=0x60000
TAB=0x6102C
NSC=58
KANA_FONT_OFF=0x1A2CCC
def ptrs(rom):
    return [struct.unpack('<H',rom[TAB+2*i:TAB+2*i+2])[0] for i in range(NSC)]
def tokenize(b):
    """b: bytes de uma cena -> lista de tokens (kind, bytes/valor).
    kinds: 'G' glifo (valor=byte, modo=pagina|0), 'SP','NL','MODE','GRP' (0c/0d),'C' controle (bytes cru)."""
    t=[];i=0;mode=0
    n=len(b)
    while i<n:
        c=b[i]
        if c>=0x10:
            t.append(('G',c,mode));i+=1;continue
        if c==2:t.append(('SP',bytes([c])));i+=1
        elif c==4:t.append(('NL',bytes([c])));i+=1
        elif c==7:mode=0;t.append(('MODE',bytes([c])));i+=1
        elif 8<=c<=0xb:mode=c;t.append(('MODE',bytes([c])));i+=1
        elif c in(0xc,0xd):t.append(('GRP',bytes([c])));i+=1
        elif c in(5,6,0xe):t.append(('C',b[i:i+2]));i+=2
        elif c==0xf:
            x=b[i+1]&0xf if i+1<n else 0
            ln=3 if x==1 else 4 if x==2 else 2
            t.append(('C',b[i:i+ln]));i+=ln
        else:t.append(('C',bytes([c])));i+=1   # 00,01,03
    return t
def serialize(t):
    out=bytearray()
    for k in t:
        if k[0]=='G':out.append(k[1])
        else:out+=k[1]
    return bytes(out)
