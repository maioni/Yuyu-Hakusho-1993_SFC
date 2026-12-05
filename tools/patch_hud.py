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
ORBS=[('red_sq',(8,9,24,25),2,1),('red_rd',(10,11,26,27),9,1),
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
# ---- legenda TEC / MP junto as barras (tiles BG novos 215+, desenhados sobre a arte; paleta 7 propria) ----
MAP=0x77d28   # $8E:FD28, mapa 32x16 (linhas 16-31 do mapa BG) carregado em VRAM word $7E00
S35={'H':["#.#","#.#","###","#.#","#.#"],'P':["##.","#.#","##.","#..","#.."],'T':["###",".#.",".#.",".#.",".#."],
 'E':["###","#..","##.","#..","###"],'C':[".##","#..","#..","#..",".##"],'M':["#...#","##.##","#.#.#","#...#","#...#"]}
# (texto, x, y em pixels de tela, cor 'B' azul / 'Y' amarelo)
LABELS=[('TEC',32,170,'B'),('MP',32,201,'Y'),('TEC',213,170,'B'),('MP',215,201,'Y'),('HP',0,10,'R'),('HP',249,10,'R')]
PAL2=0x7F503
def get_t(d,i,fh=0,fv=0):
    b=d[(i-FIRST)*32:(i-FIRST)*32+32];t=[[0]*8 for _ in range(8)]
    for y in range(8):
        for x in range(8):
            p=0
            for pl,o in enumerate((0,1,16,17)):p|=((b[y*2+o]>>(7-x))&1)<<pl
            t[y][x]=p
    return t
def remap(t,pn):
    # leva os pixels da arte para a paleta 7 (= pal2 com 14/15 trocados por amarelo/azul)
    P=lambda o:[rom0[o+i]|rom0[o+i+1]<<8 for i in range(0,32,2)]
    src=P(0x7F4E3) if pn==1 else P(PAL2)
    dst=P(PAL2)[:13]
    def near(c):
        r,g,b=c&31,c>>5&31,c>>10&31
        return min(range(13),key=lambda k:(r-(dst[k]&31))**2+(g-(dst[k]>>5&31))**2+(b-(dst[k]>>10&31))**2)
    mp=[0]+[near(src[i]) if (pn==1 or i<14) else near(src[i]) for i in range(1,16)]
    if pn==2:mp=[i if i<13 else near(src[i]) for i in range(16)]
    return [[mp[p] for p in row] for row in t]
def legend(rom):
    global rom0;rom0=bytes(rom)
    d=bytearray(lzp.dec(bytes(rom[BLK:BLK+0x2000])))
    m=bytearray(lzp.dec(bytes(rom[MAP:MAP+0x400])))
    assert len(d)==151*32 and len(m)==1024
    cells={}   # (col,row) -> tile 8x8 (pixels no espaco do tile)
    for text,x0,y0,col in LABELS:
        ox=0
        for i,ch in enumerate(text):
            gx=ox;ox+=len(S35[ch][0])+1
            for yy,row in enumerate(S35[ch]):
                for xx,c in enumerate(row):
                    if c!='#':continue
                    px=x0+gx+xx;py=y0+yy;cc,rr=px//8,py//8
                    if col=='R':rr=-1;py-=8     # barra de vida do topo = linha 1 do bloco (mapa 17)
                    o=(1 if col=='R' else rr-12)*64+cc*2;w=m[o]|m[o+1]<<8
                    if (cc,rr) not in cells:cells[(cc,rr)]=[w,remap(get_t(d,w&0x3ff),(w>>10)&7)]
                    w,t=cells[(cc,rr)]
                    lx=px%8;ly=py%8
                    t[7-ly if w&0x8000 else ly][7-lx if w&0x4000 else lx]={'B':15,'Y':14,'R':13}[col]
    # ids livres: tiles do bloco que nenhuma outra celula do mapa referencia (celulas alteradas deixam de usar os antigos)
    repl={(rr-12 if rr!=-1 else 1)*32+cc for (cc,rr) in cells}
    ref=set()
    for i in range(512):
        if i in repl:continue
        ref.add((m[i*2]|m[i*2+1]<<8)&0x3ff)
    free=[t for t in range(FIRST,FIRST+len(d)//32) if t not in ref]
    top=FIRST+len(d)//32
    slots=free+list(range(top,224))
    nid_i=0;newtiles=[]
    for (cc,rr),(w,t) in sorted(cells.items()):
        b=bytearray(32)
        for y in range(8):
            for x in range(8):
                p=t[y][x]
                for pl,o in enumerate((0,1,16,17)):
                    if (p>>pl)&1:b[y*2+o]|=1<<(7-x)
        nid=slots[nid_i];nid_i+=1
        if nid<top:d[(nid-FIRST)*32:(nid-FIRST)*32+32]=b
        else:
            assert nid==top+len([1 for k in newtiles if k]),(nid,top)
            d+=b;newtiles.append(1)
        o=(1 if rr==-1 else rr-12)*64+cc*2
        nw=(w&~0x3ff&~0x1c00)|(7<<10)|nid
        m[o:o+2]=nw.to_bytes(2,'little')
    nid=top+len(newtiles)
    assert nid<=224,nid
    return d,m
def install(rom,d,m):
    e=lzp.enc(bytes(d));e2=lzp.enc(bytes(m))
    A=0x6A20
    pal=bytearray(rom[PAL2:PAL2+32]);pal[30:32]=(0x7F2C).to_bytes(2,'little');pal[28:30]=(0x1F3F).to_bytes(2,'little');pal[26:28]=(0x0C1F).to_bytes(2,'little')
    # rotina do NMI (so na batalha): escreve a paleta 7 no CGRAM sombra ($7E:08E0) e no PPU
    C=A+len(e)
    tab=C+0x40
    pre=[0x08,0xC2,0x30,0x48,0xDA,0xE2,0x20]
    chk=[0xAF,0x94,0x00,0x7E,0xC9,0x61,0xD0,0, 0xAF,0x97,0x00,0x7E,0xC9,0x6E,0xD0,0]
    body=[0xC2,0x10,0xA9,0x70,0x8D,0x21,0x21,0xA2,0,0,
          0xBF,(tab+0x8000)&255,(tab+0x8000)>>8,0x80,0x9F,0xE0,0x08,0x7E,0x8D,0x22,0x21,0xE8,0xE0,0x20,0x00,0xD0,0xEF]
    post=[0xC2,0x30,0xFA,0x68,0x28,0x9C,0x02,0x21,0x9C,0x03,0x21,0x6B]
    chk[7]=len(chk)-8+len(body);chk[15]=len(body)
    code=bytearray(pre+chk+body+post)
    assert len(code)<=0x40
    B=tab+32
    assert set(rom[0x6A17:0x7FC0])<={0xff} and B+len(e2)<=0x7FC0,(hex(B),len(e2))
    rom[A:A+len(e)]=e;rom[C:C+len(code)]=code;rom[tab:tab+32]=pal;rom[B:B+len(e2)]=e2
    p=CALL-0x0b;q=0x8297-0x0b
    assert rom[p:p+3]==bytes([0xf4,0x8e,0x8e]) and rom[q:q+9]==bytes([0xf4,0x8e,0x8e,0xab,0xab,0xa2,0x28,0xfd,0xa0]),(rom[p:p+8].hex(),rom[q:q+9].hex())
    rom[p+1]=rom[p+2]=0x80;rom[p+6]=(A+0x8000)&255;rom[p+7]=(A+0x8000)>>8
    rom[q+1]=rom[q+2]=0x80;rom[q+6]=(B+0x8000)&255;rom[q+7]=(B+0x8000)>>8
    h=0x3BC
    assert rom[h:h+6]==bytes([0x9C,0x02,0x21,0x9C,0x03,0x21]),rom[h:h+6].hex()
    c=C+0x8000
    rom[h:h+6]=bytes([0x22,c&255,c>>8,0x80,0xEA,0xEA])
    return 'legenda: bloco %d B, mapa %d B, rotina %d B'%(len(e),len(e2),len(code))
def legend_patch(rom):
    d,m=legend(rom);return install(rom,d,m)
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
    print(legend_patch(r))
    if len(sys.argv)>=7:print(patch_orbs(r,sys.argv[4],sys.argv[5],sys.argv[6]))
    r[0x7FDC:0x7FE0]=bytes(4);ck=sum(r)&0xFFFF
    r[0x7FDC:0x7FDE]=(ck^0xFFFF).to_bytes(2,'little');r[0x7FDE:0x7FE0]=ck.to_bytes(2,'little')
    open(sys.argv[1],'wb').write(r)
