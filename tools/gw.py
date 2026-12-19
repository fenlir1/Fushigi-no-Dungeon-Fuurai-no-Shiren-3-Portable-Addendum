# Real on-screen width of English game text (measured in game, Dec 2026).
# Dialogue and message windows draw every glyph at 1:1. Advance per character:
# 11 px for almost every ASCII glyph, 7 for I/i/l, 6 for a space, and the punctuation that the
# EN patch stores as half-width katakana: ! (0xB8) 9, ? (0xBB) 13, ' (0xBC) 11, " (0xBD) 17.
# Full-width (2-byte) glyphs: advance = table width - 1 (measured on the four patched kana).
import re,struct,os
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from paths import W
_T=open(os.path.join(W,'en_x','gr','sys','kanji','kanji.tbl'),'rb').read()
_W={}
for i in range(1,len(_T)//8):
    c,x,y,wh=struct.unpack('>HHHH',_T[i*8:i*8+8]); _W[c]=wh>>8
NARROW={ord('I'),ord('i'),ord('l')}
KANA={0xb8:9,0xbb:13,0xbc:11,0xbd:17}
def adv1(b):
    if b==0x20: return 6
    if b in NARROW: return 7
    if b in KANA: return KANA[b]
    return 11
# Runtime variables are drawn as the value, not the code: budget a long value
# ($i item name, $m/$k names, $d/$q numbers) so lines with them still fit.
VARW={b'i':200,b'm':150,b'k':90,b'd':33,b'q':33}
def _vars(p): return re.sub(rb'\$([a-z])\d',lambda m: b'\x01'+m.group(1),p)
def width(p):
    """pixel width of one line of game text (codes like [wA], !cX, !r, \\r stripped)."""
    p=re.sub(rb'\[[^\]]*\]',b'',p)
    p=re.sub(rb'!c.|!r|!:\d+\.|!x\d+\.',b'',p)
    p=_vars(p.replace(b'\r',b'').replace(b'\x81\xa5',b'').replace(b'\x81\x88\x81\xa0',b''))
    w=0;i=0
    while i<len(p):
        b=p[i]
        if b==1: w+=VARW.get(p[i+1:i+2],100); i+=2; continue
        if 0x81<=b<=0x9f or 0xe0<=b<=0xfc:
            c=(b<<8)|(p[i+1] if i+1<len(p) else 0); i+=2
            w+=max(_W.get(c,24)-1,0)
        else:
            w+=adv1(b); i+=1
    return w
def _glyphs(p):
    p=re.sub(rb'\[[^\]]*\]',b'',p)
    p=re.sub(rb'!c.|!r|!:\d+\.|!x\d+\.',b'',p)
    p=_vars(p.replace(b'\r',b'').replace(b'\x81\xa5',b'').replace(b'\x81\x88\x81\xa0',b''))
    out=[];i=0
    while i<len(p):
        b=p[i]
        if b==1: v=VARW.get(p[i+1:i+2],100); out.append((v,v)); i+=2; continue
        if 0x81<=b<=0x9f or 0xe0<=b<=0xfc:
            c=(b<<8)|(p[i+1] if i+1<len(p) else 0); i+=2; out.append((max(_W.get(c,24)-1,0),_W.get(c,24)))
        else:
            i+=1
            if b==0x20: out.append((6,0))
            else:
                hw={0xb8:0x82ad,0xbb:0x82b3,0xbc:0x82b5,0xbd:0x82b7}.get(b,b)
                out.append((adv1(b),_W.get(hw,11)))
    return out
def extent(p):
    """x of the right edge of the last drawn glyph, relative to the line start."""
    x=0;end=0
    for a,w in _glyphs(p):
        if w: end=x+w
        x+=a
    return end
# Default dialogue window (measured): text starts at x=30, scissor right edge x=455 (inclusive),
# page arrow drawn at x=428 on the second line.
DLG_L1=426   # extent limit, first line   (30+426 = 456)
DLG_L2=397   # extent limit, second line  (stays left of the page arrow at 428)
