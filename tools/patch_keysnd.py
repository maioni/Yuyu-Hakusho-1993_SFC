#!/usr/bin/env python3
"""Rotulos pequenos das telas de SOM (bloco LZ 0x72C60, tile k = sprite-0x80) e TECLAS (bloco 0x76695, k = sprite).
Cada rotulo = sprites 16x16 (4bpp). O anel externo (1 px) fica; o interior e refeito com texto latino.
uso: patch_keysnd.py <rom.sfc> <enUS|ptBR>"""
import sys,os,json
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import lzp
G={k:bytes.fromhex(v) for k,v in json.load(open(os.path.join(HERE,'..','en','latin_glyphs.json'))).items()}
TINY={k:[[int(c) for c in r] for r in v] for k,v in json.load(open(os.path.join(HERE,'..','en','ruby_font3x5.json'))).items()}
TINY['^']=[[0,1,0],[1,1,1],[0,1,0],[0,1,0],[0,1,0]]
TINY['v']=[[0,1,0],[0,1,0],[0,1,0],[1,1,1],[0,1,0]]
def big(t):
    P=set();x=0
    for ch in t:
        if ch==' ':x+=4;continue
        rows=[[(r>>(7-i))&1 for i in range(8)] for r in G[ch]]
        pts={(a,b) for b in range(16) for a in range(8) if rows[b][a]}
        x0=min(a for a,_ in pts);x1=max(a for a,_ in pts)
        P|={(x+a-x0,b) for a,b in pts};x+=x1-x0+2
    return P,x-1
def bigs(t,sc,sy=None):
    if sc>=1 and sy is None:return big(t)
    sy=sc if sy is None else sy
    from PIL import Image
    P=set();x=0
    for ch in t:
        if ch==' ':x+=3;continue
        rows=[[255 if (r>>(7-i))&1 else 0 for i in range(8)] for r in G[ch]]
        im=Image.new('L',(8,16));im.putdata([v for r in rows for v in r])
        w2=max(2,round(8*sc));h2=max(5,round(16*sy))
        im=im.resize((w2,h2),Image.LANCZOS).point(lambda v:255 if v>=110 else 0)
        pts={(a,b) for a in range(w2) for b in range(h2) if im.getpixel((a,b))}
        if not pts:continue
        x0=min(a for a,_ in pts);x1=max(a for a,_ in pts)
        P|={(x+a-x0,b) for a,b in pts};x+=x1-x0+2
    return P,x-1
def tiny(t):
    P=set();x=0
    for ch in t:
        g=TINY[ch]
        for b in range(5):
            for a in range(3):
                if g[b][a]:P.add((x+a,b))
        x+=4
    return P,x-1
def norm(P):
    x0=min(a for a,_ in P);y0=min(b for _,b in P)
    P={(a-x0,b-y0) for a,b in P};return P,max(a for a,_ in P)+1,max(b for _,b in P)+1
# ---- especificacao: (bloco, offset de tile, [grade de sprites (linhas) ], bg, ink, {lang:texto} ou {lang:(esq,dir)})
KEY=(0x76695,0)
SND=(0x72c60,-0x80)
# cada rotulo: (bloco, grade [[t,...],...] , bg, ink, textos, modo)  modo: 'h' horizontal, 'v' vertical (letras empilhadas), 'c' circulo (1 letra)
OUTLINE={0:4,4:4,0x80:3,0x86:3,0xa0:1,0xa4:1,0xa8:3,0xac:3,0xc0:3,0xcc:3,0xc8:1,0xc4:1}   # tile inicial do rotulo (SND) -> indice do contorno
CIRC={0x68:(5,12),0x6a:(13,3),0x6c:(15,7),0x6e:(14,9)}   # (fundo, brilho) de cada botao redondo
LABELS=[
 (SND,[[0x80,0x82,0x84]],9,2,{'enUS':'STEREO','ptBR':'STEREO'},'h'),
 (SND,[[0x86,0x88,0x8a]],10,2,{'enUS':'MONO','ptBR':'MONO'},'h'),
 (SND,[[0xa0,0xa2]],14,8,{'enUS':'MODE','ptBR':'MODO'},'h'),
 (SND,[[0xa4,0xa6]],15,8,{'enUS':'TONE','ptBR':'TOM'},'h'),
 (SND,[[0xa8,0xaa]],11,2,{'enUS':'NORM','ptBR':'NORM'},'h'),
 (SND,[[0xac,0xae]],12,2,{'enUS':'BASS','ptBR':'GRAV'},'h'),
 (SND,[[0xc0,0xc2]],13,2,{'enUS':'MID','ptBR':'MED'},'h'),
 (SND,[[0xcc,0xce]],14,2,{'enUS':'TREB','ptBR':'AGUD'},'h'),
 (SND,[[0xc8,0xca]],12,8,{'enUS':'VOICE','ptBR':'VOZ'},'h'),
 (SND,[[0xc4,0xc6]],8,14,{'enUS':'EXIT','ptBR':'SAIR'},'h'),
 # teclas (verde)
 (KEY,[[0,2]],5,3,{'enUS':'DODGE','ptBR':'ESQUIVA'},'h'),
 (KEY,[[4,6]],5,3,{'enUS':'BLOCK','ptBR':'DEFESA'},'h'),
 (KEY,[[8,10]],5,3,{'enUS':('HIGH','BLK'),'ptBR':('ALTA','DEF')},'h2'),
 (KEY,[[12]],5,3,{'enUS':('LOW',),'ptBR':('BAIX',)},'h1'),
 # teclas (rosa)
 (KEY,[[0x4a,0x4c]],14,3,{'enUS':('HVYv','FIST'),'ptBR':('FORv','SOCO')},'h2'),
 (KEY,[[0x4e]],14,3,{'enUS':('LGTv',),'ptBR':('FRAv',)},'h1'),
 (KEY,[[0x44,0x46]],14,3,{'enUS':('HVY^','FIST'),'ptBR':('FOR^','SOCO')},'h2'),
 (KEY,[[0x48]],14,3,{'enUS':('LGT^',),'ptBR':('FRA^',)},'h1'),
 # rotulos de tecnica / espirito / pulo (2 sprites: palavra + numero)
 (KEY,[[0x22]],8,3,{'enUS':'TEC','ptBR':'TEC'},'h'),
 (KEY,[[0x2a]],11,3,{'enUS':'MP','ptBR':'MP'},'h'),
 (KEY,[[0x0e,0x20]],8,3,{'enUS':'JUMP','ptBR':'PULO'},'h'),
 # botoes redondos (1P/2P usam os mesmos sprites)
 (KEY,[[0x68]],5,1,{'enUS':'T','ptBR':'T'},'c'),
 (KEY,[[0x6a]],5,1,{'enUS':'G','ptBR':'D'},'c'),
 (KEY,[[0x6c]],5,1,{'enUS':'S','ptBR':'E'},'c'),
 (KEY,[[0x6e]],5,1,{'enUS':'P','ptBR':'S'},'c'),
 # caixas verticais 16x32
 (KEY,[[0x60],[0x62]],11,1,{'enUS':'BACK','ptBR':'VOLTAR'},'v'),
 (KEY,[[0x64],[0x66]],11,1,{'enUS':'END','ptBR':'FIM'},'v'),
]
# PT: ordem natural (substantivo + adjetivo) em duas linhas; a 1a linha e comum e atravessa as duas metades (a direita e compartilhada)
PT2={8:('DEFESA','ALTA',''),12:('DEFESA','BAIXA',''),0x44:('SOCO','FORT','^'),0x48:('SOCO','FRAC','^'),0x4a:('SOCO','FORT','v'),0x4e:('SOCO','FRAC','v')}
EN2={8:('HIGH','GUARD',''),12:('LOW','GUARD',''),0x44:('HVY','PUNCH','^'),0x48:('LGT','PUNCH','^'),0x4a:('HVY','PUNCH','v'),0x4e:('LGT','PUNCH','v')}
def tri(ar,x,y):
    R=['..#..','.###.','#####'] if ar=='^' else ['#####','.###.','..#..']
    return {(x+a,y+b) for b,r in enumerate(R) for a,c in enumerate(r) if c=='#'}
def line_pts(t,x0,y0):
    P=set();x=x0
    for ch in t:
        for b in range(5):
            for a in range(3):
                if TINY[ch][b][a]:P.add((x+a,y0+b))
        x+=4
    return P
def main():
    rom=bytearray(open(sys.argv[1],'rb').read());lang=sys.argv[2]
    blocks={}
    for (off,sh) in (KEY,SND):
        blocks[off]=[bytearray(lzp.dec(bytes(rom[off:]))),lzp.size(bytes(rom[off:]))]
    def getpx(d,t,x,y):
        return sum((((d[t*32+y*2+(pl//2)*16+(pl%2)]>>(7-x))&1)<<pl) for pl in range(4))
    def setpx(d,t,x,y,v):
        for pl in range(4):
            o=t*32+y*2+(pl//2)*16+(pl%2)
            if (v>>pl)&1:d[o]|=1<<(7-x)
            else:d[o]&=~(1<<(7-x))&255
    for (blk,grid,bg,ink,txt,mode) in LABELS:
        off,sh=blk;d=blocks[off][0]
        # mapa de pixels do rotulo -> (tile, x, y)
        H=16*len(grid);Wd=16*len(grid[0]) if mode not in ('h1',) else 16
        loc={}
        for gy,row in enumerate(grid):
            for gx,t in enumerate(row):
                k=t+sh
                for dy in range(2):
                    for dx in range(2):
                        for y in range(8):
                            for x in range(8):loc[(gx*16+dx*8+x,gy*16+dy*8+y)]=(k+dx+dy*16,x,y)
        from collections import Counter
        cnt=Counter(getpx(d,tt,px,py) for (x,y),(tt,px,py) in loc.items() if 0<x<Wd-1 and 0<y<H-1)
        for v in (bg,ink):cnt.pop(v,None)
        OL=cnt.most_common(1)[0][0] if cnt else None
        if blk==SND and grid[0][0] in OUTLINE:OL=OUTLINE[grid[0][0]]
        def with_ol(pts):
            if OL is None:return set()
            return {(a+dx,b+dy) for (a,b) in pts for dx in(-1,0,1) for dy in(-1,0,1)}-pts
        t=txt[lang]
        if blk==KEY and ((lang=='ptBR' and grid[0][0] in PT2) or (lang=='enUS' and grid[0][0] in EN2)):
            nsp=len(grid[0])
            if lang=='ptBR':
                l1,l2,ar=PT2[grid[0][0]]
                if ar:   # soco: layout da v1.12 (seta antes do texto, 1a linha atravessa as duas metades)
                    w1=len(l1)*4-1+6;x1=max((32-w1)//2,1)
                    w2=len(l2)*4-1;x2=max((16-w2)//2,1)
                    pts=line_pts(l1,x1+6,3)|line_pts(l2,x2,9)|tri(ar,x1,4)
                else:    # defesa: linha 1 centrada nos 32 px; linha 2 termina no 'A' comum (x=17), ALT|A / BAIX|A
                    w1=len(l1)*4-1
                    pts=line_pts(l1,(32-w1)//2,3)|line_pts(l2[:-1],17-4*(len(l2)-1),9)|line_pts(l2[-1],17,9)
            else:
                var,com,ar=EN2[grid[0][0]]
                wv=len(var)*4-1;xv=max((16-wv)//2,1)
                wc=len(com)*4-1;xc=max((32-wc)//2,1)
                pts=line_pts(var,xv,3)|(tri(ar,18,4) if ar else set())|line_pts(com,xc,9)
            ol2=with_ol(pts)
            for (x,y),(tt,px,py) in loc.items():
                if x==0 or y==0 or y==H-1 or (nsp==2 and x==31):continue
                setpx(d,tt,px,py,ink if (x,y) in pts else (OL if (x,y) in ol2 else bg))
            continue
        if mode in ('h','c','v'):
            if mode=='h':
                P,w,h=big(t) if False else (None,0,0)
                Pb,wb,hb=norm(big(t)[0]);Pt,wt,ht=norm(tiny(t)[0])
                inner=15 if (blk==KEY and grid[0][0] in (0x22,0x2a)) else Wd-4
                P,w,h=Pt,wt,ht
                GS={'enUS':{'tone':1,'ster':1},'ptBR':{'tone':1,'ster':1}}[lang]
                grp='tone' if grid[0][0] in (0xa8,0xac,0xc0,0xcc) else ('ster' if grid[0][0] in (0x80,0x86) else None)
                for sc in ((GS[grp],) if (blk==SND and grp) else ()):
                    Pb,wb,hb=norm(bigs(t,sc)[0]);P,w,h=Pb,wb,hb
                for sc in () if (blk==SND and grp) else (1,0.9,0.85,0.8,0.75,0.7,0.65,0.6,0.55,0.5):
                    Pb,wb,hb=norm(bigs(t,sc)[0])
                    if wb<=inner:P,w,h=Pb,wb,hb;break
                if blk==KEY and grid[0][0] in (0,4):P,w,h=Pt,wt,ht
                if blk==KEY and grid[0][0]==0x22:P,w,h=norm(bigs(t,0.6,1)[0])   # TEC: altura cheia, 15 px de largura
                assert w<=inner+2,(t,w,inner)
                ox=(Wd-w)//2;oy=(H-h)//2
                pts={(ox+a,oy+b) for a,b in P}
                olp=set()
                if OL is not None:
                    olp=with_ol(pts)
                if False:
                    for (a,b) in pts:
                        for dy in(-1,0,1):
                            for dx in(-1,0,1):
                                if (a+dx,b+dy) not in pts:olp.add((a+dx,b+dy))
            elif mode=='c':
                P,w,h=norm(big(t)[0]);pts={((16-w)//2+a,(16-h)//2+b) for a,b in P}
            else:
                pts=set();n=len(t);ch_h=5;gap=1;tot=n*ch_h+(n-1)*gap;y0=(H-tot)//2
                if n>5:   # texto longo: gira 90 graus (le-se de cima para baixo)
                    Pt,wt=tiny(t);y0=(H-wt)//2
                    pts={(6+(4-b),y0+a) for a,b in Pt}
                else:
                  for i,ch in enumerate(t):
                    for b in range(5):
                        for a in range(3):
                            if TINY[ch][b][a]:pts.add((6+a,y0+i*(ch_h+gap)+b))
                olp=with_ol(pts)
            for (x,y),(tt,px,py) in loc.items():
                if x==0 and grid[0][0]==0x22 and blk==KEY and (x,y) in pts:setpx(d,tt,px,py,ink)   # TEC: o T usa a coluna 0
                if x==0 or y==0 or (x==Wd-1 and not (blk==KEY and grid[0][0] in (0x22,0x2a))) or y==H-1:continue
                o=getpx(d,tt,px,py)
                if mode=='c':
                    cb,ch_=CIRC[grid[0][0]]
                    if o not in (cb,ink,ch_):continue
                    setpx(d,tt,px,py,ink if (x,y) in pts else cb);continue
                if mode in ('h','v') and (x,y) in olp and (x,y) not in pts:
                    setpx(d,tt,px,py,OL);continue
                setpx(d,tt,px,py,ink if (x,y) in pts else bg)
        else:
            # h2: duas metades (esq: 16 px com o anel esq.; dir: 16 px com o anel dir.); h1: so a metade esquerda (a direita e compartilhada)
            parts=list(t)
            for pi,s in enumerate(parts):
                P,w,h=norm(tiny(s)[0]);assert w<=15,(s,w)
                ox=pi*16+max((16-w)//2,1 if pi==0 else 0);oy=(H-h)//2
                pts={(ox+a,oy+b) for a,b in P};olh=with_ol(pts)
                for x in range(pi*16,pi*16+16):
                    for y in range(16):
                        if (x,y) not in loc:continue
                        if y==0 or y==15 or (pi==0 and x==0) or (mode=='h2' and pi==1 and x==31):continue
                        tt,px,py=loc[(x,y)]
                        setpx(d,tt,px,py,ink if (x,y) in pts else (OL if (x,y) in olh else bg))
    for off,(d,osz) in blocks.items():
        e=lzp.enc(bytes(d));print(hex(off),len(e),'/',osz)
        if len(e)>osz:raise SystemExit('bloco %x maior'%off)
        rom[off:off+osz]=lzp.pad(e,osz)
    open(sys.argv[1],'wb').write(rom)
main()
