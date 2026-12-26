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
# ---- letras das barras, na camada BG3 (a mesma das barras coloridas), por cima da arte original ----
# Antes eram tiles da BG1 com a paleta 7 refeita a cada quadro: os golpes que usam a paleta 7 pintavam quadrados
# à volta das letras. Na BG3 as linhas 21 e 25 e os cantos da linha 1 estão sempre vazios, e as cores são as das barras.
S35={'H':["#.#","#.#","###","#.#","#.#"],'P':["##.","#.#","##.","#..","#.."],'T':["###",".#.",".#.",".#.",".#."],
 'E':["###","#..","##.","#..","###"],'C':[".##","#..","#..","#..",".##"],'M':["#...#","##.##","#.#.#","#...#","#...#"]}
T0=0x1F0                                        # tiles BG3 com os dígitos 0-F de depuração, que nunca aparecem no jogo
BG3T,BG3M=0x1000,0x3C00                         # endereços na VRAM (palavras)
# texto, (linha, coluna em px a partir da 1.ª célula) de cada cópia, paleta BG3 (cor 2 = letra, cor 3 = preto)
LETRAS=[('TEC',1,((21,4),),3),('TEC',4,((21,26),),3),('MP',1,((25,4),),2),('MP',6,((25,26),),2),('HP',0,((1,0),(1,31)),1)]
def letras(rom):
    """tabela: endereço na VRAM, n.º de palavras, palavras"""
    prox=T0;tab=[]
    for txt,x0,pos,pal in LETRAS:
        w=sum(len(S35[c][0])+1 for c in txt)-1;nc=(x0+w+7)//8
        px=[[0]*(nc*8+2) for _ in range(10)];x=x0+1;P=[]
        for c in txt:
            P+=[(x+i,y+2) for y,r in enumerate(S35[c]) for i,v in enumerate(r) if v=='#'];x+=len(S35[c][0])+1
        for a,b in P:
            for dx in(-1,0,1):
                for dy in(-1,0,1):px[b+dy][a+dx]=3
        for a,b in P:px[b][a]=2
        ids=[]
        for k in range(nc):
            t=[]
            for y in range(8):
                r=px[y+1][k*8+1:k*8+9];t.append(sum((v&1)<<(7-i) for i,v in enumerate(r))|sum((v>>1)<<(7-i) for i,v in enumerate(r))<<8)
            tab.append((BG3T+prox*8,t));ids.append(prox);prox+=1
        for l,c in pos:tab.append((BG3M+l*32+c,[0x2000|pal<<10|i for i in ids]))
    assert prox<=T0+16
    w=lambda v:v.to_bytes(2,'little')
    C=0x6A20;P=C+0x70;D=P+2*len(tab)              # rotina, posições dos itens, itens
    t=b''.join(w(a)+w(len(d))+b''.join(map(w,d)) for a,d in tab);pos=[];o=0
    for _,d in tab:pos.append(o);o+=4+2*len(d)
    L=lambda o:(w(o+0x8000)+b'\x80').hex();IDX='20fe7f'
    # no NMI, só na cena parada da luta: quatro itens por quadro, em roda (repõe tudo sozinho)
    item=(f"af{IDX} c9{w(len(tab)).hex()} 9003 a90000 48 1a 8f{IDX} 68 0a aa bf{L(P)} aa"   # n.º do item, validado
          f"bf{L(D)} 8d1621 bf{L(D+2)} 5a a8"                                               # endereço, n.º de palavras
          f"bf{L(D+4)} 8d1821 e8 e8 88 d0f4 7a 88")
    item=bytes.fromhex(item);item+=b'\xd0'+bytes([(-len(item)-2)&255])
    corpo=bytes.fromhex('a9808d1521 c220 a00400')+item
    t2=bytes.fromhex('af97007ec96ed0')+bytes([len(corpo)])
    t1=bytes.fromhex('af94007ec961d0')+bytes([len(t2)+len(corpo)])
    code=bytes.fromhex('08c23048da5ae220')+t1+t2+corpo+bytes.fromhex('c2307afa68289c02219c03216b')
    t=b''.join(map(w,pos))+t
    assert C+len(code)<=P and set(rom[0x6A17:P+len(t)])<={0xff},len(code)
    rom[C:C+len(code)]=code;rom[P:P+len(t)]=t
    h=0x3BC
    assert rom[h:h+6]==bytes([0x9C,0x02,0x21,0x9C,0x03,0x21]),rom[h:h+6].hex()
    rom[h:h+6]=bytes.fromhex('22'+L(C)+'eaea')
    return 'letras das barras: rotina %d B, tabela %d B'%(len(code),len(t))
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
    print(letras(r))
    if len(sys.argv)>=7:print(patch_orbs(r,sys.argv[4],sys.argv[5],sys.argv[6]))
    r[0x7FDC:0x7FE0]=bytes(4);ck=sum(r)&0xFFFF
    r[0x7FDC:0x7FDE]=(ck^0xFFFF).to_bytes(2,'little');r[0x7FDE:0x7FE0]=ck.to_bytes(2,'little')
    open(sys.argv[1],'wb').write(r)
