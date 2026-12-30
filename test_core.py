import os, struct, tempfile
from core import analyse, default_config, build, build_vice
d=tempfile.mkdtemp()
def prg(name, load, body):
    p=os.path.join(d,name)
    open(p,'wb').write(struct.pack('<H',load)+b'\x00'*body)
    return p
cases={'sargon.prg':(0xA000,8192),'vic3k.prg':(0x0401,2900),'vic1k.prg':(0x1001,500),'c64.prg':(0x0801,300),'bigram.prg':(0x2000,1000)}
cfg=default_config()
for n,(l,b) in cases.items():
    p=prg(n,l,b); info=analyse(p)
    print(n, hex(info['load']), info['machine'], info['memory'], '|', ' '.join(build(cfg,info,p,'vice')))
t=os.path.join(d,'x.d64'); open(t,'wb').write(b'\x00'*174848)
i=analyse(t); print('d64', i['type'], i['machine'], build(cfg,i,t,'vice'))

