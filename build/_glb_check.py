import json, struct
p=r"D:\Workspace\OpenCode\Beehive_Box\web\beehive_interactive.glb"
b=open(p,'rb').read()
magic,ver,total=struct.unpack_from('<III',b,0)
print('magic',hex(magic),'ver',ver,'total',total,'file',len(b))
off=12
chunks=[]
while off<len(b):
    ln,ty=struct.unpack_from('<II',b,off); off+=8
    chunks.append((ty,b[off:off+ln])); off+=ln
j=json.loads(chunks[0][1].decode('utf-8'))
print('keys',list(j.keys()))
print('nodes',len(j.get('nodes',[])),'meshes',len(j.get('meshes',[])),'materials',len(j.get('materials',[])),'animations',len(j.get('animations',[])))
for a in j.get('animations',[]):
    print('anim',a.get('name'),'channels',len(a.get('channels',[])),'samplers',len(a.get('samplers',[])))
    accs=[s['input'] for s in a.get('samplers',[])]
    vals=[]
    for ai in accs:
        acc=j['accessors'][ai]
        vals.append((acc.get('min'),acc.get('max'),acc.get('count')))
    print('time range sample',vals[:3])
print('scene nodes',j.get('scenes',[{}])[0].get('nodes')[:10] if j.get('scenes') else None)
