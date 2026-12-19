# Read/write SIR0 ms_*.bin message tables (PSP, little-endian).
import struct
def ptrlocs(d):
    poff=struct.unpack('<I',d[8:12])[0]; locs=[]; cur=0; acc=0; i=poff
    while True:
        b=d[i]; i+=1
        if b==0 and acc==0: break
        acc=(acc<<7)|(b&0x7f)
        if b&0x80: continue
        cur+=acc; locs.append(cur); acc=0
    return locs
def encode_locs(locs):
    out=bytearray(); prev=0
    for l in locs:
        v=l-prev; prev=l; bs=[v&0x7f]; v>>=7
        while v: bs.append(0x80|(v&0x7f)); v>>=7
        out+=bytes(reversed(bs))
    return bytes(out)+b'\x00'
def load(d):
    locs=ptrlocs(d); data=struct.unpack('<I',d[4:8])[0]
    ptrs={l:struct.unpack('<I',d[l:l+4])[0] for l in locs}
    return locs,data,ptrs
