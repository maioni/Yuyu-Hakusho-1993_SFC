#!/usr/bin/env python3
"""Cabecalhos de resultado/rodada: frases fixas (tiles 2bpp 76..123 do bloco 0x6CE87) no mapa 0x7E9D1.
uso: patch_result.py <rom.sfc> <enUS|ptBR>"""
import sys,os,importlib.util
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import lzp
sp=importlib.util.spec_from_file_location('ph',os.path.join(HERE,'patch_headers.py'));ph=importlib.util.module_from_spec(sp);sp.loader.exec_module(ph)
TILES=0x6ce87;MAP=0x7e9d1
en=sys.argv[2]=='enUS'
rom=bytearray(open(sys.argv[1],'rb').read())
T=bytearray(lzp.dec(bytes(rom[TILES:])));tsz=lzp.size(bytes(rom[TILES:]))
M=bytearray(lzp.dec(bytes(rom[MAP:])));msz=lzp.size(bytes(rom[MAP:]))
# (linha de mapa topo, coluna inicial, n colunas, texto)
JOBS=[(4,7,9,"wins!" if en else "venceu!"),(6,0,4,"Team" if en else "Time"),(6,11,5,"wins!" if en else "vence!"),(8,4,12,"fight!" if en else "luta!")]
cells={};pix={}
for r0,c0,n,txt in JOBS:
    P,w=ph.layout(txt,-1);assert w<=n*8-2,(txt,w);ox=(n*8-w)//2
    for r in range(2):
        for c in range(n):
            px=bytes(1 if (c*8+x-ox,r*8+y) in P else 0 for y in range(8) for x in range(8))
            cells[(r0+r,c0+c)]=px
uniq=[];
for v in cells.values():
    if any(v) and v not in uniq:uniq.append(v)
pool=list(range(76,124));print('tiles',len(uniq),'/',len(pool))
assert len(uniq)<=len(pool)
for n in pool:T[n*16:n*16+16]=bytes(16)
ids={}
for v,n in zip(uniq,pool):
    ids[v]=n
    for y in range(8):
        T[n*16+y*2]=sum(v[y*8+x]<<(7-x) for x in range(8));T[n*16+y*2+1]=0
for (row,col),v in cells.items():
    o=(row*32+col)*2;val=ids.get(v,0)
    M[o]=val&255;M[o+1]=val>>8
for r in range(2):  # nomes dos times: desloca para as colunas 4..10
    for c in range(16):M[((6+r)*32+c)*2:((6+r)*32+c)*2+2]=b'\0\0'
    for k in range(7):
        n=9+r*7+k;o=((6+r)*32+4+k)*2;M[o]=n&255;M[o+1]=n>>8
for (row,col),v in cells.items():
    if row in(6,7):
        o=(row*32+col)*2;val=ids.get(v,0);M[o]=val&255;M[o+1]=val>>8
# celulas extras (94..99 etc. nas colunas ja cobertas) ficam zeradas pelas linhas acima
for off,d,sz in ((TILES,T,tsz),(MAP,M,msz)):
    e=lzp.enc(bytes(d));print(len(e),'/',sz)
    if len(e)>sz:raise SystemExit('bloco maior')
    rom[off:off+sz]=lzp.pad(e,sz)
# nomes dos vencedores (bloco 0x7C176: 18 conjuntos de 14 tiles = 7 colunas x 2 linhas)
WN=0x7c176;WB=bytearray(lzp.dec(bytes(rom[WN:])));wsz=lzp.size(bytes(rom[WN:]))
FN=["Yusuke","Kuwabara","Kurama","Hiei","Genkai","Suzaku","Rinku","Zeru","Chu","Touya","Jin","Risho","Shishi","Suzuki","Karasu","Bui","Toguro 1","Toguro 2"]
for k,nm in enumerate(FN):
    P,w=ph.layout(nm,-1);assert w<=56,(nm,w);ox=(56-w)//2
    for j in range(14):
        t=k*14+j
        for y in range(8):
            WB[t*16+y*2]=sum(1<<(7-x) for x in range(8) if ((j%7)*8+x-ox,(j//7)*8+y) in P);WB[t*16+y*2+1]=0
e=lzp.enc(bytes(WB));print('vencedores',len(e),'/',wsz)
if len(e)>wsz:raise SystemExit('vencedores maior')
rom[WN:WN+wsz]=lzp.pad(e,wsz)
# nomes de rodada (bloco 0x7EE81: 5 grupos de 8 tiles = 32x16 px)
RN=0x7ee81;NB=bytearray(lzp.dec(bytes(rom[RN:])));nsz=lzp.size(bytes(rom[RN:]))
names=["1st","2nd","3rd","4th","CAPTAIN"] if en else ["1ª","2ª","3ª","4ª","CAPITÃO"]
for g,nm in enumerate(names):
    if g==4:
        sp2=importlib.util.spec_from_file_location('po',os.path.join(HERE,'patch_order_tiny.py'));po=importlib.util.module_from_spec(sp2);sp2.loader.exec_module(po)
        P,w,h=po.tiny(nm);P={(a,b+(16-h)//2) for a,b in P};ox=(32-w)//2
    else:
        P,w=ph.layout(nm,-1);assert w<=30,(nm,w);ox=(32-w)//2
    for j in range(8):
        t=g*8+j
        for y in range(8):
            NB[t*16+y*2]=sum(1<<(7-x) for x in range(8) if ((j%4)*8+x-ox,(j//4)*8+y) in P);NB[t*16+y*2+1]=0
e=lzp.enc(bytes(NB));print('rodadas',len(e),'/',nsz)
if len(e)>nsz:raise SystemExit('rodadas maior')
rom[RN:RN+nsz]=lzp.pad(e,nsz)
open(sys.argv[1],'wb').write(rom)
