import struct,re,unicodedata,os,sys
sys.path.insert(0,os.path.dirname(__file__)); from paths import W
T=open(os.path.join(W,'en_x','kanji.tbl'),'rb').read()
W={}
for i in range(1,len(T)//8):
    c,x,y,wh=struct.unpack('>HHHH',T[i*8:i*8+8]); W[c]=wh>>8
def width(p,miss=None):
    p=re.sub(rb'\[[^\]]*\]',b'',p).lstrip(b'\r')
    w=0;i=0
    while i<len(p):
        b=p[i]
        if 0x81<=b<=0x9f or 0xe0<=b<=0xfc:
            c=(b<<8)|(p[i+1] if i+1<len(p) else 0); i+=2
            if c in (0x81a5,0x8188,0x81a0): continue
        else:
            c=b; i+=1
            if 0xa1<=b<=0xdf:
                fw=unicodedata.normalize('NFKC',bytes([b]).decode('cp932')).encode('cp932')
                c=(fw[0]<<8)|fw[1] if len(fw)==2 else fw[0]
        if c in W: w+=W[c]+1
        else:
            w+=12
            if miss is not None: miss[c]=miss.get(c,0)+1
    return w
