import re,difflib,json,collections,csv
exec(open('align.py').read().split("res=[(i,dec93(ws))")[0])
R='/home/claude/yuyu-hakusho-tokubetsuhen_sfc/'
def tr(path):
    t=open(R+path,encoding='utf-8').read()
    out={}
    for m in re.finditer(r'//POINTER #(\d+) @[^\n]*\n\n#WRITE\(Ptr, \$[0-9A-F]+\)\n//(.*?)<end>\n(.*?)<end>',t,re.S):
        out[int(m.group(1))]=m.group(3).strip()
    return out
EN=tr('enUS/battle_text_enUS.txt'); PT=tr('ptBR/battle_text_PTBR.txt')
print(len(EN),len(PT))
def norm_th(c): return re.sub(r'<\$[0-9A-F]{2}>','',c).replace('～','~').replace('ー','－')
def norm93(s): return re.sub(r'<r[0-9A-F]{2}>','',s).replace('～','~').replace('ー','－')
thn={n:norm_th(com) for n,(ws,com) in TH.items()}
rows=[]
for i,ws in enumerate(S93):
    jp=dec93(ws); j=norm93(jp)
    best=(0,None)
    sk=skel(ws)
    if sk in thskel: best=(1.0,thskel[sk][0]); how='exact'
    else:
        for n,t in thn.items():
            a=j.replace('[','?'); 
            r=difflib.SequenceMatcher(None,re.sub(r'\?k[0-9A-F]{2}\]','?',a),t).ratio()
            if r>best[0]: best=(r,n)
        how='fuzzy'
    r,n=best
    rows.append((i,jp,how,round(r,2),n,EN.get(n,'') if n is not None and r>=0.8 else '',PT.get(n,'') if n is not None and r>=0.8 else ''))
tr93=sum(1 for x in rows if x[5])
print('1993 strings with a TH translation:',tr93,'of',len(rows))
with open('s93_translation.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['idx93','jp','match','score','th_idx','en','pt']); w.writerows(rows)
for x in rows[:12]: print(x)
