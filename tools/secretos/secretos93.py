"""Personagens secretos sempre liberados (1993): paletas alternativas + Combate Livre com todos os
lutadores e o modo super, sem digitar a senha (INICIAR com qualquer senha).

Uso: python3 tools/secretos/secretos93.py ROM_traduzida.sfc saida.sfc [--enUS]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'paletas'))
import paletas93  # noqa: E402

if __name__ == '__main__':
    r = bytearray(open(sys.argv[1], 'rb').read())
    open(sys.argv[2], 'wb').write(paletas93.build(r, secretos=True, lang='enUS' if '--enUS' in sys.argv else 'ptBR'))
