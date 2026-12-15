import struct,shutil,sys,os
SEC=2048
def find_records(iso_path):
    import pycdlib
    iso=pycdlib.PyCdlib(); iso.open(iso_path); recs={}
    for d,dirs,files in iso.walk(iso_path='/'):
        for fn in files:
            p=d.rstrip('/')+'/'+fn; r=iso.get_record(iso_path=p)
            recs[p]=(r.extent_location(),r.data_length)
    # find raw directory record byte positions
    iso.close(); return recs
def patch_iso(src,dst,cpk_path):
    recs=find_records(src)
    f=open(src,'rb'); data_end=os.path.getsize(src)
    cpk_lba,cpk_len=recs['/PSP_GAME/USRDIR/F4_DATA.cpk']
    newlen=os.path.getsize(cpk_path)
    # files after the cpk need moving
    after=[(p,l,s) for p,(l,s) in recs.items() if l*SEC>=cpk_lba*SEC+cpk_len and s>0 and l>cpk_lba]
    out=open(dst,'wb')
    # copy everything before cpk
    f.seek(0); rem=cpk_lba*SEC
    while rem: b=f.read(min(rem,1<<24)); out.write(b); rem-=len(b)
    c=open(cpk_path,'rb')
    while True:
        b=c.read(1<<24)
        if not b: break
        out.write(b)
    pos=cpk_lba*SEC+newlen; pos=(pos+SEC-1)//SEC*SEC
    moves={}
    for p,l,s in sorted(after,key=lambda x:x[1]):
        f.seek(l*SEC); b=f.read(s); out.seek(pos); out.write(b); moves[p]=(pos//SEC,s)
        pos+=s; pos=(pos+SEC-1)//SEC*SEC
    out.seek(pos-1); out.write(b'\0'); out.truncate(pos)
    total=pos//SEC
    moves['/PSP_GAME/USRDIR/F4_DATA.cpk']=(cpk_lba,newlen)
    # patch directory records: scan directory sectors for records with old LBA
    out.close(); out=open(dst,'r+b')
    for p,(nl,ns) in moves.items():
        ol,os_=recs[p]; name=os.path.basename(p).upper().encode()
        hit=0
        # scan first 300 sectors (directories live early)
        for sec in range(16,600):
            out.seek(sec*SEC); blk=bytearray(out.read(SEC)); i=0; ch=False
            while i<SEC-33:
                L=blk[i]
                if L==0: i+=1; continue
                lba=struct.unpack('<I',blk[i+2:i+6])[0]; ln=blk[i+32]; nm=bytes(blk[i+33:i+33+ln])
                if lba==ol and nm.split(b';')[0].upper()==name:
                    struct.pack_into('<I',blk,i+2,nl); struct.pack_into('>I',blk,i+6,nl)
                    struct.pack_into('<I',blk,i+10,ns); struct.pack_into('>I',blk,i+14,ns); ch=True; hit+=1
                i+=L
            if ch: out.seek(sec*SEC); out.write(blk)
        assert hit>=1,(p,hit)
    # PVD volume space size
    out.seek(16*SEC+80); out.write(struct.pack('<I',total)+struct.pack('>I',total))
    out.close()
