#!/usr/bin/env python3
"""Render independently decoded synthetic public-address QR; standard library only."""
import hashlib
from pathlib import Path
import struct
import zlib

# QR version 1, error correction M, numeric payload:
# 11111111111111111111111111111112
MATRIX = """111111100001001111111
100000100000101000001
101110101101101011101
101110101111001011101
101110101110101011101
100000101000101000001
111111101010101111111
000000001010100000000
101111100000101111100
011001011110011010111
000101110011100111111
001000010100110000001
101110110111001101010
000000001011011011000
111111100100011010100
100000101111100111100
101110101000110000001
101110101101001101000
101110101001011011000
100000100000011010110
111111101101100111100
"""
assert hashlib.sha256(MATRIX.encode()).hexdigest()=="0e7cab84d625784d06f0180917c3277c109028e509eed5e36d832c091aec49ce"
rows=MATRIX.splitlines()
assert len(rows)==21 and all(len(r)==21 and set(r)<={"0","1"} for r in rows)
w,h=640,480
raster=bytearray(b"\xff"*(w*h))
for y,row in enumerate(rows):
    for x,c in enumerate(row):
        if c=="1":
            for j in range(6):
                offset=(177+y*6+j)*w+117+x*6
                raster[offset:offset+6]=b"\0"*6
assert hashlib.sha256(raster).hexdigest()=="9d7a51bed69606bb1ed76f22f504617722929e5dad5533824c35bba0d18893fa"
def chunk(kind,data):
    return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
raw=b"".join(b"\0"+raster[y*w:(y+1)*w] for y in range(h))
png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,0,0,0,0))+chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b"")
Path(__file__).with_name("qr.png").write_bytes(png)
print("Synthetic QR matrix and raster SHA-256 verified.")
