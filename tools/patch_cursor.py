#!/usr/bin/env python3
"""ptBR: bandeiras do cursor na selecao de personagens (2bpp, 8 tiles = 32x16, blocos LZ no ROM original):
'1P' (0x7f5de) -> '1J', '2P' (0x7f3f1) -> '2J', 'COM' (0x77f89) -> 'CPU'. Cores 2bpp: o=corpo(1) x=sombra(2) #=fundo(3).
uso: patch_cursor.py <rom.sfc>"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lzp
J={2:range(0,9),3:(0,1,2,5,6,7),11:(0,1,2,5,6,7),12:(0,1,2,5,6,7),13:range(1,8)}
for r in range(4,11):J[r]=(5,6,7)
CPU={'C':[".xxxxxx.","xxxxxxxx","xx....xx"]+["xx......"]*6+["xx....xx","xxxxxxxx",".xxxxxx."],
     'P':["xxxxxxx.","xxxxxxxx"]+["xx....xx"]*3+["xxxxxxxx","xxxxxxx."]+["xx......"]*5,
     'U':["xx....xx"]*10+["xxxxxxxx",".xxxxxx."]}
def px(d):
    g=[[0]*32 for _ in range(16)]
    for y in range(16):
        for x in range(32):
            t=(y//8)*4+x//8;b=d[t*16:t*16+16];yy=y%8;s=7-x%8
            g[y][x]=((b[2*yy]>>s)&1)|(((b[2*yy+1]>>s)&1)<<1)
    return g
def pack(g):
    d=bytearray(128)
    for y in range(16):
        for x in range(32):
            t=(y//8)*4+x//8;yy=y%8;s=7-x%8;v=g[y][x]
            d[t*16+2*yy]|=(v&1)<<s;d[t*16+2*yy+1]|=(v>>1)<<s
    return bytes(d)
def shade(g,body):
    for (x,y) in body:g[y][x]=1
    for (x,y) in body:
        if (x+1,y) not in body and g[y][x+1]==3:g[y][x+1]=2
def edit(rom,off,fn):
    sz=lzp.size(rom[off:off+0x400]);g=px(lzp.dec(rom[off:off+0x400]));fn(g)
    e=lzp.enc(pack(g));assert len(e)<=sz,(hex(off),len(e),sz)
    rom[off:off+sz]=lzp.pad(e,sz)
def jota(x0):
    def f(g):
        for y in range(2,14):
            for x in range(x0,31):g[y][x]=3
        shade(g,{(x0+c,r) for r,cs in J.items() for c in cs})
    return f
def cpu(g):
    """C original; P e U com o oval do O e do M (tracos finos)"""
    C={(x,y) for y in range(2,14) for x in range(1,10) if g[y][x]==1}
    # P e U na grade do O (colunas 11..17), tracos de 2 px como o original
    P={2:range(12,17),3:range(11,18),4:(11,12,16,17),5:(11,12,16,17),6:(11,12,16,17),7:range(11,18),8:range(11,17),9:(11,12),10:(11,12),11:(11,12),12:(11,12),13:(11,12)}
    U={r:(20,21,25,26) for r in range(2,12)}
    U[12]=range(20,27);U[13]=range(21,26)
    body=set(C)
    for rows in (P,U):
        for y,xs in rows.items():
            for x in xs:body.add((x,y))
    for y in range(2,14):
        for x in range(1,31):g[y][x]=3
    shade(g,body)
if __name__=='__main__':
    rom=bytearray(open(sys.argv[1],'rb').read())
    edit(rom,0x7f5de,jota(16));edit(rom,0x7f3f1,jota(16));edit(rom,0x77f89,cpu)
    open(sys.argv[1],'wb').write(rom)
