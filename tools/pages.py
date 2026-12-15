import sys,os,collections,re; sys.path.insert(0,os.path.dirname(__file__)); import fsb,merge
END=b'\x81\x88\x81\xa0'; PG=b'\x81\xa5'
def pages(t):
    """yield (start_idx, [lines]) for each page in message blocks"""
    out=[]; cur=[]; inmsg=False
    for i,(op,p) in enumerate(t):
        if op==0x2c: inmsg=True; cur=[]; continue
        if op==0x2d:
            if cur: out.append(cur)
            inmsg=False; cur=[]; continue
        if op==0x34 and inmsg:
            q=p.lstrip(b'\r')
            if q==END: 
                if cur: out.append(cur); cur=[]
                continue
            if q.endswith(END): q=q[:-4]
            cur.append((i,p))
            if q.endswith(b'/') : cur=[]; continue
            if p.endswith(PG): out.append(cur); cur=[]
    return out
if __name__=='__main__':
    side=sys.argv[1]; enc=sys.argv[2]
    hist=collections.Counter(); ex=[]
    for fn in sorted(os.listdir('merged/script')):
        t=merge.toks(side+'/script/'+fn)[3]
        for pg in pages(t):
            hist[len(pg)]+=1
            if len(pg)>=int(sys.argv[3]): ex.append((fn,[p.decode(enc,'replace') for i,p in pg]))
    print(hist); 
    for e in ex[:int(sys.argv[4])]: print(e)
