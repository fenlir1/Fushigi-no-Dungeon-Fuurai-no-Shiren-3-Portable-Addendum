# Add the US Wii English subtitle to the Asuka spin-off title card (bg05r tiles in to001.gmo).
import sys,os,struct,numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import gim8
from paths import W
TMP=os.path.join(W,'_t.gim')
src,dst=sys.argv[1],sys.argv[2]; preview=sys.argv[3] if len(sys.argv)>3 else None
d=bytearray(open(src,'rb').read())
LAYOUT=((1,2,3),(6,7,8),(11,12,13))   # left 384x272 of the card; tiles are 1:1 on screen
def tile(k):
    n=b'bg05r_%02d.gim'%k; i=d.find(n); j=d.find(b'MIG.00.1PSP',i)
    sz=struct.unpack_from('<I',d,j-4)[0]-8
    return j,sz
canvas=Image.new('RGB',(384,272))
info={}
for r,ks in enumerate(LAYOUT):
    for c,k in enumerate(ks):
        j,sz=tile(k); g=bytes(d[j:j+sz]); open(TMP,'wb').write(g)
        im=gim8.dec(TMP).convert('RGB'); canvas.paste(im,(c*128,r*128)); info[k]=(j,sz,im.size,(c*128,r*128))
os.remove(TMP)
orig=canvas.copy()
# render text at 4x then downscale
S=4; lines=["Shiren the Wanderer Gaiden 2:","The Return of the Flying Female Wanderer"]
font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',12*S)
big=Image.new('RGBA',(384*S,272*S),(0,0,0,0)); dr=ImageDraw.Draw(big)
cx=232*S; y=231*S
for ln in lines:
    w=dr.textlength(ln,font=font)
    dr.text((cx-w/2,y),ln,font=font,fill=(255,255,255,255),stroke_width=int(1.6*S),stroke_fill=(0,0,0,255))
    y+=14*S
ov=big.resize((384,272),Image.LANCZOS)
canvas=canvas.convert('RGBA'); canvas.alpha_composite(ov); canvas=canvas.convert('RGB')
if preview: canvas.save(preview)
def swz(raw,wbytes,h):
    return raw.reshape(h//8,8,wbytes//16,16).transpose(0,2,1,3).reshape(h,wbytes)
for k,(j,sz,(w,h),(x,y)) in info.items():
    part=canvas.crop((x,y,x+w,y+h))
    if part.tobytes()==orig.crop((x,y,x+w,y+h)).tobytes(): continue
    q=part.quantize(256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    pal=np.array(q.getpalette()[:768]+[0]*(768-len(q.getpalette()[:768])),np.uint8).reshape(256,3)
    idx=np.array(q,np.uint8)
    g=bytearray(d[j:j+sz])
    for t,o,bsz in gim8.blocks(bytes(g)):
        hh=o+0x10; fmt,po,bw,bh=struct.unpack_from('<HHHH',g,hh+4); doff=hh+struct.unpack_from('<I',g,hh+0x1c)[0]
        if t==4:
            assert (fmt,bw,bh)==(5,w,h); raw=swz(idx,w,h) if po else idx
            g[doff:doff+w*h]=raw.tobytes()
        if t==5:
            p=np.concatenate([pal,np.full((256,1),255,np.uint8)],1); g[doff:doff+1024]=p.tobytes()
    d[j:j+sz]=g
    # round-trip check
    open(TMP,'wb').write(bytes(g)); back=gim8.dec(TMP).convert('RGB'); os.remove(TMP)
    assert back.tobytes()==q.convert('RGB').tobytes()
    print('tile',k,'updated')
open(dst,'wb').write(d)
