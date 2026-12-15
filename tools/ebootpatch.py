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
    # Spell (fuda) stack count in item lists was "N" + hardcoded 枚 (0x96 0x87):
    # write a full-width space instead, the same as Text.ArrowCount in English.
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
    for a,old,new in [(0x186418,0x2402ff96,0x2402ff81),(0x186430,0x2403ff87,0x24030040)]:
        assert struct.unpack_from('<I',d,a+OFF)[0]==old; struct.pack_into('<I',d,a+OFF,new)
    return bytes(d)
if __name__=='__main__':
    open(sys.argv[2],'wb').write(patch(open(sys.argv[1],'rb').read()))
