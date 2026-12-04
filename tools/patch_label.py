#!/usr/bin/env python3
"""Rotulos do modo de combate na selecao de personagens (sprites 16x16 em 4bpp, bloco LZ 0x78000, tile k = sprite 0x80+k):
TAIMAN (タイマン勝負) e TEAM (チーム戦). Indices: 6 borda, 9 fundo, 8 contorno, 4 texto.
uso: patch_label.py <rom.sfc> <enUS|ptBR>"""
import sys,os,json
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import lzp
OFF=0x78000
G={k:bytes.fromhex(v) for k,v in json.load(open(os.path.join(HERE,'..','en','latin_glyphs.json'))).items()}
LAB={'taiman':([40,42,44,46,64],{'enUS':'ONE ON ONE','ptBR':'UM A UM'}),
     'team':([66,68,70,72,74],{'enUS':'TEAM BATTLE','ptBR':'EM EQUIPE'})}
def glyph(ch):
    rows=[[(r>>(7-x))&1 for x in range(8)] for r in G[ch]]
    P={(x,y) for y in range(16) for x in range(8) if rows[y][x]}
    x0=min(x for x,_ in P);x1=max(x for x,_ in P)
    return {(x-x0,y) for x,y in P},x1-x0+1
def layout(t):
    P=set();x=0
    for ch in t:
        if ch==' ':x+=4;continue
        p,w=glyph(ch);P|={(x+a,b) for a,b in p};x+=w+1
    return P,x-1
def main():
    rom=bytearray(open(sys.argv[1],'rb').read());lang=sys.argv[2]
    d=bytearray(lzp.dec(bytes(rom[OFF:])));osz=lzp.size(bytes(rom[OFF:]))
    def getpx(t,x,y):
        b=[d[t*32+y*2+k*16] for k in range(2)]+[d[t*32+y*2+1+k*16] for k in range(2)]
        return sum(((b[k]>>(7-x))&1)<<k for k in range(4))
    def setpx(t,x,y,v):
        for k in range(2):
            for pl,o in ((2*k,t*32+y*2+k*16),(2*k+1,t*32+y*2+1+k*16)):
                pass
        for pl in range(4):
            o=t*32+y*2+(pl//2)*16+(pl%2)
            if (v>>pl)&1:d[o]|=1<<(7-x)
            else:d[o]&=~(1<<(7-x))&255
    for name,(tops,txt) in LAB.items():
        text=txt[lang]
        P,w=layout(text);assert w<=76,(text,w)
        ox=1+(78-w)//2
        pts={(ox+a,b-1) for a,b in P}      # tinta nas linhas 3..12
        for y in range(1,15):
            for x in range(1,79):
                v=9
                if (x,y) in pts:v=4
                else:
                    for dy in(-1,0,1):
                        for dx in(-1,0,1):
                            if (x+dx,y+dy) in pts:v=8
                tx=x//16;ty=y//8;tile=tops[x//16]+((x%16)//8)+(y//8)*16
                setpx(tile,x%8,y%8,v)
    e=lzp.enc(bytes(d));print('rotulos',len(e),'/',osz)
    if len(e)>osz:raise SystemExit('bloco maior')
    rom[OFF:OFF+osz]=lzp.pad(e,osz)
    open(sys.argv[1],'wb').write(rom)
main()
