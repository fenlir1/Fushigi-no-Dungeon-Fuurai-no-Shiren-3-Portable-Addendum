import sys,time;sys.path.insert(0,__import__('os').path.dirname(__file__));import pp
p=pp.PP()
for a in sys.argv[1:-1]:
    if a.startswith('w'): time.sleep(float(a[1:]))
    elif '+' in a:
        btn,_,ms=a.partition('+'); pp.press(p,btn,int(ms)); time.sleep(int(ms)/1000+0.2)
    else:
        btn,_,n=a.partition('*')
        for i in range(int(n or 1)): pp.press(p,btn); time.sleep(0.35)
pp.shot(p,sys.argv[-1])
