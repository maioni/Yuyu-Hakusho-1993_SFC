#!/usr/bin/env python3
"""Textos de cabecalho dos menus (faixa marrom no topo): 16 frases pre-renderizadas em tiles 2bpp (bloco LZ 0x6CE87)
e dispostas por um mapa de tiles em 2 linhas x 16 colunas (bloco LZ 0x7DDAB). Redesenha cada frase com a fonte latina 8x16
do jogo (en/latin_glyphs.json), alocando tiles novos so onde ha tinta.
uso: patch_headers.py <rom.sfc> <enUS|ptBR> [preview.png]"""
import sys,os,json
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import lzp
TILES=0x6ce87;MAP=0x7ddab;NAMES_OFF=0x7ba39;MAP2=0x7e9d1
TXT2=('Record mismatch?','Registro errado?')
TXT={ # indice da faixa: (enUS, ptBR)
 0:("START was pressed!","START apertado!"),
 1:("Choose a game mode","Qual modo de jogo?"),
 2:("Choose battle style!","Escolha a luta!"),
 3:("Pick team members!","Escolha os membros!"),
 4:("Enter the password!","Digite a senha!"),
 5:("Set battle order!","Defina a ordem!"),
 6:("Wrong password!","Senha incorreta!"),
 7:("Change the settings.","Mude as opções."),
 8:("Change key layout.","Configure as teclas."),
 9:("Where to start?","Por onde começar?"),
 10:("Not enough fighters!","Faltam lutadores!"),
 11:("Set 1P battle order.","Ordem de luta: 1J"),
 12:("COM battle order.","Ordem de luta: COM"),
 13:("Confirm: {I} and {A}","Confirme: {I} e {A}"),
 14:("Battle order is set!","Ordem definida!"),
 15:("Results are in!","Resultado final!"),
}
G={k:bytes.fromhex(v) for k,v in json.load(open(os.path.join(HERE,'..','en','latin_glyphs.json'))).items()}
ACCM={'´':[(1,0),(2,-1)],'`':[(0,-1),(1,0)],'^':[(0,0),(1,-1),(2,0)],'~':[(0,0),(1,-1),(2,0),(3,-1)]}
ACCB={'Á':('A','´'),'É':('E','´'),'Í':('I','´'),'Ó':('O','´'),'Ú':('U','´'),'Â':('A','^'),'Ê':('E','^'),'Ô':('O','^'),'Ã':('A','~'),'Õ':('O','~'),
      'á':('a','´'),'é':('e','´'),'í':('i','´'),'ó':('o','´'),'ú':('u','´'),'â':('a','^'),'ê':('e','^'),'ô':('o','^'),'ã':('a','~'),'õ':('o','~'),'à':('a','`'),'ç':('c','ç')}
def gbits(ch):
    rows=[[(r>>(7-x))&1 for x in range(8)] for r in G[ch]]
    return rows
def glyph(ch):
    """devolve (pixels {(x,y)}, largura de avanco) com a tinta alinhada em x=0"""
    acc=None
    if ch in 'ºª':
        d1=[(x,y) for y in range(16) for x in range(8) if (G['1'][y]>>(7-x))&1];top=min(y for _,y in d1)
        R=['.#.','#.#','.#.','###'] if ch=='º' else ['.#.','#.#','.##','###']
        return {(a,top+b) for b,r in enumerate(R) for a,c in enumerate(r) if c=='#'},3
    if ch in ACCB:ch,acc=ACCB[ch]
    rows=gbits(ch)
    P={(x,y) for y in range(16) for x in range(8) if rows[y][x]}
    x0=min(x for x,_ in P);x1=max(x for x,_ in P);top=min(y for _,y in P)
    P={(x-x0,y) for x,y in P};w=x1-x0+1
    if acc=='ç':
        cx=w//2;P|={(cx,14),(cx-1,15)}
    elif acc:
        m=ACCM[acc];cx=(w-max(a for a,_ in m))//2
        ytop=top-2 if ch.islower() else top-2
        for a,b in m:P.add((cx+a,ytop+b+1))
    return P,w
def layout(text,yoff=0):
    P=set();x=0
    for ch in text:
        if ch==' ':x+=4;continue
        p,w=glyph(ch)
        P|={(x+a,b+yoff) for a,b in p};x+=w+1
    return P,x-1
def orig_canvas(T,M,s):
    w=[M[i]|M[i+1]<<8 for i in range(0,len(M)-1,2)]
    C=[[0]*128 for _ in range(16)]
    for r in range(2):
        for c in range(16):
            v=w[(s*2+r)*32+c];n=v&0x3ff
            if not n:continue
            hf=(v>>14)&1;vf=(v>>15)&1
            for y in range(8):
                for x in range(8):
                    b=((T[n*16+y*2]>>(7-x))&1)
                    C[r*8+(7-y if vf else y)][c*8+(7-x if hf else x)]=b
    return C
def main():
    rom=bytearray(open(sys.argv[1],'rb').read());lang=sys.argv[2]
    T=bytearray(lzp.dec(bytes(rom[TILES:])));M=bytearray(lzp.dec(bytes(rom[MAP:])))
    tsz=lzp.size(bytes(rom[TILES:]));msz=lzp.size(bytes(rom[MAP:]))
    w=[M[i]|M[i+1]<<8 for i in range(0,len(M)-1,2)]
    pool=sorted({v&0x3ff for v in w if v&0x3ff and (v&0x3ff)>=146})
    assert pool[0]>=1
    canv={}
    for s in range(16):
        txt=TXT[s][0 if lang=='enUS' else 1]
        if '{I}' in txt:
            oc=orig_canvas(T,M,s) if s==13 else None
        yoff=-1
        parts=[];
        P=set();x=0;
        for tok in __import__('re').split(r'(\{I\}|\{A\})',txt):
            if tok=='{I}' or tok=='{A}':
                # icones copiados da frase original (13): botao (cols 0..) e A circulado
                oc=orig_canvas(T,M,13)
                xs,xe=ICON[tok]
                for yy in range(16):
                    for xx in range(xs,xe):
                        if oc[yy][xx]:P.add((x+xx-xs,yy))
                x+=xe-xs+1
            elif tok:
                p,wd=layout(tok,yoff)
                P|={(x+a,b) for a,b in p};x+=wd+1
        width=x-1
        ox=(128-width)//2
        canv[s]={(a+ox,b) for a,b in P}
        assert width<=126,(s,txt,width)
    # aloca tiles
    new={};used=0;cache={}
    cells={}
    for s in range(16):
        for r in range(2):
            for c in range(16):
                px=[[1 if (c*8+x,r*8+y) in canv[s] else 0 for x in range(8)] for y in range(8)]
                key=bytes(v for row in px for v in row)
                cells[(s,r,c)]=key if any(key) else None
    uniq=[]
    for k,v in cells.items():
        if v is not None and v not in cache:
            cache[v]=None;uniq.append(v)
    print('tiles novos:',len(uniq),'pool:',len(pool))
    assert len(uniq)<=len(pool),'faltam tiles'
    ids=dict(zip(uniq,pool))
    for n in pool:T[n*16:n*16+16]=bytes(16)
    for v,n in ids.items():
        for y in range(8):
            b=0
            for x in range(8):b|=v[y*8+x]<<(7-x)
            T[n*16+y*2]=b;T[n*16+y*2+1]=0
    for i in range(len(M)):M[i]=M[i]
    for s in range(16):
        for r in range(2):
            for c in range(16):
                o=((s*2+r)*32+c)*2;k=cells[(s,r,c)]
                val=ids[k] if k is not None else 0
                M[o]=val&255;M[o+1]=val>>8
    # cabecalho da tela "comeca a luta": tiles 46..60 (topo) e 61..75 (base), 15 celulas = 120 px (a celula 45 fica)
    mtxt=("The match begins!","Que comece a luta!")[0 if lang=='enUS' else 1]
    P,cw=layout(mtxt,-1);assert cw<=118,(mtxt,cw);ox=(120-cw)//2
    P={(a+ox,b) for a,b in P}
    T[45*16:45*16+16]=bytes(16)
    for r in range(2):
        for c in range(15):
            n=46+r*15+c
            for y in range(8):
                b=0
                for x in range(8):
                    if (c*8+x,r*8+y) in P:b|=1<<(7-x)
                T[n*16+y*2]=b;T[n*16+y*2+1]=0
    # cabecalho da selecao de personagens: tiles fixos 23..33 (topo) e 34..44 (base), 11 celulas = 88 px
    ctxt=("Who fights?","Quem luta?")[0 if lang=='enUS' else 1]
    P,cw=layout(ctxt,-1);assert cw<=86,(ctxt,cw);ox=(88-cw)//2
    P={(a+ox,b) for a,b in P}
    for r in range(2):
        for c in range(11):
            n=23+r*11+c
            for y in range(8):
                b=0
                for x in range(8):
                    if (c*8+x,r*8+y) in P:b|=1<<(7-x)
                T[n*16+y*2]=b;T[n*16+y*2+1]=0
    # nomes dos lutadores (bloco 0x7BA39 -> VRAM 0xE300): 19 conjuntos de 16 tiles (8 colunas x 2 linhas = 64x16 px)
    NAMES=["Yusuke","Kuwabara","Kurama","Hiei","Genkai","Suzaku","Rinku","Zeru","Chu","Touya","Jin","Risho","Shishi","Suzuki","Karasu","Bui",
           "Toguro Sr." if lang=="enUS" else "Toguro Sr.","Toguro Jr." if lang=="enUS" else "Toguro Jr."]
    NB=bytearray(lzp.dec(bytes(rom[NAMES_OFF:])));nsz=lzp.size(bytes(rom[NAMES_OFF:]))
    for k,nm in enumerate(NAMES):
        P,wd=layout(nm,0);assert wd<=64,(nm,wd);ox=(64-wd)//2
        P={(a+ox,b) for a,b in P}
        for r in range(2):
            for c in range(8):
                t=k*16+r*8+c
                for y in range(8):
                    b=0
                    for x in range(8):
                        if (c*8+x,r*8+y) in P:b|=1<<(7-x)
                    NB[t*16+y*2]=b;NB[t*16+y*2+1]=0
    e=lzp.enc(bytes(NB));print('nomes',len(e),'/',nsz)
    if len(e)>nsz:raise SystemExit('nomes maior que o bloco')
    rom[NAMES_OFF:NAMES_OFF+nsz]=lzp.pad(e,nsz)
    # 2o bloco de frases ($8F:E9D1 -> $7F:1900): frase 6 (indice $16 de $8B:A7AD) = 大会の記録がちがいませんか?
    # (senha do Combate Livre confirmada sem L+R no controle 2). Usa os tiles livres do pool e os da propria frase.
    M2=bytearray(lzp.dec(bytes(rom[MAP2:])));m2sz=lzp.size(bytes(rom[MAP2:]))
    own={(M2[(6*64+i)*2]|M2[(6*64+i)*2+1]<<8)&0x3ff for i in range(64)}-{0}
    other={(M2[i]|M2[i+1]<<8)&0x3ff for i in range(0,len(M2)-1,2) if not 6*128<=i<7*128}
    other|={(M[i]|M[i+1]<<8)&0x3ff for i in range(0,len(M)-1,2)}
    free=sorted(set(pool[len(uniq):])|(own-other))
    t2=TXT2[0 if lang=='enUS' else 1]
    P2,w2=layout(t2,-1);assert w2<=126,(t2,w2);o2=(128-w2)//2
    P2={(a+o2,b) for a,b in P2}
    c2={}
    for r in range(2):
        for c in range(16):
            px=[[1 if (c*8+x,r*8+y) in P2 else 0 for x in range(8)] for y in range(8)]
            key=bytes(v for row in px for v in row)
            if any(key) and key not in c2:
                assert free,'faltam tiles para a frase 22'
                n=free.pop(0);c2[key]=n
                for y in range(8):
                    T[n*16+y*2]=sum(key[y*8+x]<<(7-x) for x in range(8));T[n*16+y*2+1]=0
            o=((6*2+r)*32+c)*2;v=c2[key] if any(key) else 0
            M2[o]=v&255;M2[o+1]=(M2[o+1]&0xfc)|(v>>8)
        for c in range(16,32):
            o=((6*2+r)*32+c)*2;M2[o]=0;M2[o+1]&=0xfc
    e=lzp.enc(bytes(M2));print('frases extra',len(e),'/',m2sz,'tiles livres depois',len(free))
    if len(e)>m2sz:raise SystemExit('bloco de frases extra maior que o original')
    rom[MAP2:MAP2+m2sz]=lzp.pad(e,m2sz)
    for off,data,osz,name in ((TILES,T,tsz,'tiles'),(MAP,M,msz,'mapa')):
        e=lzp.enc(bytes(data))
        print(name,len(e),'/',osz)
        if len(e)>osz:raise SystemExit('bloco %s maior que o original'%name)
        e=lzp.pad(e,osz)
        rom[off:off+osz]=e
    open(sys.argv[1],'wb').write(rom)
    if len(sys.argv)>3:
        from PIL import Image
        im=Image.new('L',(128*2,16*16*2+32),30)
        for s in range(16):
            for (a,b) in canv[s]:
                for dx in range(2):
                    for dy in range(2):im.putpixel((a*2+dx,s*34+b*2+dy),255)
        im.save(sys.argv[3])
ICON={'{I}':(6,19),'{A}':(55,69)}
if __name__=="__main__":main()
