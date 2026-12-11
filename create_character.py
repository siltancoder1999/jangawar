"""Procedural stylized Peshmerga game character. Python 3 + numpy + trimesh.
Run: pip install numpy trimesh ; python create_character.py
Output: peshmerga_character.glb (rigged, idle and walk animations).
Coordinate system: glTF Y-up, face +Z, metres. No external textures.
"""
from pathlib import Path
import numpy as np, trimesh, json, struct, math
from trimesh.visual.material import PBRMaterial
from trimesh.visual import TextureVisuals
OUT=Path(__file__).resolve().parent/'peshmerga_character.glb'
P={
 'cloth':(100,99,65),'cloth_dark':(72,75,49),'fold':(85,84,55),'seam':(126,122,83),'vest':(66,73,48),'vest_dark':(44,50,33),'web':(96,97,62),'skin':(182,122,84),'skin_light':(203,145,106),'skin_dark':(135,82,56),'hair':(35,25,20),'hair_light':(61,44,33),'boot':(46,42,34),'sole':(28,28,25),'white':(230,225,209),'iris':(74,48,29),'black':(22,19,16),'red':(189,38,44),'green':(39,126,65),'gold':(246,195,37),'metal':(119,122,112),'scarf':(58,62,51),'scarf_light':(147,149,125)}
parts=[]
def add(name,m,bone,mat):
    m.visual=TextureVisuals(material=PBRMaterial(name=mat,baseColorFactor=(*P[mat],255), metallicFactor=0.05 if mat=='metal' else 0.0,roughnessFactor=0.78))
    parts.append((name,m,bone,mat)); return m

def ell(name,c,r,bone,mat,sub=2):
    m=trimesh.creation.icosphere(subdivisions=sub,radius=1); m.vertices*=np.asarray(r); m.apply_translation(c);return add(name,m,bone,mat)

def box(name,c,sz,bone,mat,angle=0):
    m=trimesh.creation.box(extents=sz)
    if angle:m.apply_transform(trimesh.transformations.rotation_matrix(angle,[0,0,1]))
    m.apply_translation(c);return add(name,m,bone,mat)

def rod(name,a,b,r,bone,mat,sections=10):
    a=np.array(a);b=np.array(b);m=trimesh.creation.cylinder(radius=r,height=np.linalg.norm(b-a),sections=sections);m.apply_transform(trimesh.geometry.align_vectors([0,0,1],b-a));m.apply_translation((a+b)/2);return add(name,m,bone,mat)

def tube(name,rings,bone,mat,n=32,fold=0):
    # ring: (x,y,z, radius-x, radius-z)
    vs=[];fs=[]
    for j,(x,y,z,rx,rz) in enumerate(rings):
        for i in range(n):
            a=2*np.pi*i/n; k=1+fold*(.60*np.sin(5*a+j*.6)+.40*np.cos(9*a-j*.4));vs.append((x+rx*np.cos(a)*k,y,z+rz*np.sin(a)*k))
    for j in range(len(rings)-1):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n;c=b+n;d=a+n;fs.extend([(a,b,c),(a,c,d)])
    vs.extend([rings[0][:3],rings[-1][:3]])
    for i in range(n):fs.extend([(len(vs)-2,(i+1)%n,i),(len(vs)-1,(len(rings)-1)*n+i,(len(rings)-1)*n+(i+1)%n)])
    m=trimesh.Trimesh(vertices=vs,faces=fs,process=False);m.fix_normals();return add(name,m,bone,mat)

def line(name,points,r,bone,mat):
    for i in range(len(points)-1):rod(name+str(i),points[i],points[i+1],r,bone,mat,8)
# Skeleton: each mesh section has a single bone weight for robust portable animation.
# Joint centres, world-space bind pose. Left/right refer to character's sides.
J=[('Root',None,(0,0,0)),('Hips','Root',(0,.96,0)),('Spine','Hips',(0,1.13,0)),('Chest','Spine',(0,1.39,0)),('Neck','Chest',(0,1.57,0)),('Head','Neck',(0,1.65,0))]
for s,sg in [('L',1),('R',-1)]:
    J += [('UpperArm_'+s,'Chest',(sg*.215,1.48,0)),('Forearm_'+s,'UpperArm_'+s,(sg*.48,1.40,0)),('Hand_'+s,'Forearm_'+s,(sg*.70,1.34,0)),('Thigh_'+s,'Hips',(sg*.105,.98,0)),('Shin_'+s,'Thigh_'+s,(sg*.13,.53,0)),('Foot_'+s,'Shin_'+s,(sg*.13,.105,0))]
# torso and traditional high waist trousers
T='Chest';H='Hips';S='Spine'
tube('Pelvis',[(0,.88,0,.205,.105),(0,.96,0,.225,.13),(0,1.06,0,.205,.115),(0,1.12,0,.18,.10)],H,'cloth',40,.035)
tube('Jacket lower',[(0,1.02,0,.19,.115),(0,1.12,0,.18,.108),(0,1.22,0,.20,.118),(0,1.32,0,.21,.12)],S,'cloth',40,.035)
tube('Field jacket',[(0,1.24,0,.20,.12),(0,1.35,0,.23,.13),(0,1.46,0,.25,.12),(0,1.51,0,.21,.09),(0,1.57,0,.10,.075)],T,'cloth',48,.025)
tube('Utility belt',[(0,1.045,0,.202,.124),(0,1.105,0,.20,.125)],H,'vest_dark',40)
box('Belt buckle',(0,1.075,.133),(.075,.045,.025),H,'metal')
box('Buckle insert',(0,1.075,.149),(.052,.028,.006),H,'vest_dark')
# vest contoured body and utility pouches
for sign in (-1,1):
    x=sign*.104
    ell('Vest front panel',(x,1.355,.111),(.111,.174,.035),T,'vest')
    ell('Vest back panel',(x,1.355,-.111),(.112,.169,.032),T,'vest')
    box('Shoulder webbing',(sign*.13,1.485,.09),(.06,.13,.033),T,'web',-sign*.12)
    for i in range(3):
        box('MOLLE webbing',(x,1.40-i*.032,.148),(.18,.013,.014),T,'web')
    for i in range(2):
        px=sign*(.053+i*.085)
        box('Utility pouch',(px,1.255,.157),(.074,.112,.055),T,'vest_dark')
        box('Pouch flap',(px,1.31,.188),(.079,.029,.014),T,'web')
        box('Pouch strap',(px,1.27,.19),(.012,.064,.008),T,'web')
for i in range(6):box('Front zipper tooth',(0,1.27+i*.041,.139),(.012,.026,.009),T,'vest_dark')
# Kurdish flag patch on chest
box('Flag patch backing',(-.106,1.447,.153),(.091,.058,.009),T,'vest_dark')
for i,mat in enumerate(['green','white','red']):box('Flag '+mat,(-.106,1.433+i*.016,.159),(.079,.016,.005),T,mat)
ell('Flag sun',(-.106,1.449,.163),(.010,.010,.002),T,'gold',2)
for i in range(21):
    a=i*2*np.pi/21; rod('Sun ray',(-.106+.008*np.cos(a),1.449+.008*np.sin(a),.164),(-.106+.015*np.cos(a),1.449+.015*np.sin(a),.164),.0012,T,'gold',5)
# Collar and neck
ell('Neck',(0,1.59,0),(.067,.082,.063),'Neck','skin')
for sign in (-1,1):box('Collar',(sign*.067,1.542,.069),(.074,.08,.02),T,'cloth_dark',sign*.38)
# Limbs in relaxed T bind pose
for s,sg in [('L',1),('R',-1)]:
    ua='UpperArm_'+s;fa='Forearm_'+s;ha='Hand_'+s;th='Thigh_'+s;sh='Shin_'+s;ft='Foot_'+s
    def limb(name,a,b,rings,bone,mat,fold=0):
        # tube constructed along local Y then aligned to segment
        a=np.asarray(a);b=np.asarray(b);L=np.linalg.norm(b-a)
        rr=[(0,t*L,0,rx,rz) for t,rx,rz in rings]
        m=tube(name,rr,bone,mat,24,fold);m.apply_transform(trimesh.geometry.align_vectors([0,1,0],(b-a)/L));m.apply_translation(a)
    a=(sg*.215,1.48,0);b=(sg*.48,1.40,0);c=(sg*.70,1.34,0)
    limb('Upper sleeve '+s,a,b,[(0,.090,.092),(.18,.096,.093),(.6,.081,.078),(1,.065,.066)],ua,'cloth',.07)
    limb('Fore sleeve '+s,b,c,[(0,.067,.067),(.23,.073,.069),(.7,.052,.053),(1,.045,.048)],fa,'cloth',.085)
    ell('Elbow fabric '+s,b,(.067,.067,.069),fa,'cloth_dark')
    limb('Cuff '+s,(sg*.665,1.349,0),c,[(0,.050,.052),(1,.048,.050)],fa,'cloth_dark')
    # hands and separate fingers
    ell('Palm '+s,(sg*.741,1.327,.002),(.057,.034,.021),ha,'skin')
    for i in range(4):
        z=-.020+i*.012; y=1.323-i*.003; end=sg*(.801-abs(i-1.4)*.008)
        rod('Finger '+s,(sg*.758,y,z),(end,y-.008,z),.0085,ha,'skin',10)
        ell('Finger tip '+s,(end,y-.008,z),(.009,.009,.009),ha,'skin_light',1)
    rod('Thumb '+s,(sg*.728,1.331,.015),(sg*.763,1.308,.034),.012,ha,'skin',10)
    # Kurdish-style loose field trousers, gaiters and boots
    x=sg*.105; xx=sg*.13
    tube('Upper trousers '+s,[(xx,.51,0,.106,.101),(xx,.60,0,.133,.119),(x,.77,0,.151,.135),(x,.91,0,.135,.125),(x,.99,0,.11,.105)],th,'cloth',36,.075)
    tube('Lower trousers '+s,[(xx,.13,0,.069,.074),(xx,.23,0,.081,.080),(xx,.36,0,.102,.098),(xx,.48,0,.111,.103),(xx,.55,0,.108,.103)],sh,'cloth',32,.085)
    ell('Knee fold '+s,(xx,.53,0),(.106,.071,.101),sh,'cloth')
    box('Cargo pocket '+s,(x+sg*.085,.73,.096),(.094,.14,.045),th,'cloth_dark',sg*.10)
    box('Cargo flap '+s,(x+sg*.085,.79,.124),(.105,.036,.017),th,'seam',sg*.10)
    tube('Boot ankle '+s,[(xx,.075,0,.072,.074),(xx,.13,0,.071,.073),(xx,.19,0,.068,.072),(xx,.225,0,.066,.068)],ft,'boot',28)
    ell('Boot foot '+s,(xx,.063,.060),(.079,.061,.148),ft,'boot')
    ell('Boot sole '+s,(xx,.021,.060),(.083,.023,.153),ft,'sole')
    for i in range(5):
        yy=.095+i*.018;zz=.136-i*.014
        rod('Boot lace '+s,(xx-.029,yy,zz),(xx+.029,yy+.006,zz),.003,ft,'seam',7)
# Head sculpted profiles: face points toward +Z.
head='Head'
tube('Head sculpt',[(0,1.605,.012,.040,.045),(0,1.634,.016,.068,.064),(0,1.68,.006,.089,.076),(0,1.73,-.002,.098,.087),(0,1.78,-.008,.092,.084),(0,1.83,-.012,.068,.066),(0,1.85,-.012,.025,.034)],head,'skin',48)
for sg in (-1,1):
    ell('Ear',(sg*.096,1.714,-.004),(.019,.032,.018),head,'skin')
    ell('Ear inner',(sg*.105,1.714,.005),(.009,.020,.008),head,'skin_dark')
    ell('Cheek',(sg*.051,1.685,.057),(.045,.035,.031),head,'skin')
    ell('Eye socket',(sg*.041,1.737,.073),(.036,.017,.014),head,'skin_dark')
    ell('Eye white',(sg*.041,1.737,.083),(.026,.010,.008),head,'white',3)
    ell('Iris',(sg*.040,1.737,.090),(.010,.010,.004),head,'iris',2)
    ell('Pupil',(sg*.040,1.737,.093),(.0048,.006,.002),head,'black',2)
    ell('Eye glint',(sg*.040-.003,1.740,.095),(.0025,.0025,.001),head,'white',1)
    line('Eyebrow',[(sg*.015,1.757,.084),(sg*.038,1.761,.084),(sg*.067,1.753,.074)],.0055,head,'hair')
    ell('Side beard',(sg*.073,1.662,.044),(.022,.050,.033),head,'hair')
    ell('Moustache',(sg*.022,1.672,.085),(.029,.010,.012),head,'hair')
# nose, beard and mouth
ell('Nose bridge',(0,1.713,.085),(.017,.037,.017),head,'skin_light')
ell('Nose tip',(0,1.693,.103),(.024,.015,.023),head,'skin')
for sg in (-1,1):ell('Nostril',(sg*.014,1.686,.110),(.007,.004,.004),head,'skin_dark')
ell('Beard jaw',(0,1.637,.044),(.072,.039,.045),head,'hair')
ell('Beard chin',(0,1.625,.056),(.045,.026,.036),head,'hair')
ell('Lip',(0,1.657,.088),(.028,.006,.008),head,'skin_dark')
rod('Mouth',(-.024,1.658,.096),(.024,1.658,.096),.002,head,'black')
# short dark hair under Kurdish patterned head wrap
ell('Hair cap',(0,1.797,-.012),(.099,.066,.086),head,'hair')
for i in range(9):
    x=(i-4)*.018;ell('Hair lock',(x,1.782+(.018*(1-abs(x)/.1)),.058),(.022,.026,.020),head,'hair_light' if i%3==0 else 'hair')
# headscarf: stacked cloth rings with woven marks
for i in range(4):
    y=1.799+i*.023;rx=[.106,.114,.110,.086][i];rz=[.093,.101,.096,.076][i]
    tube('Head wrap layer',[(0,y,-.009,rx*.96,rz*.96),(0,y+.013,-.012,rx,rz),(0,y+.026,-.012,rx*.91,rz*.91)],head,'scarf',48,.025)
    for j in range(30):
        a=j*2*np.pi/30+i*.13
        a2=a+.09
        rod('Woven scarf mark',(rx*np.cos(a),y+.007,-.012+rz*np.sin(a)),(rx*np.cos(a2),y+.019,-.012+rz*np.sin(a2)),.0028,head,'scarf_light',5)
ell('Head wrap crown',(0,1.887,-.014),(.078,.028,.070),head,'scarf')
# scarf tail behind shoulder, attached to head
line('Scarf tail edge',[(.078,1.82,-.061),(.115,1.72,-.075),(.145,1.62,-.08)],.025,head,'scarf')
for i in range(8):rod('Tail woven stripe',(.08+i*.008,1.81-i*.023,-.055),(.12+i*.006,1.79-i*.023,-.055),.0025,head,'scarf_light',5)
# Write a standard glTF 2.0 binary directly, including skin and animation.
B=bytearray(); views=[]; access=[]
def acc(a,typ,component,target=None,limits=False):
    a=np.ascontiguousarray(a); B.extend(b'\0'*((-len(B))%4)); off=len(B); B.extend(a.tobytes()); v={'buffer':0,'byteOffset':off,'byteLength':a.nbytes}
    if target:v['target']=target
    views.append(v); d={'bufferView':len(views)-1,'componentType':component,'count':len(a),'type':typ}
    if limits:
        aa=a.reshape(len(a),-1);d.update(min=aa.min(axis=0).tolist(),max=aa.max(axis=0).tolist())
    access.append(d);return len(access)-1
names=[x[0] for x in J]; centers={n:np.array(c) for n,p,c in J}; nodes=[]
for n,p,c in J:
    nodes.append({'name':n,'translation':(centers[n]-(centers[p] if p else 0)).tolist()})
for i,(n,p,c) in enumerate(J):
    if p:nodes[names.index(p)].setdefault('children',[]).append(i)
materials=[]; primitives=[]
for mat,col in P.items():
    group=[(m,bone) for n,m,bone,k in parts if k==mat]
    if not group:continue
    v=[];norm=[];inds=[];ji=[];weights=[];off=0
    for m,bone in group:
        vv=np.asarray(m.vertices);v.append(vv);norm.append(m.vertex_normals);inds.append(m.faces+off);off+=len(vv)
        x=np.zeros((len(vv),4),np.uint16);x[:,0]=names.index(bone);ji.append(x)
        x=np.zeros((len(vv),4),np.float32);x[:,0]=1;weights.append(x)
    matid=len(materials);materials.append({'name':mat,'pbrMetallicRoughness':{'baseColorFactor':[*[x/255 for x in col],1],'metallicFactor':.12 if mat=='metal' else 0,'roughnessFactor':.8}})
    primitives.append({'attributes':{'POSITION':acc(np.vstack(v).astype('<f4'),'VEC3',5126,34962,True),'NORMAL':acc(np.vstack(norm).astype('<f4'),'VEC3',5126,34962),'JOINTS_0':acc(np.vstack(ji).astype('<u2'),'VEC4',5123,34962),'WEIGHTS_0':acc(np.vstack(weights).astype('<f4'),'VEC4',5126,34962)},'indices':acc(np.vstack(inds).astype('<u4').reshape(-1),'SCALAR',5125,34963),'material':matid})
ib=[]
for n,p,c in J:
    m=np.eye(4);m[:3,3]=-centers[n];ib.append(m.T.reshape(-1))
ib=acc(np.array(ib,dtype='<f4'),'MAT4',5126)
nodes.append({'name':'Peshmerga character mesh','mesh':0,'skin':0})
def quat(axis,deg):
    a=np.radians(deg)/2;return np.array([*(np.asarray(axis)*np.sin(a)),np.cos(a)])
def mul(a,b):
    v=a[:3]*b[3]+b[:3]*a[3]+np.cross(a[:3],b[:3]);return np.array([*v,a[3]*b[3]-np.dot(a[:3],b[:3])])
def anim(name,duration,walk=False):
    t=np.linspace(0,duration,25); ti=acc(t.astype('<f4'),'SCALAR',5126,limits=True);sam=[];channels=[]
    def track(n,path,data):
        sam.append({'input':ti,'output':acc(np.asarray(data,dtype='<f4'),'VEC4' if path=='rotation' else 'VEC3',5126),'interpolation':'LINEAR'});channels.append({'sampler':len(sam)-1,'target':{'node':names.index(n),'path':path}})
    phase=t/duration*2*np.pi
    track('Hips','translation',[centers['Hips']+np.array([0,(.018*np.sin(p)**2 if walk else .004*np.sin(p)),0]) for p in phase])
    track('Chest','rotation',[quat([0,1,0],(4 if walk else 1)*np.sin(p)) for p in phase])
    track('Head','rotation',[quat([0,1,0],(-2 if walk else 3)*np.sin(p)) for p in phase])
    for s,sg in [('L',1),('R',-1)]:
        track('UpperArm_'+s,'rotation',[mul(quat([1,0,0],sg*(22 if walk else 1.5)*np.sin(p)),quat([0,0,1],-sg*65)) for p in phase])
        track('Forearm_'+s,'rotation',[quat([0,0,1],sg*(5+ (7 if walk else 1)*np.sin(p))) for p in phase])
        track('Thigh_'+s,'rotation',[quat([1,0,0],-sg*(26 if walk else 0)*np.sin(p)) for p in phase])
        track('Shin_'+s,'rotation',[quat([1,0,0],max(0,sg*np.sin(p))*(36 if walk else 0)) for p in phase])
        track('Foot_'+s,'rotation',[quat([1,0,0],-max(0,sg*np.sin(p))*(13 if walk else 0)) for p in phase])
    return {'name':name,'samplers':sam,'channels':channels}
animations=[anim('Idle',3),anim('Walk',1.15,True)]
B.extend(b'\0'*((-len(B))%4)); doc={'asset':{'version':'2.0','generator':'Procedural Peshmerga Character'},'scene':0,'scenes':[{'nodes':[0,len(J)]}],'nodes':nodes,'meshes':[{'name':'Peshmerga','primitives':primitives}],'skins':[{'name':'Humanoid rig','inverseBindMatrices':ib,'skeleton':0,'joints':list(range(len(J)))}],'animations':animations,'materials':materials,'accessors':access,'bufferViews':views,'buffers':[{'byteLength':len(B)}]}
j=json.dumps(doc,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
OUT.write_bytes(struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(B))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(B),b'BIN\0')+B)
print(f'{OUT}: {len(parts)} mesh sections, {len(J)} bones, {len(animations)} animations, {OUT.stat().st_size:,} bytes')
