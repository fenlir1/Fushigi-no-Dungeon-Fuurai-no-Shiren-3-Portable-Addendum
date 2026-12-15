"""Ini edits written to merged/ (copied over the EN files in the CPK)."""
import os,re,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import online_tr
from paths import W
EDITS={'text.ini':[('Text.Hakushi = 白紙:'.encode('cp932'),b'Text.Hakushi = Blank:'),
    (b'=Millenium Dungeon',b'=Millennium Dungeon'),
    (b"Staves cant' be swung",b"Staves can't be swung"),
    (b'No more requests availible.',b'No more requests available.'),
    (b'Disc error has occured',b'Disc error has occurred')],
  'menuname.ini':[(b'No data availible to download.',b'No data available to download.')]}
def jp_values(fn):
    out={}
    for l in open(os.path.join(W,'jp_x',fn),'rb').read().decode('cp932').splitlines():
        m=re.match(r'\s*([A-Za-z0-9_.]+)\s*=\s?(.*)$',l)
        if m: out[m.group(1)]=m.group(2).strip()
    return out
def name_map():
    m={}
    for fn in os.listdir(os.path.join(W,'en_x')):
        if not fn.endswith('.ini') or fn=='menuname.ini' or not os.path.exists(os.path.join(W,'jp_x',fn)): continue
        jp=jp_values(fn); en={}
        for l in open(os.path.join(W,'en_x',fn),'rb').read().decode('cp932','replace').splitlines():
            mm=re.match(r'\s*([A-Za-z0-9_.]+)\s*=\s?(.*)$',l)
            if mm: en[mm.group(1)]=mm.group(2).strip()
        for k,v in jp.items():
            e=en.get(k)
            if e and re.search(r'[぀-鿿]',v) and not re.search(r'[぀-ヿ一-鿿]',e): m.setdefault(v,e)
    return m
def set_keys(d,vals):
    lines=d.split(b'\r\n'); done=set()
    for i,l in enumerate(lines):
        m=re.match(rb'(\s*)([A-Za-z0-9_.]+)(\s*=\s?)(.*)$',l)
        if m and m.group(2).decode() in vals and m.group(2).decode() not in done:
            k=m.group(2).decode(); done.add(k)
            lines[i]=m.group(1)+m.group(2)+m.group(3)+vals[k].encode('cp932')
    miss=set(vals)-done
    assert not miss,miss
    return b'\r\n'.join(lines)
def run():
    for fn,eds in EDITS.items():
        if fn=='menuname.ini': continue
        d=open(os.path.join(W,'en_x',fn),'rb').read()
        for a,b in eds:
            assert d.count(a)==1,(fn,a); d=d.replace(a,b)
        d=set_keys(d,online_tr.TEXT)
        open(os.path.join(W,'merged',fn),'wb').write(d)
    # menuname.ini: online/rescue text and the set-phrase list
    vals=dict(online_tr.MENU)
    names=name_map(); jp=jp_values('menuname.ini'); left=[]
    for k,v in jp.items():
        if re.match(r'FixedMenu\.\d+$',k):
            e=online_tr.PHRASES.get(v) or names.get(v)
            if e: vals[k]=e
            else: left.append((k,v))
    d=open(os.path.join(W,'en_x','menuname.ini'),'rb').read()
    for a,b in EDITS['menuname.ini']:
        assert d.count(a)==1,a; d=d.replace(a,b)
    open(os.path.join(W,'merged','menuname.ini'),'wb').write(set_keys(d,vals))
    left=[x for x in left if len(x[1])>1]  # single icon glyphs stay
    if left: print('untranslated set phrases:',left)
if __name__=='__main__': run()
