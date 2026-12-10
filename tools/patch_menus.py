#!/usr/bin/env python3
"""Placas dos menus do 1993 (sprites 16x16, blocos LZ em tabela de 8 B em $8B:A260 = arquivo 0x5A260+8*n: dest(2) pal(3) gfx(3)).
Redesenha a faixa do rotulo de cada placa com a fonte pixel (tools/bigfont2.py, a mesma do Tokubetsu-hen).
Uso: patch_menus.py <rom.sfc> <enUS|ptBR> [preview.png]"""
import sys,os,json
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import lzp,bigfont2 as bf
TABLE=0x5a260
def rows(y,xs,ts):return [(x,y,t) for x,t in zip(xs,ts)]
X6=[24,40,56,72,88,104]
LEFT=(rows(92,X6,[0x00,0x02,0x04,0x06,0x08,0x0a])+rows(108,X6,[0x0c,0x0e,0x20,0x22,0x24,0x26])+rows(124,X6,[0x28,0x2a,0x2c,0x2e,0x40,0x42])
     +rows(140,X6,[0x44,0x46,0x48,0x4a,0x4c,0x4e])+rows(156,X6,[0x60,0x62,0x64,0x66,0x68,0x6a]))
X8=[80,96,112,128,144,160]
Y6=[136,152,168,184,200,216]
RIGHT=(rows(92,Y6,[0x80,0x82,0x84,0x86,0x88,0x8a])+rows(108,Y6,[0x8c,0x8e,0xa0,0xa2,0xa4,0xa6])+rows(124,Y6,[0xa8,0xaa,0xac,0xae,0xc0,0xc2])
      +rows(140,Y6,[0xc4,0xc6,0xc8,0xca,0xcc,0xce])+rows(156,Y6,[0xe0,0xe2,0xe4,0xe6,0xe8,0xea]))
# nome: (entrada da tabela, tile base do bloco, paleta OBJ, sprites, faixa (x,y,w,h) em coordenadas de tela, {lang: texto}, (xscap,capair,gap))
PLATES={
 'story':(0,0x00,0,LEFT,(26,150,92,12),{'enUS':'STORY','ptBR':'HISTÓRIA'},(0.8,2,1)),
 'free': (1,0x80,1,RIGHT,(138,150,92,12),{'enUS':'FREE BATTLE','ptBR':'COMBATE LIVRE'},(0.56,1,1)),
 'taiman':(3,0x00,0,LEFT,(26,150,92,12),{'enUS':'ONE ON ONE','ptBR':'UM CONTRA UM'},(0.8,2,1)),
 'team':(4,0x00,0,LEFT,(26,150,92,12),{'enUS':'TEAM BATTLE','ptBR':'EM EQUIPE'},(0.56,1,1)),
 # placas ja em ingles no original: so o ptBR e redesenhado
 'option':(8,0,2,rows(176,X8,[0,2,4,6,8,10])+rows(192,X8,[12,14,32,34,36,38]),(90,184,76,16),{'ptBR':'OPÇÕES'},(0.8,2,1)),
 'newgame':(9,0,2,rows(160,X6,[0,2,4,6,8,10])+rows(176,X6,[12,14,32,34,36,38]),(32,168,80,16),{'ptBR':'NOVO JOGO'},(0.6,1,1)),
 'password':(9,0,2,rows(160,Y6,[40,42,44,46,64,66])+rows(176,Y6,[68,70,72,74,76,66]),(146,168,72,16),{'ptBR':'SENHA'},(0.8,2,1)),
 'key':(10,0,1,rows(92,X6,[0,2,4,6,8,10])+rows(108,X6,[12,14,32,34,36,38])+rows(124,X6,[40,42,44,46,64,66])+rows(140,X6,[68,70,72,74,76,78])+rows(156,X6,[96,98,100,102,104,106]),(26,150,92,12),{'enUS':'KEY CONFIG','ptBR':'TECLAS'},(0.8,2,1)),
 'sound':(11,0,0,rows(92,Y6,[0,2,4,6,8,10])+rows(108,Y6,[12,14,32,34,36,38])+rows(124,Y6,[40,42,44,46,64,66])+rows(140,Y6,[68,70,72,74,76,78])+rows(156,Y6,[96,98,100,102,104,106]),(138,150,92,12),{'enUS':'SOUND','ptBR':'SOM'},(0.8,2,1)),
}
KMAX={('story','ptBR'):14,('free','ptBR'):11,('free','enUS'):18,('key','ptBR'):20}
 # placas 1P VS COM / 1P VS 2P (em ingles no original): ptBR troca so o 'P' por 'J' (Jogador); retoque minimo p/ o bloco LZ nao crescer
VSJ={'vscom':(5,0x80,1,rows(140,[24,40,56,72,88,104],[128,130,132,134,136,138])+rows(156,[24,40,56,72,88,104],[140,142,160,162,164,166])+rows(172,[24,40,56,72,88,104],[168,170,172,174,192,194])+rows(188,[24,40,56,72,88,104],[196,198,200,202,204,206])+rows(204,[24,40,56,72,88,104],[224,226,228,230,232,234]),(24,128)),
'vs2p':(7,0,2,rows(140,[136,152,168,184,200,216],[0,2,4,6,8,10])+rows(156,[136,152,168,184,200,216],[12,14,32,34,36,38])+rows(172,[136,152,168,184,200,216],[40,42,44,46,64,66])+rows(188,[136,152,168,184,200,216],[68,70,72,74,76,78])+rows(204,[136,152,168,184,200,216],[96,98,100,102,104,106]),(136,128)),}
EXTRA={}
SPR_START=[(x,160,t) for x,t in zip(range(64,160,16),[68,70,72,74,76,78])]+[(x,176,t) for x,t in zip(range(64,160,16),[100,102,104,106,108,110])]
ACC={'~':[(0,1),(1,0),(2,1),(3,0)],'´':[(0,1),(1,0)],'`':[(0,0),(1,1)],'^':[(0,1),(1,0),(2,1)]}
BASE={'Ã':('A','~'),'Õ':('O','~'),'É':('E','´'),'Ê':('E','^'),'Á':('A','´'),'Â':('A','^'),'Í':('I','´'),'Ó':('O','´'),'Ô':('O','^'),'Ú':('U','´'),'À':('A','`'),'Ç':('C','ç')}
EXTRA[id(PLATES['password'][4])]=[(218,168,6,16)]
def layout(text,gap,capair):
    out=set();x=0;prev=None;base=0
    for ch in text:
        if ch==' ':x+=4;prev=None;continue
        b,a=BASE.get(ch,(ch,None))
        P,w=bf.raster(b)
        if prev is not None:x+=capair
        for (px,py) in P:out.add((x+px,py))
        base=max(base,max(py for _,py in P))
        if a:
            cx=x+w//2
            if a=='ç':out.add((cx,base+1))
            else:
                for (dx,dy) in ACC[a]:out.add((cx-2+dx,dy-3))
        x+=w+gap;prev=ch
    return out,x-gap
def get_sheet(d,cols=16):
    nt=len(d)//32;im={}
    for t in range(nt):
        b=d[t*32:t*32+32]
        for y in range(8):
            for x in range(8):
                p=0
                for pl,o in enumerate((0,1,16,17)):p|=((b[y*2+o]>>(7-x))&1)<<pl
                im[((t%cols)*8+x,(t//cols)*8+y)]=p
    return im
def put_sheet(im,nt,cols=16):
    d=bytearray(nt*32)
    for t in range(nt):
        for y in range(8):
            b=[0,0,0,0]
            for x in range(8):
                p=im[((t%cols)*8+x,(t//cols)*8+y)]
                for pl in range(4):b[pl]|=((p>>pl)&1)<<(7-x)
            d[t*32+y*2],d[t*32+y*2+1],d[t*32+16+y*2],d[t*32+16+y*2+1]=b
    return bytes(d)
def edit(d,spr,tile0,strip,text,font,clear_all=False,yoff=0):
    """d: bloco descomprimido; retorna (novo bloco, preview-info)"""
    im=get_sheet(d)
    # mapa tela -> (px da folha)
    m={}
    for (sx,sy,t) in spr:
        t-=tile0
        for dy in range(2):
            for dx in range(2):
                tt=t+dx+dy*16
                for y in range(8):
                    for x in range(8):
                        m[(sx+dx*8+x,sy+dy*8+y)]=((tt%16)*8+x,(tt//16)*8+y)
    x0,y0,w,h=strip
    cnt={}
    for y in range(y0,y0+h):
        for x in range(x0,x0+w):
            v=im[m[(x,y)]];cnt[v]=cnt.get(v,0)+1
    FILL=8 if clear_all else 2
    bg=max((k for k in cnt if k not in (1,2,8)),key=lambda k:cnt[k])
    for y in range(y0,y0+h):
        for x in range(x0,x0+w):
            if im[m[(x,y)]] in (1,2,8):im[m[(x,y)]]=bg
    for (rx,ry,rw,rh) in EXTRA.get(id(strip),()):
        for y in range(ry,ry+rh):
            for x in range(rx,rx+rw):
                if (x,y) in m and im[m[(x,y)]] in (1,8):im[m[(x,y)]]=bg
    xs,air,gap=font
    bf.XSCAP=xs;bf.CAPAIR=air;bf.BRUSH2=False;bf.YS=0.82
    P,tw=layout(text,gap,air)
    ys=[y for _,y in P];top=min(ys);bot=max(ys);th=bot-top+1
    ox=x0+(w-tw)//2;oy=y0+(h-th)//2-top+1+yoff
    pts={(ox+px,oy+py) for px,py in P}
    for (x,y) in pts:
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                q=(x+dx,y+dy)
                if q not in pts and q in m and y0<=q[1]<y0+h and x0<=q[0]<x0+w:im[m[q]]=1
    for q in pts:
        if q in m:im[m[q]]=FILL
    return put_sheet(im,len(d)//32),bg,(tw,th)
def edit_start(d,text):
    im=get_sheet(d);m={}
    for (sx,sy,t) in SPR_START:
        for dy in range(2):
            for dx in range(2):
                tt=t+dx+dy*16
                for y in range(8):
                    for x in range(8):m[(sx+dx*8+x,sy+dy*8+y)]=((tt%16)*8+x,(tt//16)*8+y)
    for (sx,sy,t) in ((160,160,96),(176,160,98)):
        for dy in range(2):
            for dx in range(2):
                tt=t+dx+dy*16
                for y in range(8):
                    for x in range(8):m[(sx+dx*8+x,sy+dy*8+y)]=((tt%16)*8+x,(tt//16)*8+y)
    for (sx,sy,t) in ((160,176,102),(176,176,100)):      # espelhados (hflip)
        for dy in range(2):
            for dx in range(2):
                tt=t+(1-dx)+dy*16
                for y in range(8):
                    for x in range(8):m[(sx+dx*8+x,sy+dy*8+y)]=((tt%16)*8+(7-x),(tt//16)*8+y)
    for y in range(169,183):
        for x in range(97,172):
            if im[m[(x,y)]]==8:im[m[(x,y)]]=1
    bf.XSCAP=0.75;bf.CAPAIR=2;bf.BRUSH2=True;bf.YS=1.3
    P,tw=layout(text,1,2)
    ys=[y for _,y in P];top=min(ys);th=max(ys)-top+1
    ox=97+(63-tw)//2;oy=169+(14-th)//2-top
    for (px,py) in P:
        q=(ox+px,oy+py)
        if q in m:im[m[q]]=8
    return put_sheet(im,len(d)//32),(tw,th)

JMASK=["...xxxxxxxx",".....xxxx..",".......xx..",".......xx..",".......xx..",".......xx..",".......xx..",".......xx..","x......xx..","xx....xxx..",".xxxxxxx..."]   # J de 11 linhas (altura do "1"), perna longa
JM=[(r,21+c) for r,row in enumerate(JMASK) for c,ch in enumerate(row) if ch=='x']
def vsj(cur,rom):
    for name,(ent,tile0,pal,spr,_) in VSJ.items():
        e=TABLE+8*ent;g=rom[e+5:e+8];off=((g[2]&0x7f)<<15)|((g[1]<<8|g[0])&0x7fff)
        key=[k for k,v in cur.items() if v[0]==off]
        k=key[0] if key else ent
        if k not in cur:cur[k]=[off,lzp.dec(bytes(rom[off:off+0x4000])),lzp.size(bytes(rom[off:off+0x8000]))]
        d=cur[k][1];im=get_sheet(d);m={}
        for (sx,sy,t) in spr:
            t-=tile0
            for dy in range(2):
                for dx in range(2):
                    tt=t+dx+dy*16
                    for y in range(8):
                        for x in range(8):m[(sx+dx*8+x,sy+dy*8+y)]=((tt%16)*8+x,(tt//16)*8+y)
        x0=spr[0][0];bg=im[m[(x0+14,199)]]
        for off2 in ((0,) if name=='vscom' else (0,58)):      # vs2p: 1P e 2P
            for y in range(198,210):
                for x in range(x0+18+off2,x0+33+off2):
                    if im[m[(x,y)]] in (1,2):im[m[(x,y)]]=bg
            body={(x0+c+off2,199+r) for r,c in JM}
            for q in body:im[m[q]]=2
            for (x,y) in body:
                for dx in(-1,0,1):
                    for dy in(-1,0,1):
                        q=(x+dx,y+dy)
                        if q not in body and im[m[q]]==bg:im[m[q]]=1
        if name=='vscom':      # COM -> CPU
            for y in range(198,210):
                for x in range(x0+57,x0+95):
                    if im[m[(x,y)]] in (1,2):im[m[(x,y)]]=bg
            L={'C':[".xxxxxxx.","xxxxxxxxx","xx.....xx"]+["xx......."]*4+["xx.....xx","xxxxxxxxx",".xxxxxxx."],
               'P':["xxxxxxxx.","xxxxxxxxx"]+["xx.....xx"]*2+["xxxxxxxxx","xxxxxxxx."]+["xx......."]*4,
               'U':["xx.....xx"]*8+["xxxxxxxxx",".xxxxxxx."]}
            body={(x0+59+i*12+c,199+r) for i,ch in enumerate('CPU') for r,row in enumerate(L[ch]) for c,v in enumerate(row) if v=='x'}
            for q in body:im[m[q]]=2
            for (x,y) in body:
                for dx in(-1,0,1):
                    for dy in(-1,0,1):
                        q=(x+dx,y+dy)
                        if q not in body and q in m and im[m[q]]==bg:im[m[q]]=1
        cur[k][1]=put_sheet(im,len(d)//32)
def main(rom_path,lang,prev=None):
    rom=bytearray(open(rom_path,'rb').read());info={};cur={}
    for name,(ent,tile0,pal,spr,strip,texts,font) in PLATES.items():
        if lang not in texts:continue
        e=TABLE+8*ent;g=rom[e+5:e+8]
        off=((g[2]&0x7f)<<15)|((g[1]<<8|g[0])&0x7fff)
        if ent not in cur:
            d=lzp.dec(bytes(rom[off:off+0x4000]));cur[ent]=[off,d,lzp.size(bytes(rom[off:off+0x8000]))]
        off,d,orig=cur[ent];best=None
        for k in range(KMAX.get((name,lang),20),5,-1):              # maior largura de letra que ainda cabe no espaco original
            f=(k/20.0,font[1],font[2]);nd,bg,sz=edit(d,spr,tile0,strip,texts[lang],f,name in ('option','newgame','password'),(-1 if lang=='ptBR' else 0) if name=='story' else 0);enc=lzp.enc(nd)
            if len(enc)<=orig and sz[0]<=strip[2]-4:best=(nd,bg,sz,enc,k/20.0);break
        if not best:raise SystemExit('bloco %s: nao coube (%d > %d)'%(name,len(enc),orig))
        nd,bg,sz,enc,xsel=best;info[name]=(off,orig,len(enc),bg,sz,xsel);cur[ent][1]=nd
    if lang=='ptBR':
        vsj(cur,rom)
        e=TABLE+16;g=rom[e+5:e+8];off=((g[2]&0x7f)<<15)|((g[1]<<8|g[0])&0x7fff)
        d=lzp.dec(bytes(rom[off:off+0x8000]));nd,sz=edit_start(d,'INICIAR');info['start']=(off,sz)
        cur[2]=[off,nd,lzp.size(bytes(rom[off:off+0x8000]))]
    for ent,(off,d,orig) in cur.items():
        enc=lzp.enc(d)
        if len(enc)>orig:raise SystemExit('entrada %d: %d > %d'%(ent,len(enc),orig))
        rom[off:off+len(enc)]=enc;rom[off+len(enc):off+orig]=b'\xff'*(orig-len(enc))
    open(rom_path,'wb').write(rom);return info
if __name__=='__main__':
    print(main(sys.argv[1],sys.argv[2]))
