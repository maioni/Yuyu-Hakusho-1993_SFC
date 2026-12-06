import os
HERE=os.path.dirname(os.path.abspath(__file__))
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
