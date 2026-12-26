"""Confere as quebras de linha do modo história simulando a janela do jogo (28 colunas x 4 linhas).
uso: python3 tools/check_story.py rom.sfc mapa.json   (mapa.json: gravado por build_story.py, código -> letra)
Falha se uma palavra for partida entre linhas ou se uma linha começar por pontuação ou acabar em aspas de abertura."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import story
COLS, ROWS, SB = 28, 4, 0x3E8000


def windows(rom, inv, i, p, end):
    """janelas de texto da cena: (nº da página, linhas); '\\0' marca quebra automática do motor"""
    lines, page, out = [''], 0, []
    for k in story.tokenize(rom[SB + p:SB + end]):
        if k[0] == 'G' or k[0] == 'SP':
            ch = ' ' if k[0] == 'SP' else inv.get(k[1], '\ufffd')
            if len(lines[-1]) >= COLS:
                lines[-1] += '\0'; lines.append('')
            lines[-1] += ch
        elif k[0] == 'NL':
            lines.append('')
        elif k[0] == 'C' and k[1][:1] in (b'\0', b'\1'):
            if k[1][:1] == b'\1':
                if any(lines): out.append((page, lines))
                lines = ['']
            page += 1
    if any(lines): out.append((page, lines))
    return out


def problems(lines):
    bad = []
    if len(lines) > ROWS: bad.append('mais de 4 linhas')
    for a, b in zip(lines, lines[1:]):
        if a.endswith('\0') and a[:-1][-1:] not in (' ', '') and b[:1] not in (' ', ''): bad.append('palavra partida')
        if re.match(r'\s*[,.;:!?…)]', b) and not re.match(r'\s*\.\.\.', b): bad.append('linha começa por pontuação')
        if re.match(r'\s*"\s*$', b): bad.append('aspas sozinhas na linha')
        if re.search(r'(^|\s)"\0?$', a): bad.append('aspas de abertura no fim da linha')
    return bad


def check(rom, inv, last=57):
    n = 0
    P = story.ptrs(rom)
    for i in range(last):                       # a cena 57 (créditos) tem layout próprio
        for page, lines in windows(rom, inv, i, P[i], P[i + 1]):
            b = problems(lines)
            if b:
                n += 1; print(f'cena {i} pág {page}: {", ".join(sorted(set(b)))}')
                for l in lines: print('   |' + l.replace('\0', '\u21b5') + '|')
    return n


if __name__ == '__main__':
    inv = {int(k): v for k, v in json.load(open(sys.argv[2])).items()}
    n = check(open(sys.argv[1], 'rb').read(), inv); print('janelas com problema:', n); sys.exit(bool(n))
