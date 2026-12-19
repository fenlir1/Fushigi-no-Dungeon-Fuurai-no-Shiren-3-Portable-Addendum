import sys,os; sys.path.insert(0,os.path.dirname(__file__))
import cpkbuild,isopatch
from paths import W,EN_ISO
repl={}
for root in (['merged','testmerged'] if os.environ.get('TESTBUILD') else ['merged']):
    base=os.path.join(W,root)
    for dp,dn,fn in os.walk(base):
        for x in fn:
            full=os.path.join(dp,x); rel=os.path.relpath(full,base).replace('\\','/')
            repl[rel]=open(full,'rb').read()
import pspfastmode
repl['text.ini']=pspfastmode.text_edit(repl['text.ini'])   # Fast Mode menu row
print('replacing',len(repl))
cpkbuild.rebuild(os.path.join(W,'enfiles/F4_DATA.cpk'),os.path.join(W,'build_F4_DATA.cpk'),repl)
out=sys.argv[1]
isopatch.patch_iso(os.environ.get('SHIREN3_EN_ISO') or EN_ISO,out,os.path.join(W,'build_F4_DATA.cpk'))
import ebootpatch,pycdlib,installfix,roarfix
def eboot(src):
    e=ebootpatch.patch(src)                          # text/menu fixes, Spell count
    e=pspfastmode.patch(e)                           # Fast Mode
    e=installfix.patch_texts(installfix.patch(e))    # Data Install fix + system messages
    e=roarfix.patch(e)                               # boss roar title flash (PPSSPP)
    assert len(e)==len(src); return e
iso=pycdlib.PyCdlib(); iso.open(out); r=iso.get_record(iso_path='/PSP_GAME/SYSDIR/EBOOT.BIN'); lba,ln=r.extent_location(),r.data_length; iso.close()
src=open(os.path.join(W,'enfiles/EBOOT.BIN'),'rb').read(); assert len(src)==ln
f=open(out,'r+b'); f.seek(lba*2048); f.write(eboot(src)); f.close()
print('done',out)
