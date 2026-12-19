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
    # Spell stack count: the count goes in front of the name like the US Wii ("3 Whiff Spell",
    # also "1 Whiff Spell") instead of "N" + 枚 after it. The name buffer s1 holds only this item
    # (length t1, from 0): icons (SJIS) and position codes ("!:16."), the colour code "!c7",
    # then the name. The text after "!c7" is shifted right by len("N ")/len("NN ") and the count
    # written there (if no "!c" is found, at the start). The work is done in a cave (unreferenced
    # VFPU leaf function at 0x2e6a50, no relocations inside, so absolute runtime addresses);
    # the block 0x1863c0..0x186438 only loads the count and jumps there.
    # 0x1863c4 is also a branch target (from 0x186658) with a2 already loaded. $at is a scratch.
    def I(op,rs,rt,imm): return (op<<26)|(rs<<21)|(rt<<16)|(imm&0xffff)
    def R(rs,rt,rd,sa,fn): return (rs<<21)|(rt<<16)|(rd<<11)|(sa<<6)|fn
    AT,V0,V1,A0,A1,A2,T1,S1,S2=1,2,3,4,5,6,9,17,18
    LH,SLTI,ADDIU,LBU,SB,BEQ,BNE,XORI=0x21,0xa,9,0x24,0x28,4,5,0xe
    def br(op,rs,rt,here,to): return I(op,rs,rt,(to-(here+1)))
    def J(rt): return (2<<26)|((rt>>2)&0x3ffffff)
    BASE=0x08804000; CAVE=0x2e6a50
    assert struct.unpack_from('<I',d,CAVE-8+OFF)[0]==0x03e00008 and struct.unpack_from('<I',d,CAVE+OFF)[0]==0x00801021 \
        and struct.unpack_from('<I',d,CAVE+61*4+OFF)[0]==0x03e00008, 'spell cave'
    S,NF,F,L,D,T=5,16,17,17,23,24
    cave=[I(SLTI,A2,V0,10),               # 0  slti  v0,a2,10
          I(ADDIU,0,A0,3),                # 1  li    a0,3
          R(A0,V0,A0,0,0x23),             # 2  subu  a0,a0,v0           a0 = bytes to insert (2/3)
          R(S1,T1,V1,0,0x21),             # 3  addu  v1,s1,t1           end of text
          R(S1,0,A1,0,0x21),              # 4  move  a1,s1
          br(BEQ,A1,V1,5,NF),             # 5  S: beq a1,v1,NF          find "!c"
          I(LBU,A1,V0,0),                 # 6     lbu   v0,0(a1)
          I(ADDIU,A1,A1,1),               # 7     addiu a1,a1,1
          I(XORI,V0,V0,0x21),             # 8     xori  v0,v0,'!'
          br(BNE,V0,0,9,S),               # 9     bnez  v0,S
          I(LBU,A1,V0,0),                 # 10     lbu  v0,0(a1)
          I(XORI,V0,V0,0x63),             # 11    xori  v0,v0,'c'
          br(BNE,V0,0,12,S),              # 12    bnez  v0,S
          0,                              # 13     nop
          br(BEQ,0,0,14,F),               # 14    b     F
          R(S1,0,A1,0,0x21),              # 15 NF: move a1,s1           (also the delay slot of 14)
          ]
    # 14's delay slot would clobber a1, so the found case adds 2 here instead:
    cave[14]=br(BEQ,0,0,14,17); cave[15]=I(ADDIU,A1,A1,2)
    cave+=[R(S1,0,A1,0,0x21)]             # 16 NF: move a1,s1
    L=17
    cave+=[br(BEQ,V1,A1,17,23),           # 17 L: beq v1,a1,D           shift the name right by a0
           I(ADDIU,V1,V1,-1),             # 18    addiu v1,v1,-1
           I(LBU,V1,V0,0),                # 19    lbu   v0,0(v1)
           R(V1,A0,AT,0,0x21),            # 20    addu  at,v1,a0
           br(BEQ,0,0,21,17),             # 21    b     L
           I(SB,AT,V0,0),                 # 22    sb    v0,0(at)
           I(ADDIU,0,V0,0x2f),            # 23 D: li    v0,'0'-1
           I(ADDIU,A2,A2,-10),            # 24 T: addiu a2,a2,-10       v0 = '0'+tens
           br(1,A2,1,25,24),              # 25    bgez  a2,T
           I(ADDIU,V0,V0,1),              # 26     addiu v0,v0,1
           I(SB,A1,V0,0),                 # 27 sb    v0,0(a1)           tens (overwritten if 1 digit)
           R(A1,A0,AT,0,0x21),            # 28 addu  at,a1,a0
           I(ADDIU,A2,A2,0x3a),           # 29 addiu a2,a2,10+'0'       ones digit
           I(SB,AT,A2,-2),                # 30 sb    a2,-2(at)
           I(ADDIU,0,V0,0x20),            # 31 li    v0,' '
           I(SB,AT,V0,-1),                # 32 sb    v0,-1(at)
           J(BASE+0x18643c),              # 33 j     0x898a43c (-> j 0x185f10 / sw t1,(sp))
           R(T1,A0,T1,0,0x21)]            # 34  addu t1,t1,a0
    # found: after "!c" a1 points at 'c'; 14 b F(17) with delay a1+=2 -> just after "!c7"
    struct.pack_into('<%dI'%len(cave),d,CAVE+OFF,*cave)
    code=[I(LH,S2,A2,0x18),               # 0x1863c0 lh a2,0x18(s2)   count
          J(BASE+CAVE), 0]                # 0x1863c4 j cave (entry with a2 loaded) / nop
    while len(code)<31: code.append(0)
    # The jump back must stay at 0x18643c: that word has the PRX's R_MIPS_26 relocation (a j placed
    # anywhere else is not relocated and would jump to 0x00185f10). Its delay slot is the original
    # 'sw t1,(sp)' at 0x186440, which is left in place.
    code.append((2<<26)|(0x185f10>>2))  # 0x18643c: j 0x185f10 (relocated by the loader)
    assert struct.unpack_from('<I',d,0x18643c+OFF)[0]==code[31] and struct.unpack_from('<I',d,0x186440+OFF)[0]==0xafa90000
    assert struct.unpack_from('<I',d,0x186418+OFF)[0]==0x2402ff96
    struct.pack_into('<32I',d,0x1863c0+OFF,*code)
    return bytes(d)
if __name__=='__main__':
    open(sys.argv[2],'wb').write(patch(open(sys.argv[1],'rb').read()))
