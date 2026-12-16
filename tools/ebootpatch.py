"""Patch the decrypted EN EBOOT: Blank Scroll accepts English names (Wii item names).
The game converts the typed name (max 6 full-width chars) to Shift-JIS and compares it,
case-insensitively, with each string of the 34-entry table at 0x38cf34 (ptr, scroll id).
We rewrite the strings (full-width caps, cut to 6 letters, no spaces) and the ids."""
import struct,sys
OFF=0xc0; TABLE=0x38cf34
NAMES=[('LIGHT',93),('BLESSING',95),('SILENCE',96),('DISTRESS',97),('CONFUSION',98),('IDENTITY',100),
 ('EXPLOSION',101),('EXTRACTION',102),('JARGROWTH',103),('SOILBLESS',104),('AIRBLESS',105),('HASTE',106),
 ('SLEEP',108),('OVERLOADED',109),('WANDERING',110),('PLATING',111),('MONSTER',112),('TRAPS',113),
 ('SANCTUARY',114),('DESTROYER',115),('TRAPKILLER',116),('RICEBALL',117),('LIGHTNING',119),('ICE',120),
 ('DROUGHT',121),('PARANOIA',122),('ESCAPE',123),('BARRIER',124),('LOSTARTS',125),('NULLIFY',126),
 ('HEALING',127),('CURING',128),('DRAGONORB',129),('TRAP',113)]
# free space: the old kana strings, then five script-engine debug error messages
REGIONS=[(0x3b5ff4,0x3b6180),(0x3b9e6c,0x3b9f18)]
def fw(s): return ''.join(chr(ord(c)+0xfee0) for c in s).encode('cp932')+b'\0'
def patch(d):
    d=bytearray(d); assert len(NAMES)==34
    for a,b in REGIONS: d[a+OFF:b+OFF]=b'\0'*(b-a)
    ri=0; pos=REGIONS[0][0]
    for i,(n,v) in enumerate(NAMES):
        s=fw(n[:6])
        if pos+len(s)>REGIONS[ri][1]: ri+=1; pos=REGIONS[ri][0]
        d[pos+OFF:pos+OFF+len(s)]=s
        struct.pack_into('<II',d,TABLE+OFF+8*i,pos,v); pos+=len(s)
    assert struct.unpack_from('<I',d,TABLE+OFF+8*34)[0]==0
    # leftover Japanese in the Rescue list UI (same-size slots)
    for a,old,new in [(0x3bf354,b'\x82\xc8\x81@\x82\xb5\x00',b'None\x00\x00\x00'),
                      (0x3bf074,b'!c3\x8d\xcf\x00',b'!c3OK\x00'),
                      (0x3bf394,b'!c3\x8d\xcf\x00',b'!c3OK\x00'),
                      (0x3bf5d8,'前へ'.encode('cp932')+b'\x00','Prev'.encode()+b'\x00'),
                      (0x3bf5e0,'次へ'.encode('cp932')+b'\x00','Next'.encode()+b'\x00'),
                      (0x3b70c8,'なし'.encode('cp932')+b'\x00',b'None\x00'),
                      (0x3be144,'新規作成データ'.encode('cp932')+b'\x00',b'New Data\x00'.ljust(15,b'\x00')),
                      (0x3be16c,'処理が中断されました。'.encode('cp932')+b'\x00',b'Canceled.\x00'.ljust(23,b'\x00')),
                      (0x3be184,'セーブが完了しました'.encode('cp932')+b'\x00',b'Save complete.\x00'.ljust(21,b'\x00')),
                      (0x3becd0,'!c6*サーバエラー（エラーコード = %d）!n%s'.encode('cp932')+b'\x00',b'!c6*Server error (code %d)!n%s\x00'),
                      (0x3bf39c,b'\x8ec!cN%d!r\x89\xf1\x00',b'%d left\x00\x00\x00\x00\x00')]:
        if old is None: continue
        assert d[a+OFF:a+OFF+len(old)]==old,hex(a); assert len(new)<=len(old)+(len(old)%4 and 4-len(old)%4),hex(a); d[a+OFF:a+OFF+len(new)]=new
    # Spell stack count: rewrite the block 0x1863c0..0x186440 so it writes "[N]" / "[NN]"
    # (like staffs and jars) instead of "N" + 枚. 0x1863c4 is also a branch target with a2 loaded.
    def I(op,rs,rt,imm): return (op<<26)|(rs<<21)|(rt<<16)|(imm&0xffff)
    def R(rs,rt,rd,sa,fn): return (rs<<21)|(rt<<16)|(rd<<11)|(sa<<6)|fn
    V0,V1,A1,A2,T1,S1,S2,SP=2,3,5,6,9,17,18,29
    code=[I(0x21,S2,A2,0x18),            # 1863c0 lh   a2,0x18(s2)
          R(S1,T1,A1,0,0x21),            # 1863c4 addu a1,s1,t1
          I(9,0,V0,0x5b), I(0x28,A1,V0,0), I(9,A1,A1,1),   # '['
          I(0xa,A2,V0,10),               # slti v0,a2,10
          I(5,V0,0,0),                   # bnez v0,ones (patched below)
          0,                             # nop
          I(0xf,0,V0,0x6666), I(0xd,V0,V0,0x6667), R(A2,V0,0,0,0x18), R(0,0,V0,0,0x10),
          R(0,V0,V0,2,3), R(0,A2,V1,31,3), R(V0,V1,V0,0,0x23),       # v0 = a2/10
          I(9,V0,V1,0x30), I(0x28,A1,V1,0), I(9,A1,A1,1),            # tens digit
          R(0,V0,V1,3,0), R(0,V0,V0,1,0), R(V1,V0,V1,0,0x21), R(A2,V1,A2,0,0x23),  # a2 -= 10*q
          I(9,A2,A2,0x30), I(0x28,A1,A2,0),                          # ones: digit
          I(9,0,V0,0x5d), I(0x28,A1,V0,1), I(9,A1,A1,2),             # ']'
          R(A1,S1,T1,0,0x23),            # subu t1,a1,s1
          (2<<26)|(0x185f10>>2),         # j 0x185f10
          I(0x2b,SP,T1,0)]               # sw t1,(sp)
    ones=code.index(I(9,A2,A2,0x30)); code[6]|=(ones-7)&0xffff
    assert len(code)<=32
    while len(code)<32: code.append(0)
    assert struct.unpack_from('<I',d,0x186418+OFF)[0]==0x2402ff96
    struct.pack_into('<32I',d,0x1863c0+OFF,*code)
    return bytes(d)
if __name__=='__main__':
    open(sys.argv[2],'wb').write(patch(open(sys.argv[1],'rb').read()))
