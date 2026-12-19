# Roar-flash workaround: clamp the block-transfer height at the roar effect's copy call (EBOOT 0x254098)
# to 272 rows, via a cave in unreferenced getter 0x263600 (no relocations touched).
import struct
SITE=0x254098; CAVE=0x263600; BACK=0x2540a0; BASE=0x08804000
def b(frm,to): return 0x10000000|(((to-(frm+4))//4)&0xffff)   # beq zero,zero
ORIG={SITE:[0x02404021], CAVE:[0x10800006,0x24030008,0x8c82003c,0x50400004,0x00001821,0x03e00008]}
def words():
    cave=[0x2A410111,      # slti at,s2,0x111
          0x14200002,      # bne at,zero,+2
          0x02404021,      # move t0,s2 (delay)
          0x24080110,      # addiu t0,zero,272
          b(CAVE+16,BACK), # beq zero,zero,back
          0x00000000]
    return {SITE:[b(SITE,CAVE)], CAVE:cave}
def patch(d,off=0xc0):
    d=bytearray(d)
    for va,ws in words().items():
        cur=list(struct.unpack_from('<%dI'%len(ws),d,va+off))
        assert cur==ORIG[va][:len(ws)],(hex(va),[hex(x) for x in cur])
        struct.pack_into('<%dI'%len(ws),d,va+off,*ws)
    return bytes(d)
def cwcheat():
    out=[]
    for va,ws in sorted(words().items()):
        for i,w in enumerate(ws):
            out.append('_L 0x%08X 0x%08X'%(0x20000000|(BASE+va+4*i-0x08800000),w))
    return out
if __name__=='__main__':
    import sys
    if sys.argv[1:2]==['cheat']: print('\n'.join(cwcheat()))
