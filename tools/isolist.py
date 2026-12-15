import pycdlib, sys, hashlib
def walk(path):
    iso=pycdlib.PyCdlib(); iso.open(path)
    out={}
    for d,dirs,files in iso.walk(iso_path='/'):
        for f in files:
            p=d.rstrip('/')+'/'+f
            rec=iso.get_record(iso_path=p)
            out[p]=(rec.extent_location(), rec.data_length)
    return iso,out
a,A=walk(sys.argv[1]); b,B=walk(sys.argv[2])
for p in sorted(set(A)|set(B)):
    x=A.get(p); y=B.get(p)
    print(p, x, y, '' if x and y and x[1]==y[1] else 'DIFFSIZE')
