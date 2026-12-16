# Memory Stick / autosave warning screen. The release uses mark() only (prompt turned yellow);
# build() is an unused full English redraw (needs the Windows Yu Mincho font).
# gr/sys/warning.gim (480x272 RGBA8888, swizzled 16Bx8).
import os, sys, struct, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import W
SRC=os.path.join(W,'en_x','gr','sys','warning.gim')
FONT='C:/Windows/Fonts/yumindb.ttf'   # Yu Mincho Demibold (Yuji Syuku was tried; Mincho preferred)
HEAD=(255,255,0); BODY=(255,255,255); EDGE=(24,48,48)   # colours sampled from the original
LINES=[('h','About the Memory Stick™'),
       ('b','A Memory Stick™ is required to play this game.'),
       ('b','Removing it, or switching to another Memory Stick™'),
       ('b','after the game starts, may stop you from continuing.'),
       ('gap',''),
       ('h','About Autosave'),
       ('b','This game saves automatically.'),
       ('b','While it saves, the Memory Stick™ access lamp blinks.'),
       ('b','Do not remove the Memory Stick™ or turn off'),
       ('b','the power while the lamp is blinking.')]
def load():
    d=open(SRC,'rb').read(); off=0x80; raw=np.frombuffer(d,np.uint8,480*272*4,off)
    out=raw.reshape(272//8,120,8,16).transpose(0,2,1,3).reshape(272,1920)
    return d,Image.fromarray(out.reshape(272,480,4).copy(),'RGBA')
def save(d,im,path):
    a=np.array(im.convert('RGBA'),np.uint8).reshape(272//8,8,120,16).transpose(0,2,1,3).reshape(-1)
    d=bytearray(d); d[0x80:0x80+a.size]=a.tobytes(); open(path,'wb').write(bytes(d))
def erase(im, icon_box):
    # The warning background is the title art top05.gim, faded. Fit the fade (colour + vignette)
    # on the text-free pixels, rebuild the art under the text from top05, then blend in the
    # smooth local residual so it matches its surroundings.
    import gim8
    a=np.array(im.convert('RGB'),np.float32); lum=a.mean(2)
    m=(lum>185)|((a[...,0]>200)&(a[...,2]<120))
    m=np.array(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)))>0
    x0,y0,x1,y1=icon_box; m[y0:y1,x0:x1]=True
    t0=gim8.dec(os.path.join(W,'en_x','gr','sys','top','top05.gim')).convert('RGB').crop((0,0,480,272))
    T=np.array(t0,np.float32)
    yy,xx=np.mgrid[0:272,0:480]/np.float32(480)
    F=[T[...,0],T[...,1],T[...,2],np.ones_like(xx),xx,yy,xx*xx,yy*yy,xx*yy]
    F+=[T[...,c]*v for c in range(3) for v in (xx,yy,xx*xx,yy*yy)]
    k=~m; A=np.stack([f[k] for f in F],1); pred=np.zeros_like(a)
    for c in range(3):
        sol=np.linalg.lstsq(A,a[...,c][k],rcond=None)[0]; pred[...,c]=sum(s*f for s,f in zip(sol,F))
    # smooth local correction: normalised wide blur of the residual over text-free pixels
    big=np.array(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)))>0
    kn=(~big).astype(np.float32); res=(a-pred)*kn[...,None]
    def gb(x,r):
        k=np.exp(-0.5*(np.arange(-3*r,3*r+1)/r)**2); k/=k.sum()
        x=np.apply_along_axis(lambda v: np.convolve(v,k,'same'),0,x)
        return np.apply_along_axis(lambda v: np.convolve(v,k,'same'),1,x)
    den=gb(kn,10)+1e-3; res=np.stack([gb(res[...,c],10)/den for c in range(3)],2)
    # a least-squares fit pulls contrast toward the mean; restore local contrast a little
    sm=np.array(Image.fromarray(pred.clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12)),np.float32)
    pred=sm+(pred-sm)*1.15
    bg=Image.fromarray(pred.clip(0,255).astype(np.uint8))       # whole frame from the model: no seams
    bg=bg.filter(ImageFilter.UnsharpMask(radius=1.2,percent=80,threshold=1))   # the fade fit flattens detail
    return bg.convert('RGBA')

def glyph(im, box):
    # cut one of the original's yellow bracket glyphs (with its dark edge) as an RGBA sprite
    g=im.crop(box).convert('RGBA'); a=np.array(g).astype(int)
    lum=a[...,:3].mean(2); yel=(a[...,0]>170)&(a[...,1]>170)&(a[...,2]<140)
    m=Image.fromarray((yel*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    m=np.minimum(np.array(m), np.where(yel|(lum<90),255,0)).astype(np.uint8)
    a[...,3]=m; return Image.fromarray(a.astype(np.uint8),'RGBA')
def text(dr,xy,s,font,fill):
    dr.text(xy,s,font=font,fill=fill,stroke_width=2,stroke_fill=EDGE,anchor='ma')
def build(out_gim=None, preview=None):
    d,orig=load()
    icon=(174,245,197,262)
    iconim=orig.crop(icon); lb=glyph(orig,(112,6,131,25)); rb=glyph(orig,(348,6,368,25))
    im=erase(orig,icon)
    dr=ImageDraw.Draw(im); fh=ImageFont.truetype(FONT,17); fb=ImageFont.truetype(FONT,15)
    y=10
    for k,s in LINES:
        if k=='gap': y+=13; continue
        f=fh if k=='h' else fb
        while f.getlength(s)>452: f=ImageFont.truetype(FONT,f.size-1)
        text(dr,(240,y),s,f,HEAD if k=='h' else BODY)
        if k=='h':
            half=f.getlength(s)/2; bb=dr.textbbox((240,y),s,font=f,anchor='ma')
            gy=round((bb[1]+bb[3])/2-lb.height/2)
            im.alpha_composite(lb,(round(240-half-lb.width-3),gy)); im.alpha_composite(rb,(round(240+half+3),gy))
        y+=22 if k=='h' else 20
    fp=ImageFont.truetype(FONT,15); a,b='Press','to continue'; iw=iconim.width
    tot=fp.getlength(a)+5+iw+5+fp.getlength(b); x=round(240-tot/2)
    bb=dr.textbbox((0,0),'Press',font=fp); ty=round((icon[1]+icon[3])/2-(bb[1]+bb[3])/2)
    dr.text((x,ty),a,font=fp,fill=BODY,stroke_width=2,stroke_fill=EDGE); x+=round(fp.getlength(a))+5
    im.alpha_composite(iconim,(x,icon[1])); x+=iw+5
    dr.text((x,ty),b,font=fp,fill=BODY,stroke_width=2,stroke_fill=EDGE)
    if preview: im.save(preview)
    if out_gim: save(d,im,out_gim)
    return im
def mark(out_gim=None, preview=None):
    # Chosen release: keep the original Japanese screen, but turn the "を押してください" next to
    # the circle icon yellow (same yellow as the headings) so a patched game is easy to spot.
    d,im=load(); a=np.array(im).astype(np.float32)
    x0,y0,x1,y1=198,243,312,266
    r=a[y0:y1,x0:x1,:3]; lum=r.mean(2); sat=r.max(2)-r.min(2)
    k=np.clip((lum-120)/110,0,1)*(sat<60)             # white fill (and its anti-aliased edge)
    r[...,2]=r[...,2]*(1-k)                            # white -> yellow (255,255,0)
    a[y0:y1,x0:x1,:3]=r
    im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA')
    if preview: im.save(preview)
    if out_gim: save(d,im,out_gim)
    return im
def run():
    dst=os.path.join(W,'merged','gr','sys'); os.makedirs(dst,exist_ok=True)
    mark(os.path.join(dst,'warning.gim')); print('warning.gim: prompt marked yellow')
if __name__=='__main__':
    import sys; build(None, sys.argv[1] if len(sys.argv)>1 else os.path.join(W,'warning_en.png'))
