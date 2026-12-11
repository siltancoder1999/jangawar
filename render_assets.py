from pathlib import Path
import struct,json,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.spatial.transform import Rotation
P=Path(__file__).parent
raw=(P/'peshmerga_character.glb').read_bytes(); l=struct.unpack_from('<I',raw,12)[0]; doc=json.loads(raw[20:20+l]); data=raw[28+l:];
def acc(i):
 a=doc['accessors'][i]; v=doc['bufferViews'][a['bufferView']]; return np.frombuffer(data,dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
pr=[]
for p in doc['meshes'][0]['primitives']:
 a=p['attributes']; mat=doc['materials'][p['material']];pr.append((acc(a['POSITION']),acc(a['JOINTS_0'])[:,0],acc(p['indices']).reshape(-1,3),mat['name'],np.array(mat['pbrMetallicRoughness']['baseColorFactor'][:3])))
parents={c:i for i,n in enumerate(doc['nodes']) for c in n.get('children',[])}; joints=doc['skins'][0]['joints']; inv=acc(doc['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
def render(path,yaw,frame=0,walk=False,cloth=None,size=(320,400),bg=False):
 an=doc['animations'][int(walk)]; tr={};
 for ch in an['channels']:
  t=ch['target'];tr[(t['node'],t['path'])]=acc(an['samplers'][ch['sampler']]['output'])[frame]
 glob=[]
 for i in joints:
  m=np.eye(4);m[:3,3]=tr.get((i,'translation'),doc['nodes'][i]['translation']);q=tr.get((i,'rotation'));m[:3,:3]=Rotation.from_quat(q).as_matrix() if q is not None else np.eye(3);glob.append(glob[parents[i]]@m if i in parents else m)
 skin=np.array(glob)@inv
 W,H=size;scale=H*.44; a=np.radians(yaw);eye=np.array([np.sin(a),.28,np.cos(a)]);eye/=np.linalg.norm(eye);right=np.array([np.cos(a),0,-np.sin(a)]);up=np.cross(eye,right); light=np.array([-.45,.85,.45]);light/=np.linalg.norm(light); allp=[]
 for v,j,f,name,col in pr:
  if cloth is not None and name in ('cloth','cloth_dark','fold','seam','vest','vest_dark','web','scarf','scarf_light'):
   col=np.array(cloth)/255*{'cloth':1,'cloth_dark':.72,'fold':.85,'seam':1.25,'vest':.73,'vest_dark':.50,'web':.9,'scarf':.49,'scarf_light':1.3}[name];col=np.clip(col,0,1)
  w=np.einsum('nij,nj->ni',skin[j],np.column_stack((v,np.ones(len(v)))))[:,:3];tri=w[f]; n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-8);vis=n@eye>0;tri=tri[vis];n=n[vis];dep=tri.mean(1)@eye;pix=np.stack((W*.5+(tri@right)*scale,H*.91-(tri@up)*scale),axis=-1); shade=np.clip(.57+.48*np.maximum(0,n@light)+.10*np.maximum(0,n@eye),0,1.2);colors=np.clip(col[None,:]*255*shade[:,None],0,255).astype('uint8');allp.extend(zip(dep,pix,colors))
 im=Image.new('RGBA',size,(0,0,0,0));d=ImageDraw.Draw(im)
 for _,t,c in sorted(allp,key=lambda x:x[0]):d.polygon([tuple(x) for x in t],fill=(*map(int,c),255))
 im.save(P/path)
colors=[(100,99,65),(58,50,37),(50,78,56),(89,62,49),(102,92,72),(53,74,66),(52,49,43),(41,59,80),(119,115,106),(81,68,56)]
for i,c in enumerate(colors):render(f'outfit-{i}.png',25,cloth=c)
for direction in range(8):
 for frame in range(4):render(f'unit-{direction}-{frame}.png',direction*45,frame*6,True,size=(88,112))
render('portrait.png',15,cloth=colors[0],size=(480,600))
print('rendered assets')
