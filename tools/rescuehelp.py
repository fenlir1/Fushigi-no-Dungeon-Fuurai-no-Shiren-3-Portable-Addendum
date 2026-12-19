# Translate the untranslated Wanderer Rescue help pages (ms_06.bin strings 129-148) and rebuild the SIR0.
import sys,os,struct; sys.path.insert(0,os.path.dirname(__file__))
import sir0ms as S
from width import width
T={
129:"About Wanderer Rescue",
130:"""Players of Shiren the Wanderer 3 can help
each other via wireless LAN or passwords.

Rescue players who fell in a dungeon, or
ask for help when you fall yourself.

Rescues cannot be requested on some special
floors or in some special states.""",
131:"How to Rescue Someone",
132:"""To go on a rescue, first receive a
Rescue Request. Once you have one, set out
from the Wanderer Rescue menu.

After a rescue, send a Revival Spell. You
can then get a Thank-You Letter. You cannot
rescue while an adventure is suspended.""",
133:"Receiving a Rescue Request",
134:"""To rescue someone, first receive a
Rescue Request. You can hold up to !cB10!r
requests at once.""",
135:"Going on a Rescue",
136:"""Once you have a Rescue Request, you can
go on the rescue from the Wanderer Rescue
menu.

You cannot go to dungeons you have not
cleared yet. In some dungeons, you can only
go as deep as the floors you have reached.
Make more progress, then try again.""",
137:"Sending a Revival Spell",
138:"""After a successful rescue, send a Revival
Spell. With wireless LAN you can also send
!cBone!r item from your storehouse.

You cannot send it while an adventure is
suspended in a dungeon.""",
139:"Getting a Thank-You Letter",
140:"""After you send a Revival Spell, you can
receive a Thank-You Letter. Sometimes an
item comes with it.

You cannot receive it while an adventure
is suspended in a dungeon.""",
141:"How to Get Rescued",
142:"""To ask for a rescue, first send a Rescue
Request. Then wait for a Revival Spell to
be sent to you.

The Revival Spell lets you continue from
where you fell in the dungeon. Once you are
revived, do not forget to send a Thank-You
Letter.""",
143:"Sending a Rescue Request",
144:"""If you fall in a dungeon, you can send a
Rescue Request. Some dungeons do not allow
rescues.

While you wait for a rescue, the story
cannot progress, but you can still explore
some dungeons.
If you cannot wait, give up on the rescue.""",
145:"Receiving a Revival Spell",
146:"""Once you are rescued, receive the Revival
Spell. It lets you continue from where you
fell in the dungeon.

With wireless LAN, an item may also be
sent. It appears at your feet when you
resume.""",
147:"Sending a Thank-You Letter",
148:"""Once revived, send a Thank-You Letter to
your rescuer. You can attach !cBone!r item
from your storehouse.

You cannot send it while an adventure is
suspended in a dungeon.

After your next Revival Spell arrives, the
old letter can no longer be sent.""",
}
MAXW=455
def wrap(txt):
    # paragraphs separated by blank lines; single newlines inside a paragraph are re-flowed
    out=[]
    for para in txt.split('\n\n'):
        words=para.replace('\n',' ').split(' '); line=''
        lines=[]
        for w in words:
            t=(line+' '+w).strip()
            if width(t.encode('latin-1'))<=MAXW: line=t
            else: lines.append(line); line=w
        lines.append(line); out.append('\n'.join(lines))
    return '\n\n'.join(out)
src=sys.argv[1]; dst=sys.argv[2]
d=open(src,'rb').read()
locs,data,ptrs=S.load(d)
poff=struct.unpack('<I',d[8:12])[0]
targets=sorted(set(v for l,v in ptrs.items() if l>=data))
# index strings the same way as split(b'\0') with len>3
parts_off=[]; i=0
for p in d.split(b'\x00'):
    if len(p)>3: parts_off.append(i)
    i+=len(p)+1
newstr={}
for k,txt in T.items():
    o=parts_off[k]; assert o in targets,(k,hex(o))
    old=d[o:d.index(b'\x00',o)]
    tail=old[len(old.rstrip(b'\n')):]   # keep original trailing newlines
    txt=wrap(txt)
    b=txt.replace("'",'\xbc').encode('latin-1')+tail
    for ln in b.split(b'\n'):
        w=width(ln); assert w<=MAXW,(k,w,ln)
    assert b.count(b'\n')-len(tail)+1<=10,(k,'lines')
    newstr[o]=b
# rebuild string region [0x20,data)
out=bytearray(d[:0x20]); remap={}
bounds=targets+[data]
assert targets[0]==0x20
for a,b in zip(bounds,bounds[1:]):
    remap[a]=len(out)
    if a in newstr: out+=newstr[a]+b'\x00'
    else: out+=d[a:b]
# pad to original alignment of table (4)
tail_pad=d[bounds[-2]:data]
while len(out)%4: out+=b'\x00'
delta=len(out)-data
newdata=len(out)
out+=d[data:poff]
for l in locs:
    if l>=data:
        struct.pack_into('<I',out,l+delta,remap[ptrs[l]])
newlocs=[l if l<data else l+delta for l in locs]
struct.pack_into('<I',out,4,newdata)
newpoff=len(out); struct.pack_into('<I',out,8,newpoff)
out+=S.encode_locs(newlocs)
while len(out)%16: out+=b'\xaa'
open(dst,'wb').write(out)
print('ok',len(d),'->',len(out))
