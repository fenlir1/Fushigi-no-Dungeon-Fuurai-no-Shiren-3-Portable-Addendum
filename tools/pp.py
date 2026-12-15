import json,sys,websocket,base64,time
class PP:
    def __init__(s,port=12345):
        s.ws=websocket.create_connection('ws://127.0.0.1:%d/debugger'%port,timeout=10); s.n=0
    def call(s,event,**kw):
        s.n+=1; t=str(s.n); kw['event']=event; kw['ticket']=t
        s.ws.send(json.dumps(kw))
        while True:
            m=json.loads(s.ws.recv())
            if m.get('ticket')==t or m.get('event')==event: return m
            if m.get('event')=='error': return m
    def read(s,addr,size):
        m=s.call('memory.read',address=addr,size=size); return base64.b64decode(m['base64'])
    def write(s,addr,data):
        return s.call('memory.write',address=addr,base64=base64.b64encode(data).decode())
    def u32(s,a): return int.from_bytes(s.read(a,4),'little')
if __name__=='__main__':
    p=PP(); print(p.call('version',name='claude',version='1')); print(p.call('game.status'))
def shot(p,path):
    p.call('cpu.stepping'); m=p.call('gpu.buffer.screenshot',type='base64'); p.call('cpu.resume')
    if 'base64' not in m: print(m); return
    from PIL import Image
    im=Image.frombytes('RGBA',(m['width'],m['height']),base64.b64decode(m['base64']))
    if m.get('flipped'): im=im.transpose(Image.FLIP_TOP_BOTTOM)
    im.convert('RGB').resize((480,273)).save(path); return path
def press(p,btn,ms=80):
    p.call('input.buttons.press',button=btn,duration=max(1,ms*60//1000))
