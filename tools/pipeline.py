import re
import sys,os,shutil; sys.path.insert(0,os.path.dirname(__file__)); import fsb,merge,pages
from fixes import BYTE_FIXES, RUN_FIXES, NO_AUTOPAGE, WINDOW_FIXES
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
import re as _re, gw as _gw
# Real widths measured in game (tools/gw.py): text starts at x=30, the box cuts at x=455 and the
# page arrow sits at x=428 on the second line.
OVER=_gw.DLG_L1; OVER2=_gw.DLG_L2; WRAP=OVER
def rw(p):
    return _gw.extent(p.replace(PG,b'').replace(END,b''))
REFLOW_ONLY={'to002.fsb','to009.fsb'}
def wrap_words(text,limit):
    """Break text into lines that fit (odd lines OVER, even lines OVER2: page arrow).
    Uses the fewest lines a greedy fill needs, then picks the breaks that make the lines
    most even, so no page ends with one stray word when a better split exists."""
    words=[w for w in text.split(b' ') if w!=b''] or [b'']
    greedy=[]; cur=b''
    for w in words:
        cand=w if not cur else cur+b' '+w
        lim=OVER if len(greedy)%2==0 else OVER2
        if cur and rw(cand)>lim: greedy.append(cur); cur=w
        else: cur=cand
    if cur: greedy.append(cur)
    n=len(greedy); N=len(words)
    if n<=1: return greedy
    lim=lambda k: OVER if k%2==0 else OVER2
    W={}
    def wid(i,j):
        if (i,j) not in W: W[i,j]=rw(b' '.join(words[i:j]))
        return W[i,j]
    INF=float('inf'); best={(0,0):(0,None)}
    for k in range(n):
        for (line,i),(cost,_) in list(best.items()):
            if line!=k: continue
            for j in range(i+1,N+1):
                w=wid(i,j)
                if w>lim(k) and j>i+1: break
                last=(k==n-1)
                if last and j!=N: continue
                if not last and j==N: continue
                c=cost+(lim(k)-w)**2*(0.25 if last else 1)
                if c<best.get((k+1,j),(INF,))[0]: best[(k+1,j)]=(c,i)
    if (n,N) not in best: return greedy
    out=[]; k,j=n,N
    while k>0:
        i=best[(k,j)][1]; out.append(b' '.join(words[i:j])); k,j=k-1,i
    return out[::-1]
SENT_END=(b'.',b'\xb8',b'\xbb',b'\x81I',b'\x81H',b'\xbd',b']')
CLAUSE_END=(b',',b':',b';',b'...',b'\x81c',b'-')
def wrap_pages(text):
    """Split text into pages of 1 or 2 lines (line 1 up to OVER, line 2 up to OVER2 because of
    the page arrow). Uses the fewest pages; among those, puts page breaks at the end of a
    sentence where it can, avoids a last page of one or two words, and keeps lines even."""
    words=[w for w in text.split(b' ') if w!=b''] or [b'']
    N=len(words); W={}
    def wid(i,j):
        if (i,j) not in W: W[i,j]=rw(b' '.join(words[i:j]))
        return W[i,j]
    def ends(i,tails):
        w=words[i-1]
        while w.endswith(b']') and b'[' in w: w=w[:w.rindex(b'[')]
        return w.endswith(tails)
    PC={}
    def page(i,j,last):
        """(slack cost, split) for words[i:j] as one page: line 1 filled first, like normal
        text; split None = 1 line."""
        if (i,j,last) in PC: return PC[i,j,last]
        res=(float('inf'),-1)
        if wid(i,j)<=OVER: res=(None,None)
        else:
            for k in range(j-1,i,-1):
                if wid(i,k)<=OVER and wid(k,j)<=OVER2: res=(None,k); break
            if res[1] not in (-1,None) and j-res[1]==1 and res[1]-i>=4 and wid(res[1]-1,j)<=OVER2:
                res=(None,res[1]-1)
        if res[1]==-1: PC[i,j,last]=res; return res
        k=res[1]; used=wid(i,j) if k is None else wid(i,k)+wid(k,j)
        c=0 if last else (OVER+OVER2-used)/100+(60 if k is not None and wid(k,j)<150 and not ends(j,SENT_END) else 0)
        PC[i,j,last]=(c,k); return PC[i,j,last]
    INF=float('inf'); D=[(INF,INF,None)]*(N+1); D[N]=(0,0,None)
    SPK=SPEAKER
    for i in range(N-1,-1,-1):
        bp,bc,bj=INF,INF,None
        for j in range(i+1,N+1):
            if wid(i,j)>OVER*2+40 and j>i+1: break
            last=(j==N)
            c,k=page(i,j,last)
            if c==INF or D[j][0]==INF: continue
            if not last:
                if i==0:
                    m=SPEAKER.match(b' '.join(words)+b' ')
                    if m and j-len(m.group(0).split())<=2: continue
                c+=0 if ends(j,SENT_END) else (40 if ends(j,CLAUSE_END) else 130)
            elif i>0: c+=(40 if j-i<=2 else 0) if ends(i,SENT_END) else (150 if j-i<=2 else 0)+max(0,250-wid(i,j))/2
            if not last and wid(i,j)<150: c+=100
            c+=100+D[j][1]
            if c<bc: bp,bc,bj=D[j][0]+1,c,j
        D[i]=(bp,bc,bj)
    if D[0][1]==INF: return None
    out=[]; i=0
    while i<N:
        j=D[i][2]; c,k=page(i,j,j==N)
        out.append([b' '.join(words[i:j])] if k is None else [b' '.join(words[i:k]),b' '.join(words[k:j])])
        i=j
    return out
def custom_window_tokens(flat):
    """indexes of text tokens inside a message that follows SetWindowProperty (own geometry)."""
    out=set(); pend=False; inmsg=False
    for i,(op,p) in enumerate(flat):
        if op==8 and p.startswith(b'\xf1SetWindowProperty'): pend=True
        elif op==0x2c: inmsg=pend; pend=False
        elif op==0x2d: inmsg=False
        elif op==0x34 and inmsg: out.add(i)
    return out
SPEAKER=re.compile(rb'^(?:\[[^\]]*\])*[A-Z\xbb][^:\[]{0,24}: ')
def reflow(groups,fn,log):
    """Re-wrap text that does not fit the dialogue box. Consecutive pages of one message are
    joined into a run (unless a new speaker starts a page or a script command sits between the
    pages) and the whole run is wrapped again, so the overflow moves into the next page instead
    of leaving a one-word page."""
    flat=[]; refs=[]
    for gi,g in enumerate(groups):
        for k,t in enumerate(g): flat.append(t); refs.append((gi,k))
    custom=custom_window_tokens(flat)
    msg_of={}; m=-1; inmsg=False
    for i,(op,p) in enumerate(flat):
        if op==0x2c: m+=1; inmsg=True
        elif op==0x2d: inmsg=False
        elif op==0x34 and inmsg: msg_of[i]=m
    def special(lines):
        return any(b'[s0]' in p or b'[ms:' in p or p.rstrip().endswith((b'@',b'/')) or i in custom for i,p in lines)
    runs=[]
    for pg in pages.pages(flat):
        lines=[(i,p) for i,p in pg]
        if not lines: continue
        if special(lines): runs.append(None); continue
        prev=runs[-1] if runs else None
        if prev:
            li=prev[-1][-1][0]; fi=lines[0][0]
            between=[flat[x][0] for x in range(li+1,fi)]
            first=lines[0][1].lstrip(b'\r')
            if (msg_of.get(li)==msg_of.get(fi) and all(o==0x33 for o in between)
                    and not SPEAKER.match(first) and not prev[-1][-1][1].endswith(END)):
                prev.append(lines); continue
        runs.append([lines])
    edits=[]
    for run in runs:
        if not run: continue
        allines=[x for pg in run for x in pg]
        over=False
        for pg in run:
            cont=[p for i,p in pg if p.replace(b'\r',b'').replace(PG,b'').replace(END,b'').strip()]
            if any(rw(p)>OVER for p in cont) or any(rw(p)>OVER2 for p in cont[1::2]): over=True
        if not over: continue
        first_cr=allines[0][1].startswith(b'\r')
        last=allines[-1][1]; suf=b''
        for sx in (PG,END):
            if last.endswith(sx): suf=sx
        body=[]
        for i,p in allines:
            q=p.lstrip(b'\r')
            for sx in (PG,END):
                if q.endswith(sx): q=q[:-len(sx)]
            body.append(q.strip(b' '))
        pgs=wrap_pages(b' '.join(x for x in body if x))
        if pgs is None:
            nw=wrap_words(b' '.join(x for x in body if x),WRAP)
            pgs=[nw[q:q+2] for q in range(0,len(nw),2)]
        out=[]
        for pi,pg in enumerate(pgs):
            for li,l in enumerate(pg):
                l=(b'\r' if (out or first_cr) else b'')+l
                if li==len(pg)-1 and pi<len(pgs)-1 and l.endswith(b'[wA]'): l=l[:-4]
                if li==len(pg)-1: l+=(suf if pi==len(pgs)-1 else PG)
                out.append(l)
        edits.append(([refs[i] for i,p in allines],out))
        log.append((fn,[p for i,p in allines],out))
    for seg,out in sorted(edits,key=lambda e:e[0][0],reverse=True):
        gi,k=seg[0]
        for gi2,k2 in sorted(seg[1:],reverse=True): del groups[gi2][k2]
        g=groups[gi]; groups[gi]=g[:k]+[(0x34,p) for p in out]+g[k+1:]
    return len(edits)
WINFIX_HITS=[]
def window_fixes(groups,fn):
    import struct
    flat=[(gi,k) for gi,g in enumerate(groups) for k in range(len(g))]
    tok=lambda r: groups[r[0]][r[1]]
    for f,old,pre,new in WINDOW_FIXES:
        if f!=fn: continue
        hit=0
        for n,r in enumerate(flat):
            op,p=tok(r)
            if not (op==8 and p.startswith(b'\xf1SetWindowProperty')): continue
            argr=[x for x in flat[n+1:n+8] if tok(x)[0]==8][:5]
            args=tuple(struct.unpack('<i',tok(x)[1][1:5])[0]/1024 for x in argr)
            if args!=tuple(float(a) for a in old): continue
            txt=next(tok(x)[1] for x in flat[n+1:] if tok(x)[0]==0x34)
            if not txt.startswith(pre): continue
            for x,v in zip(argr,new):
                gi,k=x; groups[gi][k]=(8,b'\xf0'+struct.pack('<i',int(v*1024)))
            hit+=1
        if hit!=1: raise SystemExit('WINDOW FIX %s %r matched %d times'%(fn,pre,hit))
        WINFIX_HITS.append((fn,pre))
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
    if fn not in NO_AUTOPAGE or fn in REFLOW_ONLY: n+=1000*reflow(groups,fn,RLOG)
    window_fixes(groups,fn)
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
    # Asuka spin-off title card: add the US Wii English subtitle (to001.gmo)
    # Wanderer Rescue > Help pages: translate the Japanese help text (ms_06.bin)
    import subprocess
    for tool,src,dst in (('asukacard.py','gr/gr/to001/to001.gmo','gr/gr/to001/to001.gmo'),
                         ('rescuehelp.py','ms/ms_06.bin','ms/ms_06.bin')):
        out=os.path.join(W,'merged',dst); os.makedirs(os.path.dirname(out),exist_ok=True)
        subprocess.check_call([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),tool),os.path.join(W,'en_x',src),out])
