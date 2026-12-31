"""Refaz a soma de verificação (LoROM de 4 MB). uso: checksum.py rom.sfc (no lugar)"""
import sys
r = bytearray(open(sys.argv[1], 'rb').read()); assert len(r) == 1 << 22
r[0x7FDC:0x7FE0] = b'\xFF\xFF\0\0'; s = sum(r) & 0xFFFF; r[0x7FDC:0x7FE0] = (s ^ 0xFFFF).to_bytes(2, 'little') + s.to_bytes(2, 'little')
open(sys.argv[1], 'wb').write(r); print('checksum', hex(s))
