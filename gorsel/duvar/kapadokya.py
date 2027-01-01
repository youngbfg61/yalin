"""Yalın için özgün 3D manzara: Kapadokya'da gün doğumu, peribacaları ve balonlar. Kullanım: kapadokya.py ÇIKTI.png GENİŞLİK ÖRNEK [gece]"""
import math, random, sys, time
import bpy, numpy as np
from mathutils import Vector
cikti, W, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); gece = "gece" in sys.argv
random.seed(11); R = np.random.default_rng(11)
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
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(((np.asarray(x,float)-a)/(b-a)).clip(0,1))
def ag(ad,v,f,mal=None,yumusak=True):
    m=bpy.data.meshes.new(ad); m.from_pydata(v,[],f); m.update()
    if yumusak: m.polygons.foreach_set("use_smooth",[True]*len(m.polygons))
    if mal: m.materials.append(mal)
    return m
def koy(m,yer_=(0,0,0),don=(0,0,0),olc=(1,1,1),ad="n"):
    o=bpy.data.objects.new(ad,m); o.location=yer_; o.rotation_euler=don; o.scale=olc; S.collection.objects.link(o); return o
# --- malzeme: uzaklaştıkça havaya karışır
HAVA=lin("#33415f" if gece else "#dcb9b4")
def malzeme(ad,renk=None,oznitelik=False,puruz=.9,sis=(60,620,.78),kabart=0,isik=None,cesit=0):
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

# --- yer şekli: düz tabanlı vadi, iki yanında kıvrım kıvrım tüf sırtları
def kabar(x,y,o=4): return sum(np.abs(perlin(x*2**i+i*13.1,y*2**i+i*7.7))*1.7*.46**i for i in range(o))
def vadi(x,y): return np.abs(x-(14*np.sin(y/62+.35)-2+y*.05))-(12+9*ss(-20,70,y)+fbm(x/24,y/24,3)*6)
def yer(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float); d=vadi(x,y)
    h=fbm(x/30,y/30,3)*1.2+fbm(x/6,y/6,3)*.18
    yan=ss(0,26,d); h=h+yan*(4+kabar(x/24+3,y/34,4)*14)+ss(18,80,d)*5
    mesa=ss(150,235,y+fbm(x/60,y/60,2)*50); h=h+mesa*(13+kabar(x/46+8,y/60,4)*20)
    h=h+ss(2.5,-16,np.hypot((x-4)/1.7,y+44)-9)*6.5
    return h
C=lambda h:np.array(lin(h))
def tuf(X,Y,H,z):
    """Tüfün rengi: krem, pembe ve sarı katmanlar."""
    k=(np.sin(z*1.15+fbm(X/14,Y/14,3)*5)*.5+.5)[...,None]; n=(fbm(X/20+5,Y/20,3)*1.4+.5).clip(0,1)[...,None]
    r=C("#dcb891")*(1-n)+C("#cf977c")*n; return r*(1-k*.45)+C("#f0d8b4")*k*.45
def arazi(ad,x0,x1,y0,y1,adim):
    X,Y=np.meshgrid(np.arange(x0,x1,adim),np.arange(y0,y1,adim)); H=yer(X,Y); ny,nx=X.shape
    gy,gx=np.gradient(H,adim); egim=1/np.sqrt(1+gx**2+gy**2)
    m=bpy.data.meshes.new(ad); m.vertices.add(nx*ny); m.vertices.foreach_set("co",np.stack([X,Y,H],-1).ravel())
    i=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)).ravel(); q=np.stack([i,i+1,i+nx+1,i+nx],-1).ravel(); k=len(i)
    m.loops.add(k*4); m.loops.foreach_set("vertex_index",q); m.polygons.add(k); m.polygons.foreach_set("loop_start",np.arange(k)*4); m.polygons.foreach_set("use_smooth",np.ones(k,bool)); m.update(calc_edges=True)
    n1=(fbm(X/7,Y/7,4)*1.3+.5).clip(0,1)[...,None]; n2=(fbm(X/20+9,Y/20,3)*1.6+.45).clip(0,1)[...,None]
    ot=C("#7f8f45")*(1-n1)+C("#a3a457")*n1; ot=ot*(1-n2*.6)+C("#cdb071")*n2*.6
    yes=(ss(.80,.95,egim+fbm(X/5,Y/5,3)*.08)*(1-ss(4,15,H+fbm(X/10,Y/10,3)*5)))[...,None]
    r=tuf(X,Y,H,H)*(1-yes)+ot*yes
    a=m.color_attributes.new("renk","FLOAT_COLOR","POINT"); a.data.foreach_set("color",np.concatenate([r,np.ones((ny,nx,1))],-1).astype(np.float32).ravel())
    m.materials.append(malzeme(ad,oznitelik=True,kabart=(1.3,.4,.28))); koy(m)
arazi("on",-75,75,-50,75,.2); arazi("arka",-260,260,74.8,380,.6); arazi("sol",-260,-74.9,-50,75,.9); arazi("sag",74.9,260,-50,75,.9)
# --- uzakta Erciyes: karlı yanardağ
def erciyes():
    t,u=np.meshgrid(np.arange(240)*2*np.pi/240,np.linspace(0,1,70)); X,Y=np.cos(t)*u*520,np.sin(t)*u*520
    s=sirt(X/150+4,Y/150,5); Z=300*(1-u)**1.6*(.80+.24*s)+12*s*(1-u); f=[]
    for i in range(69):
        for j in range(240): k=(j+1)%240; f.append((i*240+j,i*240+k,(i+1)*240+k,(i+1)*240+j))
    m=ag("erciyes",np.stack([X,Y,Z],-1).reshape(-1,3).tolist(),f)
    kar=ss(95,150,Z+fbm(X/40,Y/40,4)*55)[...,None]; r=C("#85788f")*(1-kar)+C("#fff3ea")*kar
    a=m.color_attributes.new("renk","FLOAT_COLOR","POINT"); a.data.foreach_set("color",np.concatenate([r,np.ones((*Z.shape,1))],-1).astype(np.float32).ravel())
    m.materials.append(malzeme("erc",oznitelik=True,sis=(300,1500,.72))); koy(m,(-78,980,4))
erciyes()
# --- peribacaları
sapka=[malzeme(f"sapka{i}",lin(h),kabart=(2.2,.6,.2),cesit=.4) for i,h in enumerate(("#6d5650","#7d6459","#594b4b"))]
tufm=malzeme("tufm",oznitelik=True,kabart=(1.5,.45,.18),cesit=.18)
def baca(t,sapkali=True):
    """Yüksekliği 10 birim. Alttan genişleyen gövde, üstünde koyu kaya."""
    r=random.Random(t); n,K=40,46; q=r.uniform(1.9,2.9); us=r.uniform(.42,.62); v=[]; f=[]; s=t*17.7; egx,egy=r.uniform(-.5,.5),r.uniform(-.4,.4)
    for j in range(K):
        u=j/(K-1); z=u*10; w=q*((1-u)**r.choice((1.25,)) *.86+us*.5)+ (.16*math.sin(u*9+t) if u<.9 else 0); w*=1 if sapkali or u<.93 else math.sqrt(max(.04,1-((u-.93)/.07)**2))
        for i in range(n):
            a=i*2*math.pi/n; b=w*(1+.20*float(perlin(np.array([math.cos(a)*1.5+s]),np.array([math.sin(a)*1.5+u*1.4+s]))[0])+.07*float(perlin(np.array([math.cos(a)*4+s]),np.array([math.sin(a)*4+u*6]))[0]))
            v.append((math.cos(a)*b+egx*u*u,math.sin(a)*b+egy*u*u,z))
    for j in range(K-1):
        for i in range(n): k=(i+1)%n; f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    f.append(tuple((K-1)*n+i for i in range(n))); g=len(f); w=q*us*.5
    if sapkali:
        b=len(v); prof=((.7,-.22),(1.62,-.08),(1.92,.28),(1.80,.80),(1.38,1.22),(.70,1.48)); M=18
        for p,z in prof:
            for i in range(M): a=i*2*math.pi/M; e=w*p*r.uniform(.92,1.1)*(1+.13*math.sin(a*2+t)+.07*math.sin(a*5+t*3)); v.append((math.cos(a)*e+egx,math.sin(a)*e+egy,10+z*w*1.15+r.uniform(-.07,.07)))
        for j in range(len(prof)-1):
            for i in range(M): k=(i+1)%M; f.append((b+j*M+i,b+j*M+k,b+(j+1)*M+k,b+(j+1)*M+i))
        f.append(tuple(b+(len(prof)-1)*M+i for i in range(M))); f.append(tuple(b+i for i in reversed(range(M))))
    m=ag("baca",v,f,tufm); m.materials.append(sapka[t%3]); m.polygons.foreach_set("material_index",[0]*g+[1]*(len(f)-g))
    V=np.array(v); r_=tuf(V[:,0]*3+t*31,V[:,1]*3,V[:,2],V[:,2]*1.5+t)
    a=m.color_attributes.new("renk","FLOAT_COLOR","POINT"); a.data.foreach_set("color",np.concatenate([r_,np.ones((len(v),1))],-1).astype(np.float32).ravel()); return m
BACA=[baca(i) for i in range(7)]+[baca(i,False) for i in range(7,11)]
n=0
for _ in range(4200):
    y=14+R.power(1.1)*285; x=R.uniform(-170,170)*min(1,.45+y/170); d=float(vadi(x,y)); k=float(fbm(np.array([x/17+3]),np.array([y/17]),2)[0])
    if not 1<d<40 or k<.10+R.uniform(0,.12) or (abs(x-2)<20+y*.2 and y<14): continue
    b=R.uniform(.38,.95)*(1+y/420); koy(BACA[R.integers(0,11)],(x,y,float(yer(x,y))-.8*b),(R.uniform(-.05,.05),R.uniform(-.05,.05),R.uniform(0,6.28)),(b*R.uniform(.8,1.2),b*R.uniform(.8,1.2),b*R.uniform(.9,1.5))); n+=1
print("peribacası",n)
# Öndeki büyük üçlü: içinde oyulmuş odalar, pencerelerinde ışık
ic=malzeme("ic",lin("#4a2d20")); isi=malzeme("isi",lin("#ffcf87"),isik=(lin("#ffae4f"),16 if gece else 4));
def kutu(x,y,z,dx,dy,dz,m,don=0): return koy(ag("k",[(a*dx/2,b*dy/2,c*dz/2) for a in(-1,1) for b in(-1,1) for c in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False),(x,y,z),(0,0,don))
KX,KY=3,-43; KZ=float(yer(KX,KY))+2.6
ONDE=((26,3,1.45,1,.1),(33.5,8,1.15,3,2.0),(18.5,11,.95,2,4.0),(-27,11,1.1,5,1.0),(-35,7,1.4,0,3.0),(41,17,1.45,4,.5),(-20,22,.8,8,2.2))
dg=bpy.context.evaluated_depsgraph_get
def yapistir(x,y,z,g,h,m,derin=.25):
    """Kameradan bakınca peribacasının yüzüne oturan pencere ya da kapı."""
    o=Vector((KX,KY,z)); u=Vector((x,y,z))-o; u.normalize(); v,yer_,nor,_i,_n,_m=S.ray_cast(dg(),o,u)
    if not v: return
    a=math.atan2(nor.y,nor.x)+math.pi/2; kutu(*(yer_-nor*.10),g*1.25,.34,h*1.18,ic,a); kutu(*(yer_-nor*.05),g,.3,h,m,a)
for x,y,b,t,d in ONDE: koy(BACA[t],(x,y,float(yer(x,y))-.9),(0,0,d),(b*1.05,b*1.05,b*1.28))
bpy.context.view_layer.update()
for x,y,b,l in ((26,3,1.45,((-.7,6.4,isi),(.5,8.4,isi),(-.1,12.2,isi))),(33.5,8,1.15,((-.4,5.4,isi),(.2,9,isi))),(-35,7,1.4,((.5,6.2,isi),(-.2,9.6,isi),(.4,12.6,isi))),(18.5,11,.95,((0,5.2,isi),))):
    for dx,dz,m in l: z0=float(yer(x,y)); yapistir(x+dx*b,y,z0+dz*b*.62,.5,.8,m)
# --- ağaçlar: kavak ve meyve ağaçları vadi tabanında
govde=malzeme("govde",lin("#5b3d2b"))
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

def kavak(t,mal):
    import bmesh
    r=random.Random(t); bm=bmesh.new()
    for i in range(95):
        z=r.uniform(.9,9); w=.95*math.sin(min(1,(z-.4)/3.2)*1.57)*(1-(z/9.6)**3)+.1; a=r.random()*6.28; u=w*r.uniform(.45,1)
        y=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=r.uniform(.25,.45))["verts"]
        for x in y: x.co*=r.uniform(.8,1.2); x.co.z*=1.5; x.co+=Vector((math.cos(a)*u,math.sin(a)*u,z))
    g=len(bm.faces); k=bmesh.ops.create_cone(bm,segments=7,radius1=.17,radius2=.07,depth=4)["verts"]
    for x in k: x.co.z+=1.6
    m=bpy.data.meshes.new("kav"); bm.faces.ensure_lookup_table()
    for i,x in enumerate(bm.faces): x.material_index=int(i>=g); x.smooth=False
    bm.to_mesh(m); m.materials.append(mal); m.materials.append(govde); return m
KAV=[kavak(i,malzeme(f"kav{i}",lin(h),cesit=.4)) for i,h in enumerate(("#6f8a3c","#8b9a44","#567436"))]
YAP=[yaprakli(i,malzeme(f"yap{i}",lin(h),cesit=.45)) for i,h in enumerate(("#6f8b42","#8c9a48","#c99a47","#55733c"))]
m_=0
for _ in range(5200):
    y=-22+R.power(1.1)*230; x=R.uniform(-120,120); d=float(vadi(x,y)); k=float(fbm(np.array([x/13+60]),np.array([y/13]),2)[0])
    if d>4 or k<.03+R.uniform(0,.2) or (y<4 and abs(x-3)<9): continue
    kv=k>.24 and R.random()<.6; b=R.uniform(.55,1.05); koy(random.choice(KAV if kv else YAP),(x,y,float(yer(x,y))-.1),(0,0,R.uniform(0,6.28)),[b]*3); m_+=1
print("ağaç",m_)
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
# --- ön plan: kuru ot, çiçek, taş
c1,c2=malzeme("ci1",lin("#99a24c"),cesit=.5),malzeme("ci2",lin("#d2b768"),cesit=.4)
CIM=[cimen(1,c1),cimen(2,c2),cimen(3,c2)]; CIC=[cimen(4+i,c1,malzeme(f"cc{i}",lin(h))) for i,h in enumerate(("#fff1e2","#e5533d","#b48be0","#f3b33f"))]
X,Y=KX+R.uniform(-34,34,90000),-43+R.power(1.5,90000)*40; H=yer(X,Y); N=fbm(X/5,Y/5,3); D=vadi(X,Y)
for x,y,h,k,d in zip(X,Y,H,N,D):
    if (d>6 and y>-20) or R.random()>.62+k: continue
    koy(random.choice(CIC if (k>.10 and R.random()<.30) else CIM),(x,y,h-.02),(0,0,R.uniform(0,6.28)),[R.uniform(.7,1.3)]*3)
import bmesh
TAS=[]
for t in range(4):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
    for x in bm.verts: q=x.co*1.3+Vector((t*9,0,0)); x.co*=1+.45*float(perlin(np.array([q.x+q.z]),np.array([q.y-q.z*.6]))[0]); x.co.z*=.65
    m=bpy.data.meshes.new("tas"); bm.to_mesh(m); m.materials.append(malzeme(f"tas{t}",lin("#bb9c80"),cesit=.4,kabart=(5,.4,.1))); TAS.append(m)
for _ in range(420): x,y=KX+R.uniform(-45,45),R.uniform(-38,50); koy(random.choice(TAS),(x,y,float(yer(x,y))),(R.uniform(-.3,.3),0,R.uniform(0,6)),[abs(R.normal(.2,.25))+.08]*3)
# --- sıcak hava balonları
sep,ip=malzeme("sepet",lin("#7a4e2c"),kabart=(8,.5,.05)),malzeme("ip",lin("#3b3230")); alev=malzeme("alev",lin("#ffd9a0"),isik=(lin("#ffa640"),60 if gece else 22))
BM={}
def kumas(h):
    if h not in BM: BM[h]=malzeme("b"+h,lin(h),puruz=.55,sis=(90,640,.60),isik=(tuple(a*b for a,b in zip(lin(h),lin("#ffc37a"))),.5) if gece else (lin(h),.10))
    return BM[h]
def balon(x,y,z,b,renkler,desen):
    G,K=24,40; v,f,mi=[],[],[]; don=R.uniform(0,6.28)
    def yc(u): # alt ağızdan tepeye yarıçap
        a=(1-u)*math.pi; return math.sin(a)**.92*(1 if u>.45 else .74+.26*ss(0,.45,u)) if u>.0 else 0
    N=G*4
    for j in range(K+1):
        u=.10+.90*j/K; w=max(.02,float(yc(u))); h=-math.cos(u*math.pi)*1.08*(1 if u>.5 else 1.22)
        for i in range(N): a=i*2*math.pi/N; e=w*(1-.045*(abs(math.cos(i/4*math.pi))**3)); v.append((math.cos(a)*e,math.sin(a)*e,h))
    for j in range(K):
        for i in range(N):
            k=(i+1)%N; f.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i)); g=i//4
            if desen=="serit": c=g%len(renkler)
            elif desen=="kusak": c=(1 if 17<=j<=25 else 2 if j in(15,16,26,27) else 0)%len(renkler)
            elif desen=="zikzak": c=((j+(abs(i%8-4)))//5)%len(renkler)
            else: c=(g//2+j//6)%len(renkler)
            mi.append(c if j>1 else 0)
    m=ag("balon",v,f); [m.materials.append(kumas(h)) for h in renkler]; m.polygons.foreach_set("material_index",mi)
    o=koy(m,(x,y,z),(R.uniform(-.03,.03),R.uniform(-.03,.03),don),[b]*3); al=z-b*1.27
    s=kutu(x,y,al-b*.52,b*.30,b*.30,b*.20,sep); 
    for a in range(4):
        q=don+a*math.pi/2+.785; p0=Vector((x+math.cos(q)*b*.30,y+math.sin(q)*b*.30,al+b*.10)); p1=Vector((x+(.14 if a%3==0 else -.14)*b,y+(.14 if a<2 else -.14)*b,al-b*.42))
        q=.785+a*math.pi/2; p1=Vector((x+math.cos(q)*b*.19,y+math.sin(q)*b*.19,al-b*.42)); p0=Vector((x+math.cos(q)*b*.29,y+math.sin(q)*b*.29,al+b*.12)); dd=p1-p0
        ob=koy(ag("ip",[(math.cos(t)*.008*b,math.sin(t)*.008*b,zz) for zz in(0,1) for t in np.arange(5)*2*math.pi/5],[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)],ip),p0); ob.rotation_euler=dd.to_track_quat("Z","Y").to_euler(); ob.scale=(1,1,dd.length)
    kutu(x,y,al-b*.22,b*.05,b*.05,b*.15,alev)
BEY,TEAL,KIR,SAR,TUR,LAC,MOR,YES="#fff4e0","#1f7f70","#c93c2c","#f2b233","#e87a2f","#264b7c","#8a4f8e","#7fa23f"
for p in ((-9,38,33,7.4,(KIR,SAR,KIR,BEY),"serit"),(21,62,45,7.0,(TEAL,BEY,SAR),"kusak"),(-42,78,38,7.2,(SAR,TUR,BEY),"zikzak"),(6,112,31,7.0,(LAC,BEY),"serit"),(58,96,36,7.2,(TUR,BEY,KIR),"kusak"),
          (-78,140,52,7.0,(TEAL,BEY),"serit"),(-20,165,58,7.4,(MOR,BEY,SAR),"dama"),(40,175,66,7.2,(KIR,BEY),"zikzak"),(92,170,50,7.0,(YES,BEY),"serit"),(-60,215,40,7.0,(TUR,SAR),"dama"),
          (14,235,44,7.2,(TEAL,SAR),"serit"),(75,250,74,7.4,(LAC,SAR,BEY),"kusak"),(-112,240,76,7.2,(KIR,BEY),"serit"),(-32,300,84,7.4,(BEY,TUR),"serit"),(128,290,58,7.2,(MOR,BEY),"serit"),(36,330,56,7.4,(SAR,KIR),"dama"),(-150,330,58,7.2,(TEAL,BEY),"zikzak")): balon(*p)
# --- ışık ve gök
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; nn,l=w.node_tree.nodes,w.node_tree.links; nn.clear()
tc,sx,rp=nn.new("ShaderNodeTexCoord"),nn.new("ShaderNodeSeparateXYZ"),nn.new("ShaderNodeValToRGB"); l.new(tc.outputs["Generated"],sx.inputs[0]); l.new(sx.outputs["Z"],rp.inputs[0])
el=rp.color_ramp.elements; tn=((0,"#ffb37a"),(.09,"#ffc695"),(.20,"#f7c8b4"),(.36,"#a9c6dc"),(.62,"#5c9dc6"),(1,"#2f74a8")) if not gece else ((0,"#6b5a7c"),(.1,"#46507a"),(.3,"#22335c"),(.6,"#111f3e"),(1,"#09142b"))
while len(el)<len(tn): el.new(.5)
for e,(p,h) in zip(el,tn): e.position=p; e.color=(*lin(h),1)
bg,wo=nn.new("ShaderNodeBackground"),nn.new("ShaderNodeOutputWorld"); bg.inputs[1].default_value=.5 if gece else 1.0; 
mp,bt,br,bm_=nn.new("ShaderNodeMapping"),nn.new("ShaderNodeTexNoise"),nn.new("ShaderNodeMapRange"),nn.new("ShaderNodeMix"); mp.inputs["Scale"].default_value=(1.5,1.5,7.5); mp.inputs["Location"].default_value=(.35,0,.9)
bt.inputs["Scale"].default_value=2.1; bt.inputs["Detail"].default_value=9; bt.inputs["Roughness"].default_value=.56; bt.inputs["Distortion"].default_value=.35; br.interpolation_type="SMOOTHSTEP"; br.inputs[1].default_value,br.inputs[2].default_value,br.inputs[4].default_value=.53,.74,.75 if not gece else .25
bm_.data_type="RGBA"; bm_.inputs["B"].default_value=(*lin("#fff0e4" if not gece else "#7f93ad"),1)
l.new(tc.outputs["Generated"],mp.inputs[0]); l.new(mp.outputs[0],bt.inputs["Vector"]); l.new(bt.outputs[0],br.inputs[0]); l.new(br.outputs[0],bm_.inputs["Factor"]); l.new(rp.outputs[0],bm_.inputs["A"]); l.new(bm_.outputs["Result"],bg.inputs[0]); renk=bg
if gece:
    vo=nn.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=130; r2=nn.new("ShaderNodeMapRange"); r2.inputs[1].default_value,r2.inputs[2].default_value,r2.inputs[3].default_value,r2.inputs[4].default_value=.0,.055,2.2,0
    l.new(tc.outputs["Generated"],vo.inputs["Vector"]); l.new(vo.outputs["Distance"],r2.inputs[0]); e2=nn.new("ShaderNodeBackground"); l.new(r2.outputs[0],e2.inputs[1]); ad=nn.new("ShaderNodeAddShader"); l.new(bg.outputs[0],ad.inputs[0]); l.new(e2.outputs[0],ad.inputs[1]); renk=ad
l.new(renk.outputs[0],wo.inputs[0])
g=bpy.data.lights.new("gunes","SUN"); g.energy=1.1 if gece else 5.6; g.angle=.02; g.color=lin("#a9c8ff") if gece else lin("#ffce96"); o=bpy.data.objects.new("g",g); S.collection.objects.link(o); o.rotation_euler=Vector((.86,.30,-.33)).to_track_quat("-Z","Y").to_euler()
# --- kamera
k=bpy.data.cameras.new("k"); k.lens=29; k.clip_end=2600; o=bpy.data.objects.new("k",k); S.collection.objects.link(o); o.location=(KX,KY,KZ); o.rotation_euler=(Vector((2,60,23))-o.location).to_track_quat("-Z","Y").to_euler(); S.camera=o
S.render.engine="CYCLES"; c=S.cycles; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.sample_clamp_indirect=4
S.render.resolution_x=W; S.render.resolution_y=W*9//16; S.render.use_persistent_data=False; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.view_settings.exposure=1.15 if gece else .25
S.render.filepath=cikti; S.render.image_settings.file_format="PNG"; print("nesne",len(S.objects),"kamera",tuple(o.location),flush=True); t=time.time(); bpy.ops.render.render(write_still=True); print("süre",time.time()-t)
