import bpy,math,random
from mathutils import Vector,Matrix,noise
HAZE=(0.66,0.55,0.42)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def link(o): bpy.context.scene.collection.objects.link(o);return o
def mesh(name,v,f,mat=None,smooth=False):
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
    if mat: m.materials.append(mat)
    if smooth: m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    return m
def obj(name,m,loc=(0,0,0),rot=0,scale=(1,1,1)):
    o=bpy.data.objects.new(name,m);o.location=loc;o.rotation_euler=(0,0,rot);o.scale=scale;return link(o)
# ---------- materials ----------
class NT:
    def __init__(s,m):
        m.use_nodes=True;s.t=m.node_tree;s.t.nodes.clear()
    def n(s,k,inp=None,**kw):
        x=s.t.nodes.new(k)
        for a,b in kw.items(): setattr(x,a,b)
        for a,b in (inp or {}).items(): s.set(x,a,b)
        return x
    def set(s,x,a,b):
        if isinstance(b,bpy.types.NodeSocket): s.t.links.new(b,x.inputs[a])
        else: x.inputs[a].default_value=b
def ramp(nt,fac,stops):
    r=nt.n('ShaderNodeValToRGB',{'Fac':fac});e=r.color_ramp.elements
    while len(e)<len(stops): e.new(0.5)
    for x,(p,c) in zip(e,stops): x.position=p;x.color=(*c,1)
    return r.outputs[0]
def finish(nt,surf,D,cap=.9,flat=(.40,.29,.18)):
    cd=nt.n('ShaderNodeCameraData')
    a=nt.n('ShaderNodeMath',{0:cd.outputs['View Distance'],1:-1/D},operation='MULTIPLY')
    b=nt.n('ShaderNodeMath',{0:a.outputs[0]},operation='EXPONENT')
    c=nt.n('ShaderNodeMath',{0:1.0,1:b.outputs[0]},operation='SUBTRACT')
    lp=nt.n('ShaderNodeLightPath')
    d=nt.n('ShaderNodeMath',{0:c.outputs[0],1:cap},operation='MULTIPLY')
    em=nt.n('ShaderNodeEmission',{'Color':(*HAZE,1),'Strength':1.0})
    mx=nt.n('ShaderNodeMixShader',{0:d.outputs[0],1:surf,2:em.outputs[0]})
    lo=nt.n('ShaderNodeBsdfDiffuse',{'Color':(*flat,1)})
    mx=nt.n('ShaderNodeMixShader',{0:lp.outputs['Is Camera Ray'],1:lo.outputs[0],2:mx.outputs[0]})
    nt.n('ShaderNodeOutputMaterial',{0:mx.outputs[0]})
def earth(name,c1,c2,scale=1.0,bump=.5,D=400,straw=True,rand=0.0):
    m=bpy.data.materials.new(name);nt=NT(m)
    p=nt.n('ShaderNodeNewGeometry').outputs['Position']
    big=nt.n('ShaderNodeTexNoise',{'Vector':p,'Scale':.55*scale,'Detail':4.0,'Roughness':.65})
    fine=nt.n('ShaderNodeTexNoise',{'Vector':p,'Scale':9*scale,'Detail':3.0,'Roughness':.7})
    col=ramp(nt,big.outputs[0],[(.3,c1),(.5,tuple((a+b)/2 for a,b in zip(c1,c2))),(.72,c2)])
    g=nt.n('ShaderNodeMix',{'Factor':.45,'A':col,'B':ramp(nt,fine.outputs[0],[(.3,(.35,.33,.3)),(.65,(1,1,1))])},data_type='RGBA',blend_type='MULTIPLY') if False else None
    mul=nt.n('ShaderNodeMixRGB',{0:.55,1:col,2:ramp(nt,fine.outputs[0],[(.3,(.45,.42,.38)),(.62,(1,1,1))])},blend_type='MULTIPLY')
    c=mul.outputs[0]
    # vertical rain streaks
    if straw:
        mp=nt.n('ShaderNodeMapping',{'Vector':p,'Scale':(3.2,3.2,.22)})
        st=nt.n('ShaderNodeTexNoise',{'Vector':mp.outputs[0],'Scale':1.2,'Detail':4.0})
        c=nt.n('ShaderNodeMixRGB',{0:.45,1:c,2:ramp(nt,st.outputs[0],[(.36,(.42,.36,.3)),(.55,(1,1,1))])},blend_type='MULTIPLY').outputs[0]
    if rand:
        oi=nt.n('ShaderNodeObjectInfo')
        c=nt.n('ShaderNodeHueSaturation',{'Value':nt.n('ShaderNodeMath',{0:oi.outputs['Random'],1:rand,2:1-rand/2},operation='MULTIPLY_ADD').outputs[0],'Color':c}).outputs[0]
    vo=nt.n('ShaderNodeTexVoronoi',{'Vector':p,'Scale':1.7*scale},feature='DISTANCE_TO_EDGE')
    cr=ramp(nt,vo.outputs[0],[(0,(0,0,0)),(.02,(1,1,1))])
    h=nt.n('ShaderNodeMath',{0:fine.outputs[0],1:nt.n('ShaderNodeMath',{0:cr,1:.05},operation='MULTIPLY').outputs[0]},operation='ADD')
    b=nt.n('ShaderNodeBump',{'Strength':bump,'Distance':.06,'Height':h.outputs[0]})
    s=nt.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.95,'Normal':b.outputs[0]});s.inputs['Specular IOR Level'].default_value=.1
    finish(nt,s.outputs[0],D);return m
def brick(name,D=400):
    m=bpy.data.materials.new(name);nt=NT(m);tc=nt.n('ShaderNodeTexCoord').outputs['Object']
    mp=nt.n('ShaderNodeMapping',{'Vector':tc,'Rotation':(math.pi/2,0,0)})
    br=nt.n('ShaderNodeTexBrick',{'Vector':mp.outputs[0],'Color1':(.50,.34,.20,1),'Color2':(.40,.26,.15,1),'Mortar':(.52,.42,.31,1),'Scale':1.0,'Mortar Size':.018,'Brick Width':.30,'Row Height':.09})
    no=nt.n('ShaderNodeTexNoise',{'Vector':tc,'Scale':.5,'Detail':5.0,'Roughness':.7})
    c=nt.n('ShaderNodeMixRGB',{0:.7,1:br.outputs[0],2:ramp(nt,no.outputs[0],[(.32,(.5,.44,.38)),(.6,(1,.98,.94))])},blend_type='MULTIPLY')
    b=nt.n('ShaderNodeBump',{'Strength':.5,'Distance':.02,'Height':no.outputs[0]})
    s=nt.n('ShaderNodeBsdfPrincipled',{'Base Color':c.outputs[0],'Roughness':.9,'Normal':b.outputs[0]})
    finish(nt,s.outputs[0],D);return m
def tile(name,D=400):
    m=bpy.data.materials.new(name);nt=NT(m);tc=nt.n('ShaderNodeTexCoord').outputs['Object']
    mp=nt.n('ShaderNodeMapping',{'Vector':tc,'Rotation':(math.pi/2,0,math.pi/4)})
    ck=nt.n('ShaderNodeTexChecker',{'Vector':mp.outputs[0],'Color1':(.05,.14,.27,1),'Color2':(.10,.33,.35,1),'Scale':5.5})
    vo=nt.n('ShaderNodeTexVoronoi',{'Vector':tc,'Scale':5.0});no=nt.n('ShaderNodeTexNoise',{'Vector':tc,'Scale':1.1,'Detail':4.0})
    c=nt.n('ShaderNodeMixRGB',{0:ramp(nt,vo.outputs[0],[(.10,(1,1,1)),(.16,(0,0,0))]),1:ck.outputs[0],2:(.75,.72,.62,1)})
    c=nt.n('ShaderNodeMixRGB',{0:ramp(nt,no.outputs[0],[(.42,(0,0,0)),(.50,(1,1,1))]),1:c.outputs[0],2:(.47,.34,.22,1)})
    s=nt.n('ShaderNodeBsdfPrincipled',{'Base Color':c.outputs[0],'Roughness':.4});finish(nt,s.outputs[0],D);return m
def plain(name,c,rough=.85,D=400,var=.35,scale=6,trans=0,rand=0):
    m=bpy.data.materials.new(name);nt=NT(m);tc=nt.n('ShaderNodeTexCoord').outputs['Object']
    no=nt.n('ShaderNodeTexNoise',{'Vector':tc,'Scale':scale,'Detail':3.0})
    k=1-var;col=ramp(nt,no.outputs[0],[(.3,tuple(x*k for x in c)),(.7,c)])
    if rand:
        oi=nt.n('ShaderNodeObjectInfo');col=nt.n('ShaderNodeHueSaturation',{'Value':nt.n('ShaderNodeMath',{0:oi.outputs['Random'],1:rand,2:1-rand/2},operation='MULTIPLY_ADD').outputs[0],'Color':col}).outputs[0]
    s=nt.n('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':rough}).outputs[0]
    if trans:
        t=nt.n('ShaderNodeBsdfTranslucent',{'Color':col});s=nt.n('ShaderNodeMixShader',{0:trans,1:s,2:t.outputs[0]}).outputs[0]
    finish(nt,s,D,flat=tuple(x*.8 for x in c));return m
def water(D=400):
    m=bpy.data.materials.new('water');nt=NT(m);p=nt.n('ShaderNodeNewGeometry').outputs['Position']
    no=nt.n('ShaderNodeTexNoise',{'Vector':p,'Scale':3.0,'Detail':3.0},noise_dimensions='4D');m['w']=no.name
    b=nt.n('ShaderNodeBump',{'Strength':.12,'Distance':.05,'Height':no.outputs[0]})
    s=nt.n('ShaderNodeBsdfPrincipled',{'Base Color':(.10,.10,.06,1),'Roughness':.06,'Normal':b.outputs[0]});finish(nt,s.outputs[0],D);return m
SMOKES=[]
def smoke(loc,w,h,dens=.5,col=(.62,.66,.72),seed=0):
    m=bpy.data.materials.new('smoke');nt=NT(m);uv=nt.n('ShaderNodeTexCoord').outputs['Generated']
    mp=nt.n('ShaderNodeMapping',{'Vector':uv,'Scale':(2.2,1,2.6*h/w*.6)})
    no=nt.n('ShaderNodeTexNoise',{'Vector':mp.outputs[0],'Scale':1.6,'Detail':4.0,'Roughness':.6,'Distortion':.5,'W':seed*3.1},noise_dimensions='4D')
    sx=nt.n('ShaderNodeSeparateXYZ',{0:uv})
    # width grows with height
    cx=nt.n('ShaderNodeMath',{0:nt.n('ShaderNodeMath',{0:sx.outputs[0],1:.5},operation='SUBTRACT').outputs[0]},operation='ABSOLUTE')
    wd=nt.n('ShaderNodeMath',{0:sx.outputs[2],1:.36,2:.07},operation='MULTIPLY_ADD')
    q=nt.n('ShaderNodeMath',{0:cx.outputs[0],1:wd.outputs[0]},operation='DIVIDE')
    ed=nt.n('ShaderNodeMapRange',{0:q.outputs[0],1:0.0,2:1.0,3:1.0,4:0.0},interpolation_type='SMOOTHSTEP')
    top=nt.n('ShaderNodeMapRange',{0:sx.outputs[2],1:.25,2:1.0,3:1.0,4:0.0},interpolation_type='SMOOTHSTEP')
    nn=nt.n('ShaderNodeMapRange',{0:no.outputs[0],1:.36,2:.72,3:0.0,4:1.0},interpolation_type='SMOOTHSTEP')
    a=nt.n('ShaderNodeMath',{0:ed.outputs[0],1:top.outputs[0]},operation='MULTIPLY')
    a=nt.n('ShaderNodeMath',{0:a.outputs[0],1:nn.outputs[0]},operation='MULTIPLY')
    a=nt.n('ShaderNodeMath',{0:a.outputs[0],1:dens},operation='MULTIPLY')
    tr=nt.n('ShaderNodeBsdfTransparent');em=nt.n('ShaderNodeEmission',{'Color':(*col,1),'Strength':.95})
    lp=nt.n('ShaderNodeLightPath');a=nt.n('ShaderNodeMath',{0:a.outputs[0],1:lp.outputs['Is Camera Ray']},operation='MULTIPLY')
    mx=nt.n('ShaderNodeMixShader',{0:a.outputs[0],1:tr.outputs[0],2:em.outputs[0]});nt.n('ShaderNodeOutputMaterial',{0:mx.outputs[0]})
    o=obj('smoke',mesh('smoke',[(-w/2,0,0),(w/2,0,0),(w/2,0.001,h),(-w/2,0.001,h)],[(0,1,2,3)],m),loc)
    o.visible_shadow=False;SMOKES.append((o,mp,no,seed));return o
def tick_smoke(t,cam):
    for o,mp,no,s in SMOKES:
        d=cam.location-o.location;o.rotation_euler=(0,0,math.atan2(d.y,d.x)+math.pi/2)
        mp.inputs['Location'].default_value=(0,0,-.16*t+s);no.inputs['W'].default_value=s*3.1+.10*t
# ---------- geometry ----------
def box(v,f,x0,y0,z0,x1,y1,z1,taper=0):
    i=len(v);t=taper
    v+=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0+t,y0+t,z1),(x1-t,y0+t,z1),(x1-t,y1-t,z1),(x0+t,y1-t,z1)]
    f+=[(i,i+3,i+2,i+1),(i+4,i+5,i+6,i+7),(i,i+1,i+5,i+4),(i+1,i+2,i+6,i+5),(i+2,i+3,i+7,i+6),(i+3,i,i+4,i+7)]
def boxobj(name,x0,y0,z0,x1,y1,z1,mat,taper=0):
    v,f=[],[];box(v,f,x0,y0,z0,x1,y1,z1,taper);return obj(name,mesh(name,v,f,mat))
def mudblock(name,cx,cy,sx,sy,h,mat,rot=0,seed=0,res=.35,wob=.10,taper=.12):
    """box of rammed earth with soft uneven surfaces"""
    nx,ny,nz=max(2,int(sx/res)),max(2,int(sy/res)),max(2,int(h/res));v=[];f=[];idx={}
    def P(i,j,k):
        key=(i,j,k)
        if key in idx: return idx[key]
        z=h*k/nz;t=taper*k/nz
        x=(sx/2-t)*(2*i/nx-1);y=(sy/2-t)*(2*j/ny-1)
        n=noise.noise_vector(Vector((x*.8+seed*7,y*.8+seed*3,z*.8)))+.45*noise.noise_vector(Vector((x*3+seed,y*3,z*3)))
        if k==nz: z+=wob*1.0*noise.noise(Vector((x*.7+seed*5,y*.7,seed)))
        idx[key]=len(v);v.append((x+n.x*wob,y+n.y*wob,max(-.2,z+(n.z*wob*.5 if k else -.2))));return idx[key]
    for k in range(nz):
        for i in range(nx):
            f.append((P(i,0,k),P(i+1,0,k),P(i+1,0,k+1),P(i,0,k+1)));f.append((P(i+1,ny,k),P(i,ny,k),P(i,ny,k+1),P(i+1,ny,k+1)))
        for j in range(ny):
            f.append((P(nx,j,k),P(nx,j+1,k),P(nx,j+1,k+1),P(nx,j,k+1)));f.append((P(0,j+1,k),P(0,j,k),P(0,j,k+1),P(0,j+1,k+1)))
    for i in range(nx):
        for j in range(ny): f.append((P(i,j,nz),P(i+1,j,nz),P(i+1,j+1,nz),P(i,j+1,nz)))
    return obj(name,mesh(name,v,f,mat,True),(cx,cy,0),rot)
def lathe(v,f,prof,cx=0,cy=0,cz=0,n=14,sx=1,sy=1,fold=0,nf=7):
    b=len(v)
    for r,z in prof:
        for a in range(n):
            t=2*math.pi*a/n;rr=r*(1+fold*math.sin(nf*t)*(1 if z<1.0 else .3));v.append((cx+rr*sx*math.cos(t),cy+rr*sy*math.sin(t),cz+z))
    for k in range(len(prof)-1):
        for a in range(n):
            c=(a+1)%n;f.append((b+k*n+a,b+k*n+c,b+(k+1)*n+c,b+(k+1)*n+a))
    f.append(tuple(b+(len(prof)-1)*n+a for a in range(n)))
def arch_pts(w,spring,rise,n=9,x=0,z=0):
    """pointed (four-centred) arch outline from bottom-left, clockwise"""
    L=[(x-w/2,z)]
    for i in range(n+1):
        t=i/n;px=-w/2*(1-t);pz=spring+rise*(math.sin(t*math.pi/2)**.85*.86+.14*t);L.append((x+px,z+pz))
    return L+[(2*x-a,b) for a,b in reversed(L[:-1])]
def panel(name,W,H,holes,depth,mat,loc,rot=0,x0=None):
    """flat facade slab in XZ with arched holes"""
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=depth/2
    def sp(pts):
        s=cu.splines.new('POLY');s.points.add(len(pts)-1);s.use_cyclic_u=True
        for p,q in zip(s.points,pts): p.co=(q[0],q[1],0,1)
    sp([(-W/2,0),(-W/2,H),(W/2,H),(W/2,0)])
    for h in holes: sp(h)
    o=link(bpy.data.objects.new(name,cu));dg=bpy.context.evaluated_depsgraph_get();m=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
    m.transform(Matrix.Rotation(math.pi/2,4,'X'));m.materials.clear();m.materials.append(mat)
    return obj(name,m,loc,rot)
def ring(name,outer,inner,depth,mat,loc):
    """thin band between two outlines in XZ"""
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=depth/2
    for pts in(outer,inner):
        p=cu.splines.new('POLY');p.points.add(len(pts)-1);p.use_cyclic_u=True
        for q,c in zip(p.points,pts): q.co=(c[0],c[1],0,1)
    o=link(bpy.data.objects.new(name,cu));dg=bpy.context.evaluated_depsgraph_get();m=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
    m.transform(Matrix.Rotation(math.pi/2,4,'X'));m.materials.clear();m.materials.append(mat);return obj(name,m,loc)
def rect(x,z,w,h): return [(x-w/2,z),(x-w/2,z+h),(x+w/2,z+h),(x+w/2,z)]
def kukeldash(cx,cy,rot,M,s=1.0):
    """Kukeldash after the Turkestan Album photograph (Part 1, pl. 12, no. 29):
    broad portal, two-storey wings of three bays, stub corner towers. faces -Y"""
    e=link(bpy.data.objects.new('kuk',None));P=[];B,T,D,Wd,Pl=M['brick'],M['tile'],M['dark'],M['wood'],M['plaster']
    W,H,aw,sp_,ri=21.5,19.6,10.4,9.4,7.0
    P.append(panel('portal',W,H,[arch_pts(aw,sp_,ri,14)],1.8,Pl,(0,-.9,0)))
    # niche: the arch outline revolved into a half dome
    v,f=[],[];pr=[(aw/2,0),(aw/2,sp_*.5)]+[(max(.02,abs(x)),z) for x,z in arch_pts(aw,sp_,ri,14)[1:16]];n=26
    for r,z in pr:
        for k in range(n+1): t=math.pi*k/n;v.append((r*math.cos(t),r*math.sin(t),z))
    for i in range(len(pr)-1):
        for k in range(n): q=i*(n+1)+k;f.append((q,q+n+1,q+n+2,q+1))
    P.append(obj('niche',mesh('niche',v,f,Pl,True)))
    P.append(panel('back',5.9,12.6,[arch_pts(3.0,3.1,1.6,8,0,.05),arch_pts(3.2,3.6,2.0,8,0,6.3)],.4,Pl,(0,4.2,0)));P.append(boxobj('bk',-2.9,4.42,0,2.9,4.5,12.3,D))
    v,f=[],[]
    for k in range(13): x=-1.5+k*.25;box(v,f,x-.03,4.0,6.3,x+.03,4.06,7.3)
    box(v,f,-1.6,3.97,7.3,1.6,4.09,7.4);P.append(obj('rail',mesh('rail',v,f,Wd)))
    P.append(ring('arch',arch_pts(aw+1.3,sp_+.1,ri+.55,14),arch_pts(aw+.25,sp_,ri+.12,14),.10,T,(0,-1.84,0)))
    for sg in(-1,1):   # blind panels and narrow glazed strips on the pylons
        x=sg*8.45;hs=[arch_pts(1.9,3.3,1.2,7,0,.9),rect(0,6.3,1.9,1.7),arch_pts(1.9,3.2,1.2,7,0,8.7),rect(0,13.9,1.9,1.9),rect(0,16.4,1.9,2.0)]
        P.append(panel('pyl',2.7,18.9,hs,.22,Pl,(x,-1.88,0)))
        for z,h in((6.3,1.7),(13.9,1.9),(16.4,2.0)): P.append(boxobj('t',x-.95,-1.86,z,x+.95,-1.79,z+h,T))
        for q in(6.75,10.15): P.append(boxobj('st',sg*q-.17,-1.89,.6,sg*q+.17,-1.78,18.9,T))
    P.append(boxobj('sideL',-W/2,0,0,-aw/2-.1,6,H-.3,B));P.append(boxobj('sideR',aw/2+.1,0,0,W/2,6,H-.3,B));P.append(boxobj('top',-W/2,0,16.7,W/2,2.6,H-.3,B))
    v,f=[],[];box(v,f,-W/2-.08,-1.95,H-.12,W/2+.08,.1,H+.25);P.append(obj('cop',mesh('cop',v,f,B)))
    for sg in(-1,1):
        c=sg*(W/2+6.6);ww=13.3;hs=[]
        for k in(-1,0,1): hs+= [arch_pts(3.0,3.0,1.7,9,k*4.2,.3),arch_pts(3.0,2.4,1.5,9,k*4.2,6.3)]
        P.append(panel('wing',ww,11.3,hs,.7,B,(c,.6,0)));P.append(boxobj('wb',c-ww/2,2.6,0,c+ww/2,8.5,11.0,Pl));P.append(boxobj('fl',c-ww/2,.9,5.7,c+ww/2,2.7,6.25,B));P.append(boxobj('rf',c-ww/2,.9,10.8,c+ww/2,2.7,11.2,B))
        for k in(-2,-1,0,1,2): 
            if k%2==0 or 1:
                xx=c+k*2.1
                if k%2: P.append(boxobj('pw',xx-.35,.9,0,xx+.35,2.7,11,B))
        v,f=[],[];
        for k in(-1,0,1):
            xx=c+k*4.2;P.append(boxobj('d1',xx-.6,2.5,.3,xx+.6,2.58,2.7,Wd));P.append(boxobj('d2',xx-.5,2.5,6.3,xx+.5,2.58,8.4,D))
            if (k!=0) or sg>0:
                for i in range(12): q=xx-1.45+i*.264;box(v,f,q-.03,.42,6.3,q+.03,.48,7.35)
                box(v,f,xx-1.5,.38,7.32,xx+1.5,.5,7.44);box(v,f,xx-1.5,.38,6.75,xx+1.5,.5,6.82)
        P.append(obj('bal',mesh('bal',v,f,Wd)))
        v,f=[],[];lathe(v,f,[(2.55,-.3),(2.4,3),(2.28,8),(2.22,11.5),(2.0,11.55),(1.95,11.2)],n=26);P.append(obj('tower',mesh('tower',v,f,B,True),(sg*(W/2+14.9),1.6,0)))
        P.append(boxobj('ct',*sorted((sg*(W/2+13),sg*(W/2+6))) [:1],8,0,sorted((sg*(W/2+13),sg*(W/2+6)))[1],48,8.6,B))
    P.append(boxobj('rear',-24,46,0,24,52,8.6,B))
    for p in P: p.parent=e
    e.location=(cx,cy,0);e.rotation_euler=(0,0,rot);e.scale=(s,s,s);return e
def domed(M,x,y,r=4.6,base=8.5,drum=3.6):
    """square brick mausoleum with drum and dome (as at Sheikhantaur and behind Kukeldash)"""
    boxobj('dq',x-r*1.25,y-r*1.25,0,x+r*1.25,y+r*1.25,base,M['brick']);v,f=[],[]
    lathe(v,f,[(r,0),(r,drum)]+[(r*1.02*math.cos(k*math.pi/20)**.9,drum+r*.98*math.sin(k*math.pi/20)) for k in range(1,10)]+[(.05,drum+r*1.05)],n=30)
    obj('dome',mesh('dome',v,f,M['brick'],True),(x,y,base))
def ayvan(M,x,y,rot,L=13,d=6,h=5.4,pl=1.0):
    """mosque portico: painted beam on slim wooden columns (Sheikhantaur mosque photograph)"""
    e=link(bpy.data.objects.new('ayv',None));P=[]
    P.append(mudblock('pl',0,d/2,L+1,d+1,pl,M['mud'],seed=71,res=.5,wob=.05,taper=.05));P.append(panel('wl',L,h-.2,[arch_pts(1.6,2.0,.9,7,k*L/4,.1) for k in(-1.4,0,1.4)],.5,M['lime'],(0,d,pl)));P.append(boxobj('wd',-L/2,d+.1,pl,L/2,d+.5,pl+h,M['wood']))
    P.append(boxobj('sL',-L/2-.5,0,0,-L/2,d+.5,pl+h,M['lime']));P.append(boxobj('sR',L/2,0,0,L/2+.5,d+.5,pl+h,M['lime']))
    v,f=[],[]
    for k in range(5):
        cx=-L/2+.7+k*(L-1.4)/4;lathe(v,f,[(.22,pl),(.22,pl+.35),(.13,pl+.5),(.17,pl+1.5),(.11,pl+h-.9),(.2,pl+h-.6)],cx,.35,0,10);box(v,f,cx-.8,.2,pl+h-.62,cx+.8,.5,pl+h-.4)
    for k in range(22): cx=-L/2+.3+k*(L-.6)/21;box(v,f,cx-.06,-.45,pl+h-.12,cx+.06,d,pl+h+.02)
    P.append(obj('cols',mesh('cols',v,f,M['wood'])));P.append(boxobj('bm',-L/2,.15,pl+h-.42,L/2,.55,pl+h-.12,M['paint']));P.append(mudblock('rf',0,d/2-.1,L+1.4,d+1.4,.42,M['mud2'],seed=72,res=.6,wob=.05,taper=.02))
    P[-1].location.z=pl+h+.02
    for p in P: p.parent=e
    e.location=(x,y,0);e.rotation_euler=(0,0,rot);return e
def mushroom(M,x,y,r=1.5,h=2.3,seed=0):
    """round reed awning on one pole ('mushroom-like awnings of woven reeds', Schuyler)"""
    R=random.Random(seed);v,f=[],[];n=56
    for k in range(n):
        a=2*math.pi*k/n;b=a+2*math.pi/n*1.25;q=r*R.uniform(.92,1.1);i=len(v)
        v+=[(0,0,h+.45),(q*math.cos(a),q*math.sin(a),h-.05+R.uniform(-.05,.05)),(q*math.cos(b),q*math.sin(b),h-.03+R.uniform(-.05,.05))];f.append((i,i+1,i+2))
    obj('mush',mesh('mush',v,f,M['reed']),(x,y,0),R.random()*6);v,f=[],[];lathe(v,f,[(.06,0),(.045,h+.5)],n=8);obj('mp',mesh('mp',v,f,M['wood']),(x,y,0))
def reeds(M,x,y,z,w,d,n,seed=0,ang=0.0,spread=.22,L=(1.6,3.4)):
    """layer of loose reed stalks laid over poles"""
    R=random.Random(seed);v,f=[],[]
    for _ in range(n):
        l=R.uniform(*L);a=ang+R.gauss(0,spread);px,py=R.uniform(-w/2,w/2),R.uniform(-d/2,d/2);dx,dy=math.cos(a)*l/2,math.sin(a)*l/2;t=R.uniform(.007,.015);nx,ny=-math.sin(a)*t,math.cos(a)*t;z0=z+R.uniform(0,.16);s1,s2=R.gauss(0,.05),R.gauss(0,.05);i=len(v)
        v+=[(px-dx-nx,py-dy-ny,z0+s1),(px-dx+nx,py-dy+ny,z0+s1),(px+dx+nx,py+dy+ny,z0+s2),(px+dx-nx,py+dy-ny,z0+s2),(px-dx,py-dy,z0+s1+t*1.7),(px+dx,py+dy,z0+s2+t*1.7)];f+=[(i,i+4,i+5,i+3),(i+1,i+2,i+5,i+4)]
    obj('reeds',mesh('reeds',v,f,M['reed']),(x,y,0))
def poles(M,x,y,z,w,n,seed=0,ang=0.0,L=(4,7),r=(.05,.09)):
    R=random.Random(seed);v,f=[],[]
    for k in range(n):
        l=R.uniform(*L);a=ang+R.gauss(0,.09);q=R.uniform(*r);c=Vector((R.uniform(-.6,.6),(k/(max(1,n-1))-.5)*w,z+R.uniform(0,.1)));u=Vector((math.cos(a),math.sin(a),R.gauss(0,.025)));s=u.cross(Vector((0,0,1))).normalized();t=s.cross(u);i=len(v)
        for e_ in(-l/2,l/2):
            for j in range(7): b=2*math.pi*j/7;v.append(tuple(c+u*e_+(s*math.cos(b)+t*math.sin(b))*q))
        f+=[(i+j,i+(j+1)%7,i+7+(j+1)%7,i+7+j) for j in range(7)]+[tuple(i+j for j in range(7)),tuple(i+13-j for j in range(7))]
    obj('poles',mesh('poles',v,f,M['wood2']),(x,y,0))
def leafmesh(name,mat,bark,kind='mulberry',seed=0,n=2600,big=1):
    R=random.Random(seed);v,f=[],[];
    if kind=='poplar': H=13;prof=[(.22,0),(.16,5),(.05,12)]
    else: H=6.5;prof=[(.30,0),(.22,1.6),(.2,2.4),(.06,4.5)]
    lathe(v,f,prof,n=8);nb=len(f);bl=[]
    if kind!='poplar':
        for i in range(9): a=R.random()*6.28;r=R.uniform(.8,2.0);bl.append((r*math.cos(a),r*math.sin(a),R.uniform(3.2,5.7),R.uniform(.9,1.5)))
    for i in range(n):
        while True:
            d=Vector([R.uniform(-1,1) for _ in range(3)])
            if .25<d.length<1: break
        d=d*(.75+.25*R.random())
        if kind=='poplar':
            z=R.random();rad=1.15*math.sin(math.pi*min(1,(z*.93+.05))**.75)+.08;rad*=.72+.55*noise.noise(Vector((z*9+seed*5,math.atan2(d.y,d.x)*1.3,seed)))+.15*R.random();p=Vector((d.x*rad,d.y*rad,1.3+z*12+R.uniform(-.3,.3)))
        else:
            b=R.choice(bl);p=Vector((b[0]+d.x*b[3],b[1]+d.y*b[3],b[2]+d.z*b[3]*.75))
        s=R.uniform(.07,.135)*big;u=Vector([R.gauss(0,1) for _ in range(3)]).normalized();w=u.orthogonal().normalized()
        i0=len(v);v+=[tuple(p-u*s),tuple(p+w*s*.55),tuple(p+u*s),tuple(p-w*s*.55)];f.append((i0,i0+1,i0+2,i0+3))
    m=mesh(name,v,f,bark);m.materials.append(mat);
    m.polygons.foreach_set('material_index',[0 if i<nb else 1 for i in range(len(f))]);m.update();return m
def person_mesh(name,robe,head,skin,woman=False,sit=False):
    v,f=[],[]
    if sit: pr=[(.50,0),(.48,.18),(.34,.40),(.27,.62),(.22,.82),(.10,.92)];hz=1.0
    elif woman: pr=[(.34,.02),(.31,.4),(.27,.9),(.27,1.2),(.23,1.36),(.165,1.45),(.16,1.6),(.12,1.7),(.02,1.74)];hz=None
    else: pr=[(.30,.10),(.27,.45),(.23,.9),(.215,1.0),(.25,1.25),(.225,1.40),(.09,1.49)];hz=1.6
    lathe(v,f,pr,n=28,sx=1.05,sy=.78,fold=.07,nf=7);a=len(f)
    if not woman:  # sleeves
        for s in(-1,1):
            b=len(v)
            for k,(x,y,z,r) in enumerate([(.22,0,pr[-2][1]-.02,.09),(.31,.05,pr[-2][1]-.28,.085),(.24,.22,pr[-2][1]-.44,.08)]):
                for q in range(8): t=q*math.pi/4;v.append((s*(x+r*math.cos(t)),y+r*math.sin(t),z))
            for k in range(2):
                for q in range(8): c=(q+1)%8;f.append((b+k*8+q,b+k*8+c,b+k*8+8+c,b+k*8+8+q))
        for s in(-1,1):
            if not sit: lathe(v,f,[(.05,0),(.055,.14)],cx=s*.1,cy=.03,n=8,sy=2)
    a=len(f);b2=a;m2=a
    if hz:
        lathe(v,f,[(.05,-.12),(.085,-.08),(.10,0),(.095,.06),(.05,.11)],cz=hz,cy=.01,n=14);b2=len(f)
        lathe(v,f,[(.105,.03),(.16,.055),(.17,.10),(.14,.15),(.07,.19),(.01,.2)],cz=hz,n=16,fold=.03)
    m=mesh(name,v,f,robe,True);m.materials.append(skin);m.materials.append(head)
    m.polygons.foreach_set('material_index',[0 if i<a else(1 if i<b2 else 2) for i in range(len(f))]);m.update();return m
def striped(name,c1,c2,D):
    m=bpy.data.materials.new(name);nt=NT(m);tc=nt.n('ShaderNodeTexCoord').outputs['Object'];w=nt.n('ShaderNodeTexWave',{'Vector':tc,'Scale':7.0,'Distortion':.6,'Detail':1.0})
    s=nt.n('ShaderNodeBsdfPrincipled',{'Base Color':ramp(nt,w.outputs[0],[(.42,c1),(.52,c2)]),'Roughness':.9});finish(nt,s.outputs[0],D,flat=c1);return m
def people_set(D):
    sk=plain('skin',(.42,.25,.16),.7,D);wh=plain('turban',(.78,.74,.66),.9,D,.25,14)
    cols=[(.30,.20,.12),(.13,.17,.25),(.34,.27,.18),(.26,.09,.07),(.16,.21,.14),(.45,.38,.28),(.22,.14,.15)]
    men=[person_mesh(f'm{i}',(striped(f'r{i}',c,tuple(min(1,x*1.9+.06) for x in c),D) if i%2 else plain(f'r{i}',c,.95,D,.45,9)),wh if i%6 else plain(f'h{i}',(.12,.08,.07),.9,D),sk) for i,c in enumerate(cols)]
    sit=[person_mesh(f's{i}',plain(f'q{i}',c,.95,D,.45,9),wh,sk,sit=True) for i,c in enumerate(cols[:5])]
    wom=[person_mesh(f'w{i}',plain(f'v{i}',c,.95,D,.4,9),wh,sk,woman=True) for i,c in enumerate([(.10,.12,.19),(.20,.21,.24)])]
    return men,sit,wom
WALK=[]
def walker(m,x,y,dx,dy,speed,ph=0,s=1):
    L=math.hypot(dx,dy);o=obj('walker',m,(x,y,0),math.atan2(dy,dx)-math.pi/2,(s,s,s));WALK.append((o,x,y,dx/L*speed,dy/L*speed,ph,o.rotation_euler.z));return o
def tick_walk(t):
    for o,x,y,vx,vy,ph,r in WALK:
        sp=math.hypot(vx,vy);q=ph+t*sp*4.3
        o.location=(x+vx*t,y+vy*t,.025*abs(math.sin(q)));o.rotation_euler=(-.05,.035*math.sin(q),r+.04*math.sin(q))
def donkey(M,x,y,rot,load=True):
    v,f=[],[]
    def ell(cx,cy,cz,rx,ry,rz,n=12):
        lathe(v,f,[(max(.02,math.sin(math.pi*k/8)),-math.cos(math.pi*k/8)*rz) for k in range(9)],cx,cy,cz,n,rx,ry)
    ell(0,0,.92,.24,.55,.26);ell(0,.62,1.18,.12,.2,.28);ell(0,.82,1.36,.10,.24,.11);ell(-.07,.68,1.58,.03,.03,.14);ell(.07,.68,1.58,.03,.03,.14)
    for a,b in((-.13,-.4),(.13,-.4),(-.13,.38),(.13,.38)): lathe(v,f,[(.05,0),(.045,.4),(.08,.85)],a,b,0,8)
    n=len(f)
    if load:
        R=random.Random(4)
        for i in range(150):
            a=R.uniform(-.62,.62);z=1.12+R.uniform(0,.42)-abs(a)*.35;y0=R.uniform(-.55,-.3);box(v,f,a,y0,z,a+.03,y0+R.uniform(.7,1.0),z+.03)
    m=mesh('donkey',v,f,M['grey'],True);m.materials.append(M['wood']);m.polygons.foreach_set('material_index',[0 if i<n else 1 for i in range(len(f))]);m.update()
    return m
def awning(M,x,y,w,d,h,rot=0,seed=0,cloth=None):
    R=random.Random(seed);n=12;v=[];f=[]
    for i in range(n+1):
        for j in range(n+1):
            a,b=i/n,j/n;sag=-.38*math.sin(math.pi*a)*math.sin(math.pi*b)-.12*math.sin(math.pi*a)
            v.append(((a-.5)*w,(b-.5)*d,h+sag-.35*b+.05*noise.noise(Vector((a*5+seed,b*5,0)))))
    for i in range(n):
        for j in range(n): q=i*(n+1)+j;f.append((q,q+n+1,q+n+2,q+1))
    o=obj('awn',mesh('awn',v,f,cloth or M['cloth'],True),(x,y,0),rot)
    v,f=[],[]
    for a in(-1,1):
        for b in(-1,1): lathe(v,f,[(.05,0),(.035,h+.25-(.35 if b>0 else 0))],a*w/2,b*d/2,0,7)
    obj('poles',mesh('poles',v,f,M['wood']),(x,y,0),rot);return o
def melons(M,x,y,w,d,z,n,seed=0,mat='melon'):
    R=random.Random(seed);v,f=[],[];q0=.5 if mat=='fruit' else 1;n=int(n*(3 if mat=='fruit' else 1))
    for i in range(n):
        r=R.uniform(.11,.17)*q0;lay=int(i/(n/3));k=1-.28*lay
        cx,cy=R.uniform(-w/2,w/2)*k,R.uniform(-d/2,d/2)*k
        lathe(v,f,[(max(.01,math.sin(math.pi*q/6)),-math.cos(math.pi*q/6)*r) for q in range(7)],cx,cy,z+r+lay*.19*q0,10,r,r*(1.35 if q0==1 else 1))
    return obj('melons',mesh('melons',v,f,M[mat],True),(x,y,0))
# ---------- world ----------
def world(sun_el=24,sun_az=60,sky_=.80,sun=3.4,cloud=.55):
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();nt=NT.__new__(NT);nt.t=t
    g=nt.n('ShaderNodeTexCoord').outputs['Generated'];z=nt.n('ShaderNodeSeparateXYZ',{0:g})
    sky=ramp(nt,z.outputs[2],[(0.0,(.70,.59,.45)),(.09,(.55,.58,.58)),(.28,(.24,.39,.60)),(.8,(.08,.19,.42))])
    # clouds projected on a plane
    zz=nt.n('ShaderNodeMath',{0:z.outputs[2],1:.12},operation='ADD')
    cx=nt.n('ShaderNodeMath',{0:z.outputs[0],1:zz.outputs[0]},operation='DIVIDE');cy=nt.n('ShaderNodeMath',{0:z.outputs[1],1:zz.outputs[0]},operation='DIVIDE')
    cv=nt.n('ShaderNodeCombineXYZ',{0:cx.outputs[0],1:cy.outputs[0]})
    no=nt.n('ShaderNodeTexNoise',{'Vector':cv.outputs[0],'Scale':.75,'Detail':6.0,'Roughness':.55,'Distortion':.25},noise_dimensions='4D')
    k=ramp(nt,no.outputs[0],[(cloud-.02,(0,0,0)),(cloud+.16,(1,1,1))])
    fade=nt.n('ShaderNodeMapRange',{0:z.outputs[2],1:.02,2:.16,3:0.0,4:.85})
    kk=nt.n('ShaderNodeMath',{0:k,1:fade.outputs[0]},operation='MULTIPLY')
    c=nt.n('ShaderNodeMixRGB',{0:kk.outputs[0],1:sky,2:(.98,.93,.86,1)})
    bg=nt.n('ShaderNodeBackground',{'Color':c.outputs[0],'Strength':1.0});lpw=nt.n('ShaderNodeLightPath');nt.set(bg,'Strength',nt.n('ShaderNodeMapRange',{0:lpw.outputs['Is Camera Ray'],1:0.0,2:1.0,3:sky_,4:.80}).outputs[0]);nt.n('ShaderNodeOutputWorld',{0:bg.outputs[0]})
    l=bpy.data.lights.new('sun','SUN');l.energy=sun;l.angle=math.radians(.8);l.color=(1.0,.80,.56);o=link(bpy.data.objects.new('sun',l))
    o.rotation_euler=(math.radians(90-sun_el),0,math.radians(sun_az));return no
def camera(lens=28):
    c=bpy.data.cameras.new('c');c.lens=lens;c.clip_end=4000;o=link(bpy.data.objects.new('c',c));bpy.context.scene.camera=o;return o
def aim(cam,loc,tgt):
    cam.location=loc;cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def setup(w,h,spp):
    s=bpy.context.scene;s.render.engine='CYCLES';s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    c=s.cycles;c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.05;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='FAST';c.denoising_quality='BALANCED'
    c.max_bounces=2;c.diffuse_bounces=1;c.glossy_bounces=1;c.use_light_tree=False;c.use_fast_gi=True;c.fast_gi_method='REPLACE';c.ao_bounces_render=1;bpy.context.scene.world and None;c.transparent_max_bounces=12;c.caustics_reflective=False;c.caustics_refractive=False
    s.render.use_persistent_data=True;s.view_settings.view_transform='AgX'
    try: s.view_settings.look='AgX - High Contrast'
    except Exception as e: print(e)
    s.view_settings.exposure=.25;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
def materials(D):
    return dict(mud=earth('mud',(.40,.28,.17),(.58,.43,.28),D=D),mud2=earth('mud2',(.33,.23,.14),(.50,.36,.23),1.3,D=D),
      ground=earth('ground',(.44,.33,.21),(.60,.47,.32),.8,.7,D=D,straw=False),brick=brick('brick',D),tile=tile('tile',D),
      plaster=earth('plaster',(.47,.36,.25),(.62,.50,.36),.6,.25,D=D),lime=earth('lime',(.55,.49,.40),(.70,.64,.54),.6,.2,D=D),paint=plain('paint',(.42,.22,.12),.7,D,.6,9),wood2=plain('wood2',(.33,.25,.17),.9,D,.45,8),
      dark=plain('dark',(.05,.035,.025),1,D),wood=plain('wood',(.20,.11,.06),.8,D,.5,12),grey=plain('grey',(.27,.23,.20),.9,D),
      cloth=plain('cloth',(.66,.57,.42),.95,D,.3,2.5,.35),cloth2=plain('cloth2',(.42,.27,.17),.95,D,.35,3,.3),reed=plain('reed',(.40,.31,.19),.95,D,.55,22),
      melon=plain('melon',(.72,.55,.16),.5,D,.4,5),wmelon=plain('wmelon',(.12,.22,.07),.45,D,.5,7),fruit=plain('fruit',(.38,.09,.05),.45,D,.5,9),copper=plain('copper',(.55,.26,.13),.35,D),
      leaf=plain('leaf',(.27,.35,.11),.7,D,.5,1.3,.4),leaf2=plain('leaf2',(.26,.31,.08),.7,D,.5,1.3,.4),bark=plain('bark',(.17,.12,.08),.95,D),water=water(D))
