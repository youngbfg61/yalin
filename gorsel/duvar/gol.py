"""Yalın için özgün 3D manzara. Kullanım: manzara.py ÇIKTI.png GENİŞLİK ÖRNEK [gece]"""
import math, random, sys, time
import bpy, numpy as np
from mathutils import Vector
cikti, W, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); gece = "gece" in sys.argv
random.seed(7); R = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
lin = lambda h: tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in (1,3,5))
# --- gürültü
P = R.permutation(512); P = np.concatenate([P,P,P]); ACI = R.random(1536)*2*np.pi
def perlin(x,y):
    xi,yi=np.floor(x).astype(int),np.floor(y).astype(int); xf,yf=x-xi,y-yi; xi&=511; yi&=511
    u,v=xf**3*(xf*(xf*6-15)+10),yf**3*(yf*(yf*6-15)+10)
    def g(i,j): a=ACI[P[P[(xi+i)&511]+((yi+j)&511)]]; return np.cos(a)*(xf-i)+np.sin(a)*(yf-j)
    return (g(0,0)*(1-u)+g(1,0)*u)*(1-v)+(g(0,1)*(1-u)+g(1,1)*u)*v
def fbm(x,y,o=5): return sum(perlin(x*2**i+i*17.3,y*2**i+i*9.1)*.5**i for i in range(o))
def sirt(x,y,o=6):
    t=0;w=1.;a=1.
    for i in range(o):
        n=(1-np.abs(perlin(x*2**i+i*31.7,y*2**i+i*11.9))*1.9).clip(0)**2*w; t=t+n*a; w=(n*1.6).clip(0,1); a*=.48
    return t
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(((x-a)/(b-a)).clip(0,1))
def yer(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float)
    xc=10*np.sin(y/38+.6)+4; gen=17+13*ss(-10,60,y)+fbm(x/22,y/22,3)*9
    d=np.abs(x-xc)-gen; d=np.maximum(d,y-128+fbm(x/30,y/9+5,2)*14); d=np.maximum(d,-(y+13)+fbm(x/9,y*0+2,3)*5)
    d=np.maximum(d,9-np.hypot((x+7)/1.5,(y+27))*1.0+fbm(x/4,y/4,2)*1.5); d=np.maximum(d,7-np.hypot((x-13)/1.3,(y+25))+fbm(x/4+8,y/4,2)*1.5)
    h=-2.2+2.5*ss(-5,1.2,d)+ss(0,55,d)*(9+10*fbm(x/40+3,y/40,4))+d.clip(0)*.05
    h=h+ss(2,20,d)*fbm(x/9,y/9,4)*1.6
    dag=ss(105,215,y+np.abs(x)*.28)*ss(4,60,d)
    h=h+dag*(sirt(x/120+1.7,y/120+.4)*37+10+fbm(x/14,y/14,4)*3.2)*(.66+.62*np.exp(-((x+34)/50)**2)+.34*np.exp(-((x-88)/45)**2))
    return h
def ag(ad,v,f,mal=None,yumusak=True):
    m=bpy.data.meshes.new(ad); m.from_pydata(v,[],f); m.update()
    if yumusak: m.polygons.foreach_set("use_smooth",[True]*len(m.polygons))
    if mal: m.materials.append(mal)
    return m
def koy(m,yer_=(0,0,0),don=(0,0,0),olc=(1,1,1),ad="n"):
    o=bpy.data.objects.new(ad,m); o.location=yer_; o.rotation_euler=don; o.scale=olc; S.collection.objects.link(o); return o
# --- malzeme: uzaklaştıkça havaya karışır
HAVA=lin("#27435a" if gece else "#b3b6d6")
def malzeme(ad,renk=None,oznitelik=False,puruz=.9,sis=(70,420,.62),kabart=0,isik=None,cesit=0):
    m=bpy.data.materials.new(ad); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; n.clear()
    b=n.new("ShaderNodeBsdfPrincipled"); b.inputs["Roughness"].default_value=puruz; b.inputs["Specular IOR Level"].default_value=.25
    if oznitelik: a=n.new("ShaderNodeAttribute"); a.attribute_name="renk"; kay=a.outputs["Color"]
    else: a=n.new("ShaderNodeRGB"); a.outputs[0].default_value=(*renk,1); kay=a.outputs[0]
    if cesit:
        i=n.new("ShaderNodeObjectInfo"); h=n.new("ShaderNodeHueSaturation"); k=n.new("ShaderNodeMapRange"); k.inputs[3].default_value=.5-cesit*.12; k.inputs[4].default_value=.5+cesit*.03
        k2=n.new("ShaderNodeMapRange"); k2.inputs[3].default_value=1-cesit*.5; k2.inputs[4].default_value=1+cesit*.5
        l.new(i.outputs["Random"],k.inputs[0]); l.new(i.outputs["Random"],k2.inputs[0]); l.new(k.outputs[0],h.inputs["Hue"]); l.new(k2.outputs[0],h.inputs["Value"]); l.new(kay,h.inputs["Color"]); kay=h.outputs[0]
    l.new(kay,b.inputs["Base Color"])
    if isik: b.inputs["Emission Color"].default_value=(*isik[0],1); b.inputs["Emission Strength"].default_value=isik[1]
    if kabart:
        t=n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=kabart[0]; t.inputs["Detail"].default_value=6; g=n.new("ShaderNodeTexCoord"); l.new(g.outputs["Object"],t.inputs["Vector"])
        k=n.new("ShaderNodeBump"); k.inputs["Strength"].default_value=kabart[1]; k.inputs["Distance"].default_value=kabart[2]; l.new(t.outputs[0],k.inputs["Height"]); l.new(k.outputs[0],b.inputs["Normal"])
    e=n.new("ShaderNodeEmission"); e.inputs[0].default_value=(*HAVA,1); e.inputs[1].default_value=.5 if gece else .95
    c=n.new("ShaderNodeCameraData"); r=n.new("ShaderNodeMapRange"); r.inputs[1].default_value,r.inputs[2].default_value,r.inputs[4].default_value=sis; r.interpolation_type="SMOOTHSTEP"
    x=n.new("ShaderNodeMixShader"); o=n.new("ShaderNodeOutputMaterial")
    l.new(c.outputs["View Distance"],r.inputs[0]); l.new(r.outputs[0],x.inputs[0]); l.new(b.outputs[0],x.inputs[1]); l.new(e.outputs[0],x.inputs[2]); l.new(x.outputs[0],o.inputs[0]); return m
# --- arazi
def arazi(ad,x0,x1,y0,y1,adim):
    X,Y=np.meshgrid(np.arange(x0,x1,adim),np.arange(y0,y1,adim)); H=yer(X,Y); ny,nx=X.shape
    gy,gx=np.gradient(H,adim); egim=1/np.sqrt(1+gx**2+gy**2)
    m=bpy.data.meshes.new(ad); m.vertices.add(nx*ny); m.vertices.foreach_set("co",np.stack([X,Y,H],-1).ravel())
    i=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)).ravel(); q=np.stack([i,i+1,i+nx+1,i+nx],-1).ravel(); k=len(i)
    m.loops.add(k*4); m.loops.foreach_set("vertex_index",q); m.polygons.add(k); m.polygons.foreach_set("loop_start",np.arange(k)*4); m.polygons.foreach_set("use_smooth",np.ones(k,bool)); m.update(calc_edges=True)
    C=lambda h:np.array(lin(h)); n1=(fbm(X/7,Y/7,4)*1.3+.5).clip(0,1)[...,None]; n2=(fbm(X/28+9,Y/28,3)*1.5+.5).clip(0,1)[...,None]
    r=C("#6f8f3a")*(1-n1)+C("#97a645")*n1; r=r*(1-n2*.55)+C("#c9a14a")*n2*.55
    kaya=C("#7f7a80")*(1-n1)+C("#59586a")*n1; kk=(1-ss(.70,.84,egim+fbm(X/5,Y/5,3)*.08))[...,None]; kk=np.maximum(kk,ss(24,38,H+fbm(X/12,Y/12,3)*9)[...,None]); r=r*(1-kk)+kaya*kk
    kar=(ss(27,36,H+fbm(X/10+4,Y/10,4)*13)*ss(.40,.58,egim+fbm(X/3,Y/3,3)*.1))[...,None]; r=r*(1-kar)+C("#fbf3ee")*kar
    kum=(1-ss(.12,.5,H+fbm(X/4,Y/4,2)*.4))[...,None]; r=r*(1-kum)+C("#d9b98a")*kum
    a=m.color_attributes.new("renk","FLOAT_COLOR","POINT"); a.data.foreach_set("color",np.concatenate([r,np.ones((ny,nx,1))],-1).astype(np.float32).ravel())
    m.materials.append(malzeme(ad,oznitelik=True,kabart=(1.6,.35,.25))); koy(m)
arazi("on",-60,60,-40,60,.16); arazi("arka",-190,190,59.8,300,.36); arazi("sol",-190,-59.9,-40,60,.6); arazi("sag",59.9,190,-40,60,.6)
# --- su
su=malzeme("su",lin("#0d4a55"),puruz=.045,sis=(70,330,.45),kabart=(1.1,.05,.2)); b=[x for x in su.node_tree.nodes if x.type=="BSDF_PRINCIPLED"][0]; b.inputs["Specular IOR Level"].default_value=.9
koy(ag("su",[(-190,-40,0),(190,-40,0),(190,200,0),(-190,200,0)],[(0,1,2,3)],su))
# --- ağaçlar
def cam(t,koyu):
    v,f=[],[]; r=random.Random(t); n=11; kat=r.randint(7,9)
    for k in range(kat):
        o=k/kat; z0,z1=.9+o*4.6,.9+o*4.6+1.75*(1-o*.45); q=1.55*(1-o)**.85+.16; b=len(v); v.append((r.uniform(-.04,.04),r.uniform(-.04,.04),z1))
        don=r.random()*6
        for i in range(n*2):
            a=don+i*math.pi/n; w=q*(r.uniform(.92,1.12) if i%2 else r.uniform(.62,.74)); v.append((math.cos(a)*w,math.sin(a)*w,z0-(.22 if i%2 else 0)+r.uniform(-.07,.07)))
        f+=[(b,b+1+i,b+1+(i+1)%(2*n)) for i in range(2*n)]; f.append(tuple(b+1+i for i in reversed(range(2*n))))
    g=len(f); b=len(v)
    for z in (-.6,1.4): v+=[(math.cos(a)*.15,math.sin(a)*.15,z) for a in np.arange(6)*math.pi/3]
    f+=[(b+i,b+(i+1)%6,b+6+(i+1)%6,b+6+i) for i in range(6)]
    m=ag("cam",v,f,koyu,False); m.materials.append(govde); m.polygons.foreach_set("material_index",[0]*g+[1]*6); return m
def yaprakli(t,mal):
    import bmesh
    r=random.Random(t); bm=bmesh.new()
    for i in range(75):
        a=r.random()*6.28; b=math.acos(r.uniform(-.75,1)); u=r.uniform(.72,1)*1.35; c=Vector((math.sin(b)*math.cos(a)*u,math.sin(b)*math.sin(a)*u,3.0+math.cos(b)*u*1.15)); q=r.uniform(.28,.5)
        y=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=q)["verts"]
        for x in y: x.co*=r.uniform(.78,1.2); x.co.z*=.7; x.co+=c
    g=len(bm.faces); k=bmesh.ops.create_cone(bm,segments=7,radius1=.2,radius2=.1,depth=3)["verts"]
    for x in k: x.co.z+=1.1
    m=bpy.data.meshes.new("yap"); bm.faces.ensure_lookup_table()
    for i,x in enumerate(bm.faces): x.material_index=int(i>=g); x.smooth=False
    bm.to_mesh(m); m.materials.append(mal); m.materials.append(govde); return m
govde=malzeme("govde",lin("#5b3d2b")); 
CAM=[cam(i,malzeme(f"cam{i}",lin(h),cesit=.5)) for i,h in enumerate(("#2c5b45","#356b4a","#24513f","#477a48"))]
YAP=[yaprakli(i,malzeme(f"yap{i}",lin(h),cesit=.45)) for i,h in enumerate(("#c98a35","#a8542f","#c9a243","#7f8f3e"))]
KX,KY,KZ=0,-31,6.6; KKX=next(x for x in np.arange(4,-40,-.2) if yer(x,8.)>.55)-3.6
n=0
def dik(sayi,x0,x1,y0,y1,b0,b1,yog):
    global n
    X,Y=R.uniform(x0,x1,sayi),R.uniform(y0,y1,sayi); H=yer(X,Y); E=np.hypot(yer(X+.5,Y)-H,yer(X,Y+.5)-H)*2; N=fbm(X/16+40,Y/16,3)
    for x,y,h,e,k in zip(X,Y,H,E,N):
        if h<.7 or h>27+k*12 or e>1.0 or k<yog+R.uniform(-.12,.12): continue
        if y<-6 and abs(x-KX)<15+ (y+31)*.35: continue
        if (x<0 and x>KKX-5.5 and -20<y<13): continue
        c=k+R.uniform(-.25,.25)>.02 or h>12; o=koy(random.choice(CAM if c else YAP),(x,y,h-.1),(R.uniform(-.04,.04),R.uniform(-.04,.04),R.uniform(0,6.28)),[R.uniform(b0,b1)*(1 if c else .95)]*3); n+=1
dik(2600,-60,60,-24,60,.75,1.45,-.08); dik(9000,-185,185,60,235,.8,1.6,-.16)
for x,y,b in ((-20,-14,1.9),(-23.5,-11,1.5),(-17,-10.5,1.2),(23,-15,2.1),(27,-12,1.7)): koy(CAM[n%4],(x,y,float(yer(x,y))-.15),(0,0,x),[b]*3); n+=1
# --- çimen, çiçek, taş (yakın plan)
def cimen(t,mal,cicek=None):
    r=random.Random(t); v,f,mi=[],[],[]
    for i in range(26):
        a,u=r.random()*6.28,r.random()*.3; x,y=math.cos(a)*u,math.sin(a)*u; h=r.uniform(.22,.5); d=r.random()*6.28; e=r.uniform(.05,.22); b=len(v); w=.013
        v+=[(x-w*math.sin(d),y+w*math.cos(d),0),(x+w*math.sin(d),y-w*math.cos(d),0),(x+math.cos(d)*e*.4+w*.7,y+math.sin(d)*e*.4,h*.6),(x+math.cos(d)*e,y+math.sin(d)*e,h)]; f+=[(b,b+1,b+2),(b,b+2,b+3)]; mi+=[0,0]
        if cicek and i<5:
            c=Vector((x+math.cos(d)*e,y+math.sin(d)*e,h)); b=len(v); v+=[tuple(c+Vector((math.cos(q)*.05,math.sin(q)*.05,.02*(j%2)))) for j,q in enumerate(np.arange(8)*math.pi/4)]; f.append(tuple(range(b,b+8))); mi.append(1)
    m=ag("cim",v,f,mal,False)
    if cicek: m.materials.append(cicek)
    m.polygons.foreach_set("material_index",mi); return m
c1,c2=malzeme("ci1",lin("#86a03e"),cesit=.5),malzeme("ci2",lin("#c2ad55"),cesit=.4)
CIM=[cimen(1,c1),cimen(2,c1),cimen(3,c2)]; CIC=[cimen(4+i,c1,malzeme(f"cc{i}",lin(h))) for i,h in enumerate(("#fff1e2","#e5533d","#b48be0"))]
X,Y=R.uniform(-30,30,95000),-31+R.power(1.5,95000)*42; H=yer(X,Y); N=fbm(X/5,Y/5,3)
for x,y,h,k in zip(X,Y,H,N):
    if h<.42 or (abs(x-KKX)<4 and abs(y-8)<3.4) or R.random()>.66+k: continue
    koy(random.choice(CIC if (k>.12 and R.random()<.28) else CIM),(x,y,h-.02),(0,0,R.uniform(0,6.28)),[R.uniform(.7,1.35)]*3)
import bmesh
TAS=[]
for t in range(4):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
    for x in bm.verts: q=x.co*1.3+Vector((t*9,0,0)); x.co*=1+.45*float(perlin(np.array([q.x+q.z]),np.array([q.y-q.z*.6]))[0]); x.co.z*=.65
    m=bpy.data.meshes.new("tas"); bm.to_mesh(m); m.materials.append(malzeme(f"tas{t}",lin("#93877c"),cesit=.5,kabart=(5,.4,.1))); TAS.append(m)
X,Y=R.uniform(-45,45,5000),R.uniform(-28,60,5000); H=yer(X,Y)
for x,y,h in zip(X,Y,H):
    kiyi=-.5<h<.65
    if kiyi and R.random()<.22 or h>.65 and R.random()<.014: koy(random.choice(TAS),(x,y,h),(R.uniform(-.3,.3),0,R.uniform(0,6)),[abs(R.normal(.22,.22))+.1]*3)
# --- kulübe, iskele, kayık
def kutu(x,y,z,dx,dy,dz,m,don=0): o=koy(ag("k",[(a*dx/2,b*dy/2,c*dz/2) for a in(-1,1) for b in(-1,1) for c in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False),(x,y,z),(0,0,don)); return o
bos=bpy.data.objects.new("kulube",None); S.collection.objects.link(bos)
ah,ca,pe,ka,ko=malzeme("ahsap",lin("#8a5636"),kabart=(3,.3,.05)),malzeme("cati",lin("#7d3524")),malzeme("pencere",lin("#ffcf87"),isik=(lin("#ffb457"),14 if gece else 5)),malzeme("kapi",lin("#1f6f62")),malzeme("koyuahsap",lin("#5a3a28"))
pr=[kutu(0,0,1.3,5,3.8,2.6,ah),kutu(0,-1.93,1.0,.95,.08,1.95,ka),kutu(-1.55,-1.93,1.45,.95,.08,.9,pe),kutu(1.55,-1.93,1.45,.95,.08,.9,pe),kutu(-2.52,0,1.45,.08,1.1,.9,pe),kutu(1.5,.7,4.2,.6,.6,1.7,malzeme("baca",lin("#8d8078"))),kutu(0,-2.6,.12,5.4,1.5,.2,ko)]
for s in(-1,1): pr.append(kutu(s*1.55,-1.95,1.45,.05,.1,.9,ko)); pr.append(kutu(s*1.55,-1.95,1.45,.95,.1,.05,ko))
pr.append(koy(ag("alin",[(-2.5,-1.9,2.6),(-2.5,1.9,2.6),(-2.5,0,4.3),(2.5,-1.9,2.6),(2.5,1.9,2.6),(2.5,0,4.3)],[(0,2,1),(3,4,5),(0,3,5,2),(1,2,5,4)],ah,False)))
for s in(-1,1): o=kutu(0,s*1.18,3.52,5.9,3.0,.16,ca); o.rotation_euler=(s*-.73,0,0); pr.append(o)
for o in pr: o.parent=bos
ky=8.; ks=next(x for x in np.arange(4,-40,-.2) if yer(x,ky)>.55); kx=ks-3.6; print("kulübe",kx,ks); bos.location=(kx,ky,float(yer(kx,ky-1))+.25); bos.rotation_euler=(0,0,.55); bos.scale=[1.0]*3
# düz zemin yerine kulübenin altına taş temel
t=kutu(0,-.3,-.9,5.4,5.0,1.9,malzeme("temel",lin("#80766d"))); t.parent=bos
IY=.5; ix=next(x for x in np.arange(-30,8,.2) if yer(x,IY)>.3 and yer(x+.2,IY)<=.3); 
for i in range(17): kutu(ix-1.2+i*.42,IY,.42,.36,1.3,.07,ko)
for i in range(4):
    for s in(-1,1): kutu(ix-.4+i*2,IY+s*.6,.0,.13,.13,1.5,ko)
v,f=[],[]; K=13
for j,(g,z) in enumerate(((1,.42),(.8,.05),(.72,.12),(.88,.40))):
    for i in range(K): u=i/(K-1)*2-1; v.append((u*1.7*(1 if j in(0,3) else .86),0,z+.16*u*u)); w=.62*g*(1-abs(u)**2.6); v[-1]=(v[-1][0],w,v[-1][2]); v.append((v[-1][0],-w,v[-1][2]))
for j in range(3):
    for i in range(K-1):
        for s in(0,1): a,b=(j*K+i)*2+s,((j+1)*K+i)*2+s; f.append((a,a+2,b+2,b))
for i in range(K-1): a=(K+i)*2; f.append((a,a+2,a+3,a+1)); a=(2*K+i)*2; f.append((a,a+1,a+3,a+2))
koy(ag("kayik",v,f,malzeme("kayik",lin("#c8452f"))),(ix+4.6,IY-2.2,-.06),(0,.02,.5),[1.25]*3)
# --- ışık ve gök
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; nn,l=w.node_tree.nodes,w.node_tree.links; nn.clear()
tc,sx,rp=nn.new("ShaderNodeTexCoord"),nn.new("ShaderNodeSeparateXYZ"),nn.new("ShaderNodeValToRGB"); l.new(tc.outputs["Generated"],sx.inputs[0]); l.new(sx.outputs["Z"],rp.inputs[0])
el=rp.color_ramp.elements; tn=((0,"#ffb878"),(.10,"#ffc48a"),(.22,"#f6bfa6"),(.38,"#8fbcd6"),(.65,"#3f8fb8"),(1,"#22699a")) if not gece else ((0,"#4b6a80"),(.1,"#36556f"),(.3,"#1c3550"),(.6,"#0f2138"),(1,"#081527"))
while len(el)<len(tn): el.new(.5)
for e,(p,h) in zip(el,tn): e.position=p; e.color=(*lin(h),1)
bg,wo=nn.new("ShaderNodeBackground"),nn.new("ShaderNodeOutputWorld"); bg.inputs[1].default_value=.5 if gece else 1.0; 
mp,bt,br,bm_=nn.new("ShaderNodeMapping"),nn.new("ShaderNodeTexNoise"),nn.new("ShaderNodeMapRange"),nn.new("ShaderNodeMix"); mp.inputs["Scale"].default_value=(1.5,1.5,7.5); mp.inputs["Location"].default_value=(.35,0,.9)
bt.inputs["Scale"].default_value=2.1; bt.inputs["Detail"].default_value=9; bt.inputs["Roughness"].default_value=.56; bt.inputs["Distortion"].default_value=.35; br.interpolation_type="SMOOTHSTEP"; br.inputs[1].default_value,br.inputs[2].default_value,br.inputs[4].default_value=.49,.70,.85 if not gece else .25
bm_.data_type="RGBA"; bm_.inputs["B"].default_value=(*lin("#fff0e4" if not gece else "#7f93ad"),1)
l.new(tc.outputs["Generated"],mp.inputs[0]); l.new(mp.outputs[0],bt.inputs["Vector"]); l.new(bt.outputs[0],br.inputs[0]); l.new(br.outputs[0],bm_.inputs["Factor"]); l.new(rp.outputs[0],bm_.inputs["A"]); l.new(bm_.outputs["Result"],bg.inputs[0]); renk=bg
if gece:
    vo=nn.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=130; r2=nn.new("ShaderNodeMapRange"); r2.inputs[1].default_value,r2.inputs[2].default_value,r2.inputs[3].default_value,r2.inputs[4].default_value=.0,.055,2.2,0
    l.new(tc.outputs["Generated"],vo.inputs["Vector"]); l.new(vo.outputs["Distance"],r2.inputs[0]); e2=nn.new("ShaderNodeBackground"); l.new(r2.outputs[0],e2.inputs[1]); ad=nn.new("ShaderNodeAddShader"); l.new(bg.outputs[0],ad.inputs[0]); l.new(e2.outputs[0],ad.inputs[1]); renk=ad
l.new(renk.outputs[0],wo.inputs[0])
g=bpy.data.lights.new("gunes","SUN"); g.energy=1.1 if gece else 5.6; g.angle=.02; g.color=lin("#a9c8ff") if gece else lin("#ffce96"); o=bpy.data.objects.new("g",g); S.collection.objects.link(o); o.rotation_euler=Vector((.78,.42,-.36)).to_track_quat("-Z","Y").to_euler()
# --- kamera
k=bpy.data.cameras.new("k"); k.lens=27; k.clip_end=900; o=bpy.data.objects.new("k",k); S.collection.objects.link(o); o.location=(KX,KY,float(yer(KX,KY))+3.1); o.rotation_euler=(Vector((1.5,60,15.5))-o.location).to_track_quat("-Z","Y").to_euler(); S.camera=o
S.render.engine="CYCLES"; c=S.cycles; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.sample_clamp_indirect=4
S.render.resolution_x=W; S.render.resolution_y=W*9//16; S.render.use_persistent_data=False; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.view_settings.exposure=1.15 if gece else .25
S.render.filepath=cikti; S.render.image_settings.file_format="PNG"; print("nesne",len(S.objects),"ağaç",n,"kamera",tuple(o.location),flush=True); t=time.time(); bpy.ops.render.render(write_still=True); print("süre",time.time()-t)
