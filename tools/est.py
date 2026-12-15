import re
ADV={0x20:6,ord('i'):7,ord('l'):7,ord('I'):7,0xb8:8,0xbb:13}
def est(p):
    p=re.sub(rb'\[[^\]]*\]',b'',p).lstrip(b'\r')
    p=re.sub(rb'!c.|!r|!:\d+\.|!x\d+\.',b'',p)
    p=p.replace(b'\x81\xa5',b'').replace(b'\x81\x88\x81\xa0',b'')
    w=0;i=0
    while i<len(p):
        b=p[i]
        if 0x81<=b<=0x9f or 0xe0<=b<=0xfc: w+=22; i+=2
        else: w+=ADV.get(b,11); i+=1
    return w
