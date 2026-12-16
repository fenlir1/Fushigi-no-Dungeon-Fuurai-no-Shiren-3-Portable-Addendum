import struct,numpy as np,sys
from PIL import Image
def unswz(raw,wbytes,h):
    return raw.reshape(h//8,wbytes//16,8,16).transpose(0,2,1,3).reshape(h,wbytes)
def blocks(d):
    out=[];o=0x10
    def walk(o,end):
        while o<end:
            t,_,sz,_=struct.unpack_from('<HHII',d,o)
            if t in (2,3): walk(o+0x10,o+sz)
            else: out.append((t,o,sz))
            o+=sz
    walk(0x10,len(d)); return out
def dec(p):
    d=open(p,'rb').read(); bl=blocks(d); img=pal=None
    for t,o,sz in bl:
        h=o+0x10; fmt,po,w,hh=struct.unpack_from('<HHHH',d,h+4); doff=h+struct.unpack_from('<I',d,h+0x1c)[0]
        if t==4: img=(fmt,po,w,hh,doff)
        if t==5: pal=(fmt,po,w,hh,doff)
    fmt,po,w,h,off=img
    if fmt==5:
        raw=np.frombuffer(d,np.uint8,w*h,off)
        if po: raw=unswz(raw,w,h)
        pf,_,pw,ph,poff=pal; pr=np.frombuffer(d,np.uint8,pw*4,poff).reshape(pw,4)
        return Image.fromarray(pr[raw.reshape(h,w)],'RGBA')
    if fmt==3:
        raw=np.frombuffer(d,np.uint8,w*h*4,off)
        if po: raw=unswz(raw,w*4,h)
        return Image.fromarray(raw.reshape(h,w,4).copy(),'RGBA')
    raise Exception('fmt %d'%fmt)
if __name__=='__main__':
    for p in sys.argv[1:]:
        try: im=dec(p); im.save('../scratch/dump_'+p.replace('/','_').replace('\\','_')+'.png'); print(p,im.size)
        except Exception as e: print(p,e)
