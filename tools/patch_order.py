#!/usr/bin/env python3
"""Tela de ordem da equipe: plaquinhas de posicao (一 二 三 四 大将) = sprites 16x16 no bloco LZ 0x78000.
Redesenha como 1 2 3 4 e CAP (capitao). uso: patch_order.py <rom.sfc> <enUS|ptBR>"""
import sys,os,importlib.util
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import lzp
spec=importlib.util.spec_from_file_location('ph',os.path.join(HERE,'patch_headers.py'));ph=importlib.util.module_from_spec(spec);spec.loader.exec_module(ph)
OFF=0x78000
# (tiles TL,TR,BL,BR de cada sprite 16x16) -> plaquinhas
SP=[(12,13,28,29),(14,15,30,31),(32,33,48,49),(34,35,50,51),(36,37,52,53),(38,39,54,55)]
FILL=['f','e','d','c','5','5']
TXT={'enUS':['1','2','3','4','CAP'],'ptBR':['1º','2º','3º','4º','CAP']}
TXT['enUS'][4]='CAPTAIN';TXT['ptBR'][4]='CAPITÃO'

TT=None
def tiny(text,narrow_i=False):
    """texto 3x5: devolve (pixels,w,h); 'Ã' ganha til na linha de cima"""
    global TT
    if TT is None:
        import json
        TT={c:[[int(q) for q in r] for r in v] for c,v in json.load(open(os.path.join(HERE,'..','en','ruby_font3x5.json'))).items()}
    P=set();x=0;til=('Ã' in text)
    for ch in text:
        b=ch if ch!='Ã' else 'A'
        if b=='I' and narrow_i:
            for r in range(5):P.add((x,r+(1 if til else 0)));
            x+=2;continue
        for r in range(5):
            for a in range(3):
                if TT[b][r][a]:P.add((x+a,r+(1 if til else 0)))
        if ch=='Ã':P|={(x+1,0),(x+2,0)}
        x+=4
    return P,x-1,(6 if til else 5)

SUP={'s':['.##','.#.','##.'],'t':['.#.','###','.#.','.##'],'n':['##.','#.#','#.#'],'d':['..#','.##','#.#','.##'],'r':['.##','#..','#..'],'h':['#..','##.','#.#','#.#']}
def ordEN(k):
    """k=1..4: digito grande + sufixo (st nd rd th) sobrescrito em fonte 3x4"""
    P,w=ph.glyph(str(k))
    ys=[b for _,b in P];top=min(ys);x=w+1
    for ch in ('st','nd','rd','th')[k-1]:
        rows=SUP[ch]
        for b,r in enumerate(rows):
            for a,c in enumerate(r):
                if c=='#':P.add((x+a,top+b+(4-len(rows)) if len(rows)<4 else top+b))
        x+=4
    return P,x-1
CAPW={'enUS':'CAPTAIN','ptBR':'CAPITÃO'}
def getpx(d,t,x,y):
    b=d[t*32:t*32+32];return sum((((b[y*2+o]>>(7-x))&1)<<pl) for pl,o in enumerate((0,1,16,17)))
def setpx(d,t,x,y,v):
    for pl,o in enumerate((0,1,16,17)):
        i=t*32+y*2+o;m=1<<(7-x)
        d[i]=(d[i]|m) if (v>>pl)&1 else (d[i]&~m)
def main():
    rom=bytearray(open(sys.argv[1],'rb').read());lang=sys.argv[2]
    d=bytearray(lzp.dec(bytes(rom[OFF:])));sz=lzp.size(bytes(rom[OFF:]))
    txt=TXT[lang]
    groups=[(0,),(1,),(2,),(3,),(4,5)]
    for gi,g in enumerate(groups):
        W=16*len(g)
        # fundo: interior com a cor da placa, borda 6 preservada
        for si,s in enumerate(g):
            for Y in range(16):
                for X in range(16):
                    if 1<=X<=14 and 1<=Y<=14:
                        t=SP[s][(Y//8)*2+X//8];setpx(d,t,X%8,Y%8,int(FILL[s],16))
        # texto
        P=set();x=0
        if gi==4:
            P,w,_h=tiny(txt[gi])
            ys=[b for _,b in P];h=max(ys)-min(ys)+1;ox=(W-w)//2;oy=1+(14-h)//2-min(ys)
            for a,b in P:
                X=a+ox;Y=b+oy;g_=g[X//16];t=SP[g_][(Y//8)*2+(X%16)//8];setpx(d,t,X%8,Y%8,2)
            continue
        if lang=='enUS' and gi<4:
            P,w=ordEN(gi+1);x=w+1
        else:
          for ch in txt[gi]:
            p,w=ph.glyph(ch)
            if gi<4 and ch not in 'ºª':p=p|{(a+1,b) for a,b in p};w+=1
            P|={(x+a,b) for a,b in p};x+=w+1
        w=x-1
        ys=[b for _,b in P];h=max(ys)-min(ys)+1
        ox=(W-w)//2;oy=1+(14-h)//2-min(ys)
        for a,b in P:
            X=a+ox;Y=b+oy
            if not(1<=X<=W-2 and 1<=Y<=14):continue
            s=g[X//16];t=SP[s][(Y//8)*2+(X%16)//8];setpx(d,t,X%8,Y%8,2)
    e=lzp.enc(bytes(d));print('order',len(e),'/',sz);assert len(e)<=sz
    rom[OFF:OFF+sz]=lzp.pad(e,sz)
    open(sys.argv[1],'wb').write(rom)

# ---- caixas azuis do centro (tela "Ordem definida!"/"Resultado final!"): bloco LZ 0x7E1B7 = 8 sprites 16x16
#      k0 先, k1 鋒, k2 次, k3 中, k4 堅, k5 副, k6 将, k7 大 ; caixas: 先鋒=k0+k1, 次鋒=k2+k1, 中堅=k3+k4, 副将=k5+k6, 大将=k7+k6
#      (k1 e k6 sao compartilhados -> ficam em branco; o texto vai na metade esquerda)
def boxes(rom):
    import json
    OFFB=0x7e1b7
    d=bytearray(lzp.dec(bytes(rom[OFFB:])));sz=lzp.size(bytes(rom[OFFB:]))
    def sprpx(k,x,y):return getpx(d,2*k+(x//8)+(y//8)*16,x%8,y%8)
    def sprset(k,x,y,v):setpx(d,2*k+(x//8)+(y//8)*16,x%8,y%8,v)
    TINY={c:[[int(q) for q in r] for r in v] for c,v in json.load(open(os.path.join(HERE,'..','en','ruby_font3x5.json'))).items()}
    for k in range(8):
        for y in range(16):
            for x in range(16):
                if 1<=y<=14 and (x>=1 if k not in (1,4,6) else x<=14):sprset(k,x,y,7)
    baseL=[[sprpx(0,x,y) for x in range(16)] for y in range(16)]
    baseR=[[sprpx(1,x,y) for x in range(16)] for y in range(16)]
    def text(k,t):
        if t=='CAP':
            P,w,h=tiny(CAPW[sys.argv[2]])
            ox=2;oy=(16-h)//2
            for dx,dy,v in ((1,1,3),(0,0,2)):
                for a,b in P:
                    X=a+ox+dx;Y=oy+b+dy
                    if X<16:sprset(7,X,Y,v)
                    else:sprset(6,X-16,Y,v)
            return
        else:
            if t in('1st','2nd','3rd','4th'):P,w=ordEN(int(t[0]))
            else:P,w=ph.layout(t)
            ys=[b for _,b in P];y0=min(ys);P={(a,b-y0) for a,b in P};h=max(b for _,b in P)+1
        ox=1+(15-(w+1))//2;oy=(16-h)//2
        for a,b in P:sprset(k,ox+a+1,oy+b+1,3)
        for a,b in P:sprset(k,ox+a,oy+b,2)
    O=['1º','2º','3º','4º'] if sys.argv[2]=='ptBR' else ['1st','2nd','3rd','4th']
    for k,t in ((0,O[0]),(2,O[1]),(3,O[2]),(5,O[3]),(7,'CAP')):text(k,t)
    if sys.argv[2]=='ptBR':
        # esquerda: so o numero, encostado no meio da caixa; direita (k1,k4 compartilhados): o simbolo ordinal
        for k,t in ((0,O[0]),(2,O[1]),(3,O[2]),(5,O[3])):
            for y in range(16):
                for x in range(16):
                    if 1<=y<=14 and x>=1:sprset(k,x,y,7)
            Pd,wd=ph.layout(t[0]);ys=[b for _,b in Pd];y0=min(ys);Pd={(a,b-y0) for a,b in Pd};h=max(b for _,b in Pd)+1
            oy=(16-h)//2;ox=14-wd
            for dx,dy,v in ((1,1,3),(0,0,2)):
                for a,b in Pd:sprset(k,ox+a+dx,oy+b+dy,v)
        Po,wo=ph.glyph('º');ytop=min(b for _,b in ph.layout('1')[0])
        dh=max(b for _,b in ph.layout('1')[0])-ytop+1;oy=(16-dh)//2
        for k in (1,4):
            for y in range(16):
                for x in range(16):
                    if 1<=y<=14 and x<=14:sprset(k,x,y,7)
            for dx,dy,v in ((1,1,3),(0,0,2)):
                for a,b in Po:sprset(k,2+a+dx,oy+b+dy,v)
    e=lzp.enc(bytes(d));print('boxes',len(e),'/',sz);assert len(e)<=sz
    rom[OFFB:OFFB+sz]=lzp.pad(e,sz)
main_orig=main
def main2():
    rom=bytearray(open(sys.argv[1],'rb').read())
    open(sys.argv[1],'wb').write(rom)
    main_orig()
    rom=bytearray(open(sys.argv[1],'rb').read());boxes(rom);open(sys.argv[1],'wb').write(rom)
main2()
