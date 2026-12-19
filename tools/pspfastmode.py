# PSP Fast Mode (port of the Wii Fast Mode, wiifastmode.py).
# The Dungeons > "Pick-up Animation" setting becomes "Fast Mode" (labels swapped):
#   settings byte [*(0x08d014a4)]+0x121 : 1 = pick-up animation on = Fast Mode Off (default)
#                                         0 = pick-up animation off = Fast Mode On
# When Fast Mode is On:
#   faster messages : message-log hold 0x1df404 li v0,8  -> 4 ticks   (cave A @0x1e0194)
#   faster kills    : death fade       0xbf400  li v0,12 -> 6 ticks   (cave B @0xbc8ec)
#   level-up skip   : level-up pose wait loop exits while a direction is held
#                     (held pad word 0x08c2cdac, up1 down2 left4 right8) (cave C @0xce24c)
# Caves are unreferenced leaf functions (no jal/branch/pointer/hi-lo refs, no relocations inside).
# Hooks use relative branches only; absolute data addresses assume the fixed EBOOT load base
# 0x08804000 (the game's own code uses the same addresses).
import struct
OFF=0xc0
def b(pc,tgt):
    d=(tgt-(pc+4))>>2; assert -0x8000<=d<0x8000; return 0x10000000|(d&0xffff)
def bnez(rs,pc,tgt):
    d=(tgt-(pc+4))>>2; assert -0x8000<=d<0x8000; return 0x14000000|(rs<<21)|(d&0xffff)
ZERO,AT,V0,V1,S5,SP=0,1,2,3,21,29
def lui(rt,i): return 0x3c000000|(rt<<16)|(i&0xffff)
def lw(rt,o,rs): return 0x8c000000|(rs<<21)|(rt<<16)|(o&0xffff)
def lbu(rt,o,rs): return 0x90000000|(rs<<21)|(rt<<16)|(o&0xffff)
def addiu(rt,rs,i): return 0x24000000|(rs<<21)|(rt<<16)|(i&0xffff)
def sltiu(rt,rs,i): return 0x2c000000|(rs<<21)|(rt<<16)|(i&0xffff)
def andi(rt,rs,i): return 0x30000000|(rs<<21)|(rt<<16)|(i&0xffff)
def srlv(rd,rt,rs): return (rs<<21)|(rt<<16)|(rd<<11)|0x06
def movn(rd,rs,rt): return (rs<<21)|(rt<<16)|(rd<<11)|0x0b
NOP=0
def setting(r):  # r = settings byte (1 = normal, 0 = Fast Mode)
    return [lui(r,0x08d0),lw(r,0x14a4,r),lbu(r,0x121,r)]
def halfcave(cave,back,full):
    # v0 = full >> (byte==0)
    c=setting(V0)+[addiu(AT,ZERO,full),sltiu(V0,V0,1)]
    c+=[b(cave+4*len(c),back),srlv(V0,AT,V0)]
    return c
A_SITE,A_ORIG,A_CAVE=0x1df404,0x24020008,0x1e0194
B_SITE,B_ORIG,B_CAVE=0xbf400,0x2402000c,0xbc8ec
C_SITE,C_ORIG,C_CAVE=0xe1bcc,0x12a00006,0xce24c   # beqz s5,0xe1be8
C_DELAY=0x8fa30080                                 # lw v1,0x80(sp)
CAVE_ORIG={A_CAVE:(12,'1e0194'),B_CAVE:(30,'bc8ec'),C_CAVE:(13,'ce24c')}
def cave_c():
    c=setting(AT)            # 0-2
    OUT=C_CAVE+4*8
    c+=[bnez(AT,C_CAVE+12,OUT),   # 3  normal mode -> out
        lui(AT,0x08c3),           # 4  (delay)
        lw(AT,-0x3254,AT),        # 5  held pad word 0x08c2cdac
        andi(AT,AT,0xf),          # 6  any direction
        movn(S5,ZERO,AT),         # 7  held -> nobody counted as posing
        bnez(S5,OUT,C_SITE+8),    # 8  OUT: still posing -> 0xe1bd4 (keep waiting)
        C_DELAY,                  # 9  lw v1,0x80(sp) (original delay slot)
        b(C_CAVE+40,0xe1be8),     # 10 done -> 0xe1be8
        NOP]                      # 11
    return c
def patch(d,off=OFF):
    d=bytearray(d)
    g=lambda a:struct.unpack_from('<I',d,a+off)[0]
    def put(a,ws):
        for i,w in enumerate(ws): struct.pack_into('<I',d,a+off+4*i,w)
    assert g(A_SITE)==A_ORIG and g(B_SITE)==B_ORIG and g(C_SITE)==C_ORIG and g(C_SITE+4)==C_DELAY
    assert g(A_CAVE)==0x90a40000 and g(B_CAVE)==0x8ca20000 and g(C_CAVE)==0x00002821
    ca,cb,cc=halfcave(A_CAVE,A_SITE+4,8),halfcave(B_CAVE,B_SITE+4,12),cave_c()
    assert len(ca)<=12 and len(cb)<=30 and len(cc)<=13
    put(A_CAVE,ca); put(B_CAVE,cb); put(C_CAVE,cc)
    put(A_SITE,[b(A_SITE,A_CAVE)]); put(B_SITE,[b(B_SITE,B_CAVE)]); put(C_SITE,[b(C_SITE,C_CAVE)])
    return bytes(d)
def text_edit(t):
    old=[b'GameOption.PickupMotion =Pick-up Animation!',b'GameOption.PickupMotionOn    =On\r\n',b'GameOption.PickupMotionOff   =Off\r\n']
    new=[b'GameOption.PickupMotion =Fast Mode!',b'GameOption.PickupMotionOn    =Off\r\n',b'GameOption.PickupMotionOff   =On\r\n']
    for o,n in zip(old,new):
        assert t.count(o)==1,o; t=t.replace(o,n)
    return t
