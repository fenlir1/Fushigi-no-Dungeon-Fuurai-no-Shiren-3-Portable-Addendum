import struct,sys,os
sys.path.insert(0,os.path.dirname(__file__))
def utf_fields(t):
    # t = raw UTF bytes starting at '@UTF'; returns list of rows {name:(abs_off,fmt,value)}
    tsize=struct.unpack('>I',t[4:8])[0]; b=8
    rows_off=struct.unpack('>H',t[b+2:b+4])[0]; str_off,data_off,name_off=struct.unpack('>III',t[b+4:b+16])
    ncols,rowlen=struct.unpack('>HH',t[b+16:b+20]); nrows=struct.unpack('>I',t[b+20:b+24])[0]
    fmt={0:'>B',1:'>b',2:'>H',3:'>h',4:'>I',5:'>i',6:'>Q',7:'>q',8:'>f',0xA:'>I',0xB:'>II'}
    def s(o):
        e=t.index(b'\0',b+str_off+o); return t[b+str_off+o:e].decode('cp932')
    p=b+24; cols=[]
    for i in range(ncols):
        fl=t[p]; nm=s(struct.unpack('>I',t[p+1:p+5])[0]); p+=5
        if fl&0xF0==0x30: p+=struct.calcsize(fmt[fl&15])
        cols.append((nm,fl&0xF0,fmt[fl&15]))
    rows=[]
    for r in range(nrows):
        p=b+rows_off+r*rowlen; row={}
        for nm,st,f in cols:
            if st==0x50:
                row[nm]=(p,f,struct.unpack(f,t[p:p+struct.calcsize(f)]))
                p+=struct.calcsize(f)
        rows.append(row)
    return rows
def rebuild(src,dst,repl):
    f=open(src,'rb')
    head=bytearray(f.read(2048))
    hsize=struct.unpack('<I',head[8:12])[0]
    hrows=utf_fields(bytes(head[16:16+hsize]))[0]
    toc_off=hrows['TocOffset'][2][0]; etoc_off=hrows['EtocOffset'][2][0]
    f.seek(toc_off); th=f.read(16); tsz=struct.unpack('<I',th[8:12])[0]; toc=bytearray(th+f.read(tsz))
    f.seek(etoc_off); eh=f.read(16); esz=struct.unpack('<I',eh[8:12])[0]; etoc=bytes(eh+f.read(esz))
    rows=utf_fields(bytes(toc[16:]))
    content=hrows['ContentOffset'][2][0]
    out=open(dst,'wb'); out.write(head)
    order=sorted(range(len(rows)),key=lambda i: rows[i]['FileOffset'][2][0])
    pos=content
    for i in order:
        r=rows[i]
        name=(rows_name(toc,r))
        off=r['FileOffset'][2][0]; size=r['FileSize'][2][0]
        if name in repl: data=repl[name]
        else: f.seek(content+off); data=f.read(size)
        out.seek(pos); out.write(data)
        for k,v in (('FileOffset',pos-content),('FileSize',len(data)),('ExtractSize',len(data))):
            p,fm,_=r[k]; struct.pack_into(fm,toc,16+p,v)
        pos+=len(data); pos=(pos+2047)//2048*2048
    new_toc=pos; out.seek(pos); out.write(toc); pos+=len(toc); pos=(pos+2047)//2048*2048
    new_etoc=pos; out.seek(pos); out.write(etoc); pos+=len(etoc)
    out.truncate(pos)
    for k,v in (('TocOffset',new_toc),('EtocOffset',new_etoc)):
        p,fm,_=hrows[k]; struct.pack_into(fm,head,16+p,v)
    for k in ('EnabledPackedSize','EnabledDataSize'):
        pass
    out.seek(0); out.write(head); out.close()
_strcache={}
def rows_name(toc,r):
    t=bytes(toc[16:]); b=8; str_off=struct.unpack('>I',t[b+4:b+8])[0]
    def s(o):
        e=t.index(b'\0',b+str_off+o); return t[b+str_off+o:e].decode('cp932')
    d=s(r['DirName'][2][0]) if 'DirName' in r else ''
    n=s(r['FileName'][2][0])
    return (d+'/' if d else '')+n
