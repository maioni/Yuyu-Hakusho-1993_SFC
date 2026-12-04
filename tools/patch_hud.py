#!/usr/bin/env python3
"""Troca os rótulos 技 / 霊 do HUD de batalha (Yū Yū Hakusho 1993 SFC).

Os gráficos do painel ficam no bloco LZ em $8E:8000 (arquivo 0x70000), carregado
na VRAM word $7400 (tile 64 da base $E000) pela chamada em 0x8288.
技 = tiles 0x80-0x82/0x92-0x94/0xa3-0xa5 ; 霊 = tiles 0xb2-0xb4/0xbe-0xc0/0xcc-0xce
(3x3 tiles de 8x8, 4bpp; índice 8 = preto, 9 = mais claro ... 15 = mais escuro).
Uso: patch_hud.py rom.sfc TEC MP [HP TEC MP]  (rótulos das barras 技/霊 e dos orbes vermelho/azul/amarelo)   (rom 4 MB; em out-of-place usa $C2:8000)
"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
import lzp
BLK=0x70000; CALL=0x8288; FIRST=64
G={ # letras 6x10 (traço de 2 px)
'T':["######","######","..##..","..##..","..##..","..##..","..##..","..##..","..##..","..##.."],
'E':["######","######","##....","##....","#####.","#####.","##....","##....","######","######"],
'C':[".#####","######","##..##","##....","##....","##....","##....","##..##","######",".#####"],
'N':["##..##","###.##","######","######","######","##.###","##..##","##..##","##..##","##..##"],
'M':["##..##","######","######","######","##..##","##..##","##..##","##..##","##..##","##..##"],
'P':["#####.","######","##..##","##..##","######","#####.","##....","##....","##....","##...."],
'A':[".####.","######","##..##","##..##","######","######","##..##","##..##","##..##","##..##"],
'I':["######","######","..##..","..##..","..##..","..##..","..##..","..##..","######","######"],
'V':["##..##","##..##","##..##","##..##","##..##","##..##","######",".####.",".####.","..##.."],
'D':["#####.","######","##..##","##..##","##..##","##..##","##..##","##..##","######","#####."],
'R':["#####.","######","##..##","##..##","######","#####.","##.##.","##.###","##..##","##..##"],
'G':[".#####","######","##....","##....","##.###","##.###","##..##","##..##","######",".#####"],
'H':["##..##","##..##","##..##","##..##","######","######","##..##","##..##","##..##","##..##"],
'U':["##..##","##..##","##..##","##..##","##..##","##..##","##..##","##..##","######",".####."],
'S':[".#####","######","##....","######",".#####","....##","....##","....##","######","#####."],
}
def get(d,i):
    b=d[(i-FIRST)*32:(i-FIRST)*32+32];t=[[0]*8 for _ in range(8)]
    for y in range(8):
        for x in range(8):
            p=0
            for pl,o in enumerate((0,1,16,17)):p|=((b[y*2+o]>>(7-x))&1)<<pl
            t[y][x]=p
    return t
def put(d,i,t):
    b=bytearray(32)
    for y in range(8):
        for x in range(8):
            p=t[y][x]
            for pl,o in enumerate((0,1,16,17)):
                if (p>>pl)&1:b[y*2+o]|=1<<(7-x)
    d[(i-FIRST)*32:(i-FIRST)*32+32]=b
def label(d,ids,text,y0=7,ymax=23):
    """ids: 3x3 de tile ids; escreve text (até 3 letras) em 24x24 mantendo a moldura de 2 px."""
    img=[[get(d,i) for i in r] for r in ids]
    px=[[img[y//8][x//8][y%8][x%8] for x in range(24)] for y in range(24)]
    for y in range(2,22):
        for x in range(2,22):px[y][x]=8
    w=len(text)*7-1;x0=2+(20-w)//2
    for n,ch in enumerate(text):
        for yy,row in enumerate(G[ch]):
            for xx,c in enumerate(row):
                if c=='#':
                    X=x0+n*7+xx;Y=y0+yy
                    if Y+1>ymax:continue
                    px[Y+1][X+1]=px[Y+1][X+1] if px[Y+1][X+1]==9 else 13   # sombra
    for n,ch in enumerate(text):
        for yy,row in enumerate(G[ch]):
            for xx,c in enumerate(row):
                if c=='#':px[y0+yy][x0+n*7+xx]=9 if yy>=2 and yy<8 else 10
    for r in range(3):
        for c in range(3):
            put(d,ids[r][c],[[px[r*8+y][c*8+x] for x in range(8)] for y in range(8)])
# ---- orbes (sprites 16x16 em $8F:D8C4, arquivo 0x7D8C4; 16 tiles por linha, 4bpp) ----
ORB=0x7D8C4
MINI={ # fonte pequena
'T':["###",".#.",".#.",".#.",".#."],'C':["###","#..","#..","#..","###"],'E':["##","#.","##","#.","##"],
'H':["#..#","#..#","#..#","####","#..#","#..#","#..#"],
'P':["###.","#..#","#..#","###.","#...","#...","#..."],
'M':["#...#","##.##","#.#.#","#.#.#","#...#","#...#","#...#"],
}
# (nome, tiles [a,b,c,d], indice do fundo, indice do glifo)
ORBS=[('red_sq',(8,9,24,25),2,1),('red_rd',(10,11,26,27),1,9),
      ('blue_sq',(12,13,28,29),2,1),('blue_rd',(14,15,30,31),'f',1),
      ('yel_sq',(32,33,48,49),2,1),('yel_rd',(34,35,50,51),'c',1)]
def orb_text(d,name,ids,bg,gl,text):
    bg=int(str(bg),16);gl=int(str(gl),16)
    T=[get2(d,i) for i in ids]
    px=[[T[(y//8)*2+(x//8)][y%8][x%8] for x in range(16)] for y in range(16)]
    inside=[(x,y) for y in range(16) for x in range(16) if px[y][x] in (bg,gl)]
    xs=[p[0] for p in inside];ys=[p[1] for p in inside]
    for x,y in inside:px[y][x]=bg
    rows=len(MINI[text[0]]);widths=[len(MINI[c][0]) for c in text]
    w=sum(widths)+len(text)-1
    cx=(min(xs)+max(xs)+1)/2;cy=(min(ys)+max(ys)+1)/2
    x0=int(cx-w/2+0.5);y0=int(cy-rows/2+0.5)
    xx=x0
    for ch in text:
        g=MINI[ch]
        for r,row in enumerate(g):
            for c,v in enumerate(row):
                if v=='#':px[y0+r][xx+c]=gl
        xx+=len(g[0])+1
    for n,(r,c) in enumerate(((0,0),(0,1),(1,0),(1,1))):
        put2(d,ids[n],[[px[r*8+y][c*8+x] for x in range(8)] for y in range(8)])
def get2(d,i):
    b=d[i*32:i*32+32];t=[[0]*8 for _ in range(8)]
    for y in range(8):
        for x in range(8):
            p=0
            for pl,o in enumerate((0,1,16,17)):p|=((b[y*2+o]>>(7-x))&1)<<pl
            t[y][x]=p
    return t
def put2(d,i,t):
    b=bytearray(32)
    for y in range(8):
        for x in range(8):
            p=t[y][x]
            for pl,o in enumerate((0,1,16,17)):
                if (p>>pl)&1:b[y*2+o]|=1<<(7-x)
    d[i*32:i*32+32]=b
def patch_orbs(rom,red,blue,yellow):
    d=bytearray(lzp.dec(bytes(rom[ORB:ORB+0x1000])))
    for name,ids,bg,gl in ORBS:
        orb_text(d,name,ids,bg,gl,{'red':red,'blue':blue,'yel':yellow}[name.split('_')[0]])
    e=lzp.enc(bytes(d))
    assert len(e)<=1255,len(e)
    rom[ORB:ORB+len(e)]=e
    return 'orbes %d B (max 1255)'%len(e)
# ---- legenda na faixa escura inferior (linha 30 do mapa BG, 7 tiles novos nos ids 215-221) ----
MAP=0x77d28   # $8E:FD28, mapa 32x16 (linhas 16-31) carregado em VRAM word $7E00
K8={ # kanji 8x8 desenhados a mao
'体':[".#..#...",".#..#...","##.#####","#.#..#..","..#.###.","..#..#..","..#.#.#.","..#.#..#"],
'力':["...#....","#######.","...#..#.","...#..#.","..#...#.","..#...#.",".#...##.","#...##.."],
'技':[".#...#..",".#...#..","#######.",".#..#...",".#.####.",".#.#..#.",".#.#.#..","##.#...#"],
'霊':["#######.",".#.#.#..","#######.",".#.#.#..","..###...",".#.#.#..",".#####..","#.....#."]}
S35={'H':["#.#","#.#","###","#.#","#.#"],'P':["##.","#.#","##.","#..","#.."],'T':["###",".#.",".#.",".#.",".#."],
 'E':["###","#..","##.","#..","###"],'C':[".##","#..","#..","#..",".##"],'M':["#.#","###","###","#.#","#.#"]}
def txt35(text):
    rows=["" for _ in range(5)]
    for i,ch in enumerate(text):
        for y in range(5):rows[y]+=S35[ch][y]+("." if i<len(text)-1 else "")
    rows=[r.ljust(16,'.') for r in rows]
    return rows
def tiles_of(items):
    """items: lista de bitmaps 8x8 (kanji) ou ('t',texto) -> lista de tiles 8x8 (strings)"""
    out=[]
    for it in items:
        if isinstance(it,tuple):
            r=txt35(it[1]);n=2 if len(it[1])>2 else 1
            for k in range(n):out.append([(r[y] if 0<=y<5 else '.'*16)[k*8:k*8+8] for y in (-1,0,1,2,3,4,5,6)][:8] if False else [('.'*8 if y<1 or y>5 else r[y-1][k*8:k*8+8]) for y in range(8)])
        else:out.append(it)
    return out
# (itens, coluna inicial, paleta BG, indice do fundo, indice do texto): vermelho (2,1), azul (1,6), claro (2,9)
LEG=[(['体','力',('t','HP')],4,2,8,1),(['技',('t','TEC')],15,1,3,6),(['霊',('t','MP')],26,2,8,9)]
def legend(rom):
    d=bytearray(lzp.dec(bytes(rom[BLK:BLK+0x2000])))
    m=bytearray(lzp.dec(bytes(rom[MAP:MAP+0x400])))
    assert len(d)==151*32 and len(m)==1024
    nid=215
    for items,col,pal,bg,fg in LEG:
        its=[K8[i] if isinstance(i,str) else i for i in items]
        for k,bm in enumerate(tiles_of(its)):
            t=[[bg]*8 for _ in range(8)]
            for y,row in enumerate(bm):
                for x,c in enumerate(row):
                    if c=='#':t[y][x]=fg
            b=bytearray(32)
            for y in range(8):
                for x in range(8):
                    p=t[y][x]
                    for pl,o in enumerate((0,1,16,17)):
                        if (p>>pl)&1:b[y*2+o]|=1<<(7-x)
            d+=b
            w=0x2000|(pal<<10)|nid;nid+=1
            m[14*64+(col+k)*2:14*64+(col+k)*2+2]=w.to_bytes(2,'little')
    assert nid<=224
    e=lzp.enc(bytes(d));e2=lzp.enc(bytes(m))
    A,B=0x6A20,0x7D00     # espaco livre (FF) do banco $80: $80:EA20 e $80:FD00 (bancos $C0+ nao funcionam com o descompressor $80:A5DC)
    assert set(rom[0x6A17:0x7FC0])<={0xff} and A+len(e)<=B and B+len(e2)<=0x7FC0
    rom[A:A+len(e)]=e;rom[B:B+len(e2)]=e2
    for site,lo,hi in ((CALL-0x0b,A&0xFFFF|0x8000,0),(0x8297-0x0b,B&0xFFFF|0x8000,0)):
        pass
    p=CALL-0x0b;q=0x8297-0x0b
    assert rom[p:p+3]==bytes([0xf4,0x8e,0x8e]) and rom[q:q+9]==bytes([0xf4,0x8e,0x8e,0xab,0xab,0xa2,0x28,0xfd,0xa0]),(rom[p:p+8].hex(),rom[q:q+9].hex())
    rom[p+1]=rom[p+2]=0x80;rom[p+6]=(A+0x8000)&255;rom[p+7]=(A+0x8000)>>8
    rom[q+1]=rom[q+2]=0x80;rom[q+6]=(B+0x8000)&255;rom[q+7]=(B+0x8000)>>8
    return 'legenda %d B / mapa %d B'%(len(e),len(e2))
def patch(rom,skill,spirit):
    d=bytearray(lzp.dec(bytes(rom[BLK:BLK+0x2000])))
    label(d,[[0x80,0x81,0x82],[0x92,0x93,0x94],[0xa3,0xa4,0xa5]],skill)
    label(d,[[0xb2,0xb3,0xb4],[0xbe,0xbf,0xc0],[0xcc,0xcd,0xce]],spirit,y0=6,ymax=15)
    e=lzp.enc(bytes(d))
    if len(e)<=4438:
        rom[BLK:BLK+len(e)]=e;return 'in-place %d'%len(e)
    if len(rom)<0x218000:rom.extend(b'\xff'*(0x218000-len(rom)))
    rom[0x210000:0x210000+len(e)]=e
    assert rom[CALL-3:CALL]==bytes([0x8e,0x8e,0xab]) or True
    # f4 8e 8e ab ab a2 00 80 a0 00 74 22 dc a5 80  -> banco C2
    p=CALL-0x0b  # início do PEA
    assert rom[p:p+3]==bytes([0xf4,0x8e,0x8e]),rom[p:p+8].hex()
    rom[p+1]=rom[p+2]=0xc2
    return 'relocado $C2:8000 (%d B)'%len(e)
if __name__=='__main__':
    r=bytearray(open(sys.argv[1],'rb').read())
    print(legend(r))
    if len(sys.argv)>=7:print(patch_orbs(r,sys.argv[4],sys.argv[5],sys.argv[6]))
    r[0x7FDC:0x7FE0]=bytes(4);ck=sum(r)&0xFFFF
    r[0x7FDC:0x7FDE]=(ck^0xFFFF).to_bytes(2,'little');r[0x7FDE:0x7FE0]=ck.to_bytes(2,'little')
    open(sys.argv[1],'wb').write(r)
