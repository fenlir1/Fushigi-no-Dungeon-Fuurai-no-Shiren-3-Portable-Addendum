import sys,os,shutil; sys.path.insert(0,os.path.dirname(__file__)); import fsb,merge,pages
from fixes import BYTE_FIXES, RUN_FIXES, NO_AUTOPAGE
from paths import W
RLOG=[]; FIXCR=[0]
PG=b'\x81\xa5'; END=b'\x81\x88\x81\xa0'
def text_refs(groups):
    return [(gi,k) for gi,g in enumerate(groups) for k,(op,p) in enumerate(g) if op==0x34]
def get(groups,r): return groups[r[0]][r[1]][1]
def setp(groups,r,p): gi,k=r; groups[gi][k]=(0x34,p)
def apply_run_fix(groups,old,new,fn):
    refs=text_refs(groups); n=len(old); hits=0
    for s in range(len(refs)-n+1):
        if all(get(groups,refs[s+j])==old[j] for j in range(n)):
            seg=refs[s:s+n]
            if len(new)==n:
                for r,p in zip(seg,new): setp(groups,r,p)
            else:
                # put all new lines into the first slot's group, drop the others
                gi,k=seg[0]; g=groups[gi]
                groups[gi]=g[:k]+[(0x34,p) for p in new]+g[k+1:]
                # removing later refs: shift-safe since later refs are in later groups or after k in same group
                for gi2,k2 in reversed(seg[1:]):
                    if gi2==gi: k2+=len(new)-1
                    del groups[gi2][k2]
            hits+=1; break
    if not hits: raise SystemExit('RUN FIX NOT FOUND in %s: %r'%(fn,old[:1]))
def autopage(groups,fn):
    # flatten to token list w/ refs, reuse pages() logic
    flat=[]; refs=[]
    for gi,g in enumerate(groups):
        for k,t in enumerate(g): flat.append(t); refs.append((gi,k))
    count=0
    for pg in pages.pages(flat):
        content=[(i,p) for i,p in pg if p.strip(b'\r ').strip()]
        if len(content)<=2: continue
        if any(b'[s0]' in p or b'[ms:' in p for i,p in content): continue
        for j in range(1,len(content)-1,2):
            i,p=content[j]
            if not p.endswith(PG) and not p.endswith(END):
                gi,k=refs[i]; groups[gi][k]=(0x34,p+PG); count+=1
    return count
OVER=426; OVER2=390; WRAP=405
def wrap_words(text,limit):
    import est
    words=text.split(b' '); lines=[]; cur=b''
    for w in words:
        cand=w if not cur else cur+b' '+w
        lim=424 if len(lines)%2==0 else 388
        if cur and est.est(cand)>lim: lines.append(cur); cur=w
        else: cur=cand
    if cur: lines.append(cur)
    return lines
def reflow(groups,fn,log):
    import est
    flat=[]; refs=[]
    for gi,g in enumerate(groups):
        for k,t in enumerate(g): flat.append(t); refs.append((gi,k))
    edits=[]
    for pg in pages.pages(flat):
        lines=[(i,p) for i,p in pg]
        if not lines: continue
        cont=[p for i,p in lines if p.replace(b'\r',b'').replace(PG,b'').replace(END,b'').strip()]
        if not (any(est.est(p)>OVER for p in cont) or any(est.est(p)>OVER2 for p in cont[1::2])): continue
        if any(b'[s0]' in p or b'[ms:' in p or p.rstrip().endswith((b'@',b'/')) for i,p in lines): continue
        first_cr=lines[0][1].startswith(b'\r')
        last=lines[-1][1]; suf=b''
        for sx in (PG,END):
            if last.endswith(sx): suf=sx
        body=[]
        for i,p in lines:
            q=p.lstrip(b'\r')
            for sx in (PG,END):
                if q.endswith(sx): q=q[:-len(sx)]
            body.append(q.strip(b' '))
        new=wrap_words(b' '.join(x for x in body if x),WRAP)
        out=[]
        for j,l in enumerate(new):
            l=(b'\r' if (j or first_cr) else b'')+l
            if j==len(new)-1: l+=suf
            elif j%2==1: l+=PG
            out.append(l)
        edits.append(([refs[i] for i,p in lines],out))
        log.append((fn,[p for i,p in lines],out))
    # apply from the end so indexes stay valid
    for seg,out in sorted(edits,key=lambda e:e[0][0],reverse=True):
        gi,k=seg[0]
        for gi2,k2 in sorted(seg[1:],reverse=True): del groups[gi2][k2]
        g=groups[gi]; groups[gi]=g[:k]+[(0x34,p) for p in out]+g[k+1:]
    return len(edits)
def process(fn,log):
    jp=os.path.join(W,'jp_x','script',fn); en=os.path.join(W,'en_x','script',fn)
    dj,subj,fj,tj,repl,st=merge.merge_u(jp,en,log)
    groups=[list(repl.get(i,[t])) for i,t in enumerate(tj)]
    for g in groups:
        for k,(op,p) in enumerate(g):
            if op==0x34:
                for a,b in BYTE_FIXES: p=p.replace(a,b)
                g[k]=(op,p)
    for f,old,new in RUN_FIXES:
        if f==fn: apply_run_fix(groups,old,new,fn)
    n=0 if fn in NO_AUTOPAGE else autopage(groups,fn)
    if fn not in NO_AUTOPAGE: n+=1000*reflow(groups,fn,RLOG)
    # A line right after a page break must not start with \r: the engine would print a blank
    # first row and push the page's last line out of the 2-line box. The JP scripts never do it.
    prev=None
    for g in groups:
        for k,(op,p) in enumerate(g):
            if op==0x34:
                if prev is not None and prev.endswith(PG) and p.startswith(b'\r'):
                    p=p[1:]; g[k]=(op,p); FIXCR[0]+=1
                prev=p
    return merge.build_groups(dj,subj,fj,tj,groups),n
if __name__=='__main__':
    out=os.path.join(W,'merged','script'); shutil.rmtree(os.path.join(W,'merged'),ignore_errors=True); os.makedirs(out)
    log=[]; tot=0
    for fn in sorted(os.listdir(os.path.join(W,'jp_x','script'))):
        if not fn.endswith('.fsb'): continue
        jp=os.path.join(W,'jp_x','script',fn); en=os.path.join(W,'en_x','script',fn)
        if open(jp,'rb').read()==open(en,'rb').read() or not fsb.load(jp)[2]: continue
        data,n=process(fn,log); tot+=n
        if n: print(fn,'autopage',n)
        open(os.path.join(out,fn),'wb').write(data)
    print('autopage total',tot,'reflowed pages',len(RLOG),'page-start CR removed',FIXCR[0])
    with open(os.path.join(W,'reflow_log.txt'),'w',encoding='utf8') as f:
        for fn,a,b in RLOG: f.write(fn+'\n  '+'\n  '.join(x.decode('cp1252','replace') for x in a)+'\n=>\n  '+'\n  '.join(x.decode('cp1252','replace') for x in b)+'\n\n')
    import inifix; inifix.run()
    import pspbanner; pspbanner.run()
    import mkwarning; mkwarning.run()
