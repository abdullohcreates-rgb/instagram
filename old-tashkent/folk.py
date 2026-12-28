"""Clothed people built on the CC0 MakeHuman base mesh (makehumancommunity/mpfb2, LICENSE.ASSETS.md)."""
import os,json,gzip
import numpy as np
from real import *
MH=os.environ.get('MAKEHUMAN',os.path.join(A,'makehuman'))
_b={}
def base():
    if _b: return _b
    V,F,G,g=[],[],{},None
    for l in open(f'{MH}/3dobjs/base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f '): G.setdefault(g,[]).append(tuple(int(x.split('/')[0])-1 for x in l.split()[1:]))
    r=json.load(open(f'{MH}/rigs/standard/rig.default.json'));r=r.get('bones',r);w=json.load(open(f'{MH}/rigs/standard/weights.default.json'))['weights']
    _b.update(V=np.array(V),G=G,rig=r,W=w);return _b
def target(n):
    d=np.zeros_like(base()['V'])
    for l in gzip.open(f'{MH}/targets/{n}.target.gz','rt'):
        q=l.split()
        if len(q)==4 and q[0]!='#': d[int(q[0])]=[float(x) for x in q[1:]]
    return d
def rotm(ax,deg): return np.array(Matrix.Rotation(math.radians(deg),3,Vector(ax)))
def body(old=0.0,thin=0.0,pose=None):
    """posed vertices in metres, z up, facing -y, feet on the ground"""
    B=base();V=B['V'].copy()
    V+= (1-old)*target('macrodetails/asian-male-young')+old*target('macrodetails/asian-male-old')
    V+= (1-old)*target('macrodetails/universal-male-young-averagemuscle-averageweight')+old*target('macrodetails/universal-male-old-averagemuscle-averageweight')
    V=np.stack([V[:,0],-V[:,2],V[:,1]],1)*.1
    def pt(d):
        s=d.get('strategy')
        if s=='CUBE': return V[sorted({i for f in B['G'][d['cube_name']] for i in f})].mean(0)
        if s=='VERTEX': return V[d['vertex_index']]
        return V[d['vertex_indices']].mean(0)
    M={};rig=B['rig'];pose=pose or {}
    def G(n):
        if n in M: return M[n]
        P=G(rig[n]['parent']) if rig[n].get('parent') else np.eye(4)
        L=np.eye(4)
        if n in pose:
            R=np.eye(3)
            for ax,d in pose[n]: R=rotm(ax,d)@R
            h=pt(rig[n]['head']);L[:3,:3]=R;L[:3,3]=h-R@h
        M[n]=P@L;return M[n]
    H=np.c_[V,np.ones(len(V))];O=np.zeros_like(V);S=np.zeros(len(V))
    for n,q in B['W'].items():
        if n not in rig or not q: continue
        i=np.array([a for a,_ in q],int);w=np.array([b for _,b in q]);O_=(H[i]@G(n).T)[:,:3];np.add.at(O,i,O_*w[:,None]);np.add.at(S,i,w)
    ok=S>1e-6;O[ok]/=S[ok][:,None];O[~ok]=V[~ok]
    ft=sorted({i for f in B['G']['body'] for i in f});O[:,2]-=O[ft,2].min();return O
def normals(V,F):
    N=np.zeros_like(V)
    for f in F:
        n=np.cross(V[f[1]]-V[f[0]],V[f[-1]]-V[f[0]])
        for i in f: N[i]+=n
    return N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
def sub(V,F):
    u=sorted({i for f in F for i in f});m={a:b for b,a in enumerate(u)};return V[u],[tuple(m[i] for i in f) for f in F]
def smooth(V,F,n,k=.5):
    E=np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]);E=np.r_[E,E[:,::-1]]
    for _ in range(n): 
        A_=np.zeros_like(V);c=np.zeros(len(V));np.add.at(A_,E[:,0],V[E[:,1]]);np.add.at(c,E[:,0],1);V=V*(1-k)+k*A_/np.maximum(c,1)[:,None]
    return V
L_,R_=('.L',1),('.R',-1)
def arms(out,fw,el,inn=20):
    """per side (left,right): arm drop, swing forward, elbow bend, forearm turned inwards"""
    d={}
    for i,(s,g) in enumerate((L_,R_)): d['upperarm01'+s]=[((0,1,0),g*out[i]),((1,0,0),-fw[i])];d['lowerarm01'+s]=[((1,0,0),-el[i]),((0,0,1),-g*inn*min(1,el[i]/40))]
    return d
def walk(ph,amp=23):
    s=math.sin(ph);d=arms((36,36),(-20*s,20*s),(16-10*s,16+10*s),12)
    for q,(sd,g) in zip((s,-s),(L_,R_)):
        c=math.cos(ph)*g;d['upperleg01'+sd]=[((1,0,0),-amp*q-4)];d['lowerleg01'+sd]=[((1,0,0),7+38*max(0,c)**1.5+6*max(0,-q))];d['foot'+sd]=[((1,0,0),-6*q)]
    d['spine03']=[((1,0,0),4)];return d
def legs(up,out,kn,turn=0): 
    d={}
    for s,g in(L_,R_): d['upperleg01'+s]=[((1,0,0),-up),((0,0,1),g*out)];d['lowerleg01'+s]=[((1,0,0),kn),((0,0,1),-g*turn)]
    return d
def cross(up,out,fold):
    d={}
    for s,g in(L_,R_): d['upperleg01'+s]=[((1,0,0),-up),((0,0,1),g*out)];d['lowerleg01'+s]=[((0,1,0),g*fold)]
    return d
POSES={
 'stand':{**arms((37,37),(4,0),(20,12)),'head':[((0,0,1),12)]},
 'talk':{**arms((36,38),(22,2),(70,18),35),'head':[((0,0,1),-22),((1,0,0),6)]},
 'hold':{**arms((38,38),(18,18),(82,82),52),'head':[((1,0,0),6)]},
 'sit':{**arms((36,36),(24,18),(50,56),40),**cross(80,50,112),'spine03':[((1,0,0),10)],'head':[((1,0,0),4),((0,0,1),14)]},
 'ride':{**arms((36,36),(28,28),(48,48),34),**legs(66,34,66),'spine03':[((1,0,0),6)]},
}
def folk(name,pose,robe,wrap,skin,shoe,shirt,sash,hair,old=.3,seed=0,hat='turban',beard=True,capm=None):
    """one mesh of a man in a long robe; returns the mesh"""
    R=random.Random(seed);B=base();P=body(old,pose=POSES[pose] if isinstance(pose,str) else pose);P0=body(old);parts=[]
    def add(V,F,mat,sm=True):
        m=mesh('q',[tuple(v) for v in V],F,mat,sm);parts.append((m,Matrix.Identity(4)))
    hb=np.array([P[sorted({i for f in B['G'][g] for i in f})].mean(0) for g in('joint-l-eye','joint-r-eye')]);eye=hb.mean(0);neck=P[sorted({i for f in B['G']['joint-neck'] for i in f})].mean(0) if 'joint-neck' in B['G'] else eye-np.array([0,0,.2])
    W=B['W'];lab=np.zeros(len(P))
    for n,q in W.items():
        if n.startswith(('head','neck','wrist','finger','metacarpal','jaw','eye','oris','levator','orbicularis','temporalis','risorius','special','tongue')):
            for i,w in q: lab[i]+=w
    ftw=np.zeros(len(P))
    for n,q in W.items():
        if n.startswith(('foot','toe','lowerleg02')):
            for i,w in q: ftw[i]+=w
    bf=B['G']['body'];V,F=sub(P,[f for f in bf if min(lab[i] for i in f)>.25]);add(V,F,skin)
    N=normals(P,bf);V,F=sub(P+N*.013,[f for f in bf if min(ftw[i] for i in f)>.4]);V=smooth(V,F,14);V=V+normals(V,F)*.009;   # soft leather boots
    V[:,2]=np.maximum(V[:,2],-.01);add(V,F,shoe)
    for g in('helper-l-eye','helper-r-eye'):
        V,F=sub(P,B['G'][g]);c=V.mean(0);d=(V-c)/np.linalg.norm(V-c,axis=1)[:,None]
        add(V,[f for f in F if d[list(f)].mean(0)[1]>-.90],shirt);iris=[f for f in F if d[list(f)].mean(0)[1]<=-.90]
        if iris: add(V,iris,shoe)
    # robe: tights helper blown up for torso and arms, skirt helper with folds below the sash
    tg=B['G']['helper-tights'];hip=neck[2]*.62;arm=np.zeros(len(P));fore=np.zeros(len(P));leg=np.zeros(len(P))
    for n,q in W.items():
        if n.startswith(('upperarm','lowerarm','wrist','finger','metacarpal','shoulder')):
            for i,w in q: arm[i]+=w
        if n.startswith(('lowerarm','wrist')):
            for i,w in q: fore[i]+=w
        if n.startswith(('upperleg','lowerleg','foot','toe')):
            for i,w in q: leg[i]+=w
        if n.startswith(('head','neck02','neck03')):
            for i,w in q: arm[i]-=5*w
    keep=[f for f in tg if min(arm[i] for i in f)>-.6 and max(leg[i] for i in f)<.75]
    def vn(f): c0=P0[list(f)].mean(0);h0=c0[2]-(P0[nk][:,2].mean()-.27);return h0>0 and c0[1]<.02 and abs(c0[0])<.012+.30*h0
    nk=sorted({i for f in B['G']['joint-neck'] for i in f});V,F=sub(P+normals(P,tg)*.007,[f for f in tg if P0[list(f)].mean(0)[2]>P0[nk][:,2].mean()-.34 and min(arm[i] for i in f)>-.9 and max(arm[i] for i in f)<.6]);add(V,F,shirt);keep=[f for f in keep if not vn(f)]
    V,F=sub(P,keep);V=smooth(V,F,3);a=np.array([fore[i] for i in sorted({i for f in keep for i in f})]);n=normals(V,F)
    fold=np.array([noise.noise(Vector((p[0]*9+seed,p[1]*9,p[2]*14)))+.6*noise.noise(Vector((p[0]*22,p[1]*22+seed,p[2]*30))) for p in V])
    V=V+n*(.020+.024*np.clip(a,0,1)+.013*fold)[:,None];add(V,F,robe)
    V,F=sub(P,B['G']['helper-skirt']);zt=V[:,2].max();V=smooth(V,F,2);c=np.array([V[:,0].mean(),V[:,1].mean()]);t=np.clip((zt-V[:,2])/(zt-.12),0,1);an=np.arctan2(V[:,1]-c[1],V[:,0]-c[0])
    fo=np.sin(an*9+seed+1.6*np.sin(an*2+seed))*.055*t+np.array([noise.noise(Vector((math.cos(q)*3+seed,math.sin(q)*3,z*3))) for q,z in zip(an,V[:,2])])*.10*t
    k=1.10+.02*t+fo;V[:,0]=c[0]+(V[:,0]-c[0])*k;V[:,1]=c[1]+(V[:,1]-c[1])*k;V[:,2]=np.maximum(V[:,2],.10+.03*np.sin(an*5));add(V,F,robe)
    # sash
    z0=neck[2]-.44;tv=[p for p in V if abs(p[2]-z0)<.05];q=P[[i for i in {i for f in tg for i in f} if abs(P[i][2]-z0)<.04 and arm[i]<.2 and leg[i]<.8]]
    if len(q)>4:
        cx,cy=q[:,0].mean(),(q[:,1].max()+q[:,1].min())/2;rx,ry=(q[:,0].max()-q[:,0].min())/2+.045,(q[:,1].max()-q[:,1].min())/2+.045;v,f=[],[]
        lathe(v,f,[(1.0,-.055),(1.05,-.047),(1.02,-.032),(1.065,-.020),(1.03,-.004),(1.07,.010),(1.03,.026),(1.05,.038),(1.0,.05)],cx,cy,z0,40,rx,ry);add(np.array(v),f[:-1],sash)
        v,f=[],[];box(v,f,cx+.06,cy-ry*1.05-.02,z0-.30,cx+.11,cy-ry*1.05,z0+.02,.004);add(np.array(v),f,sash)
    hd=P[[i for i,w in W['head'] if w>.6]];top=hd[:,2].max();fb=(hd[:,1].min(),hd[:,1].max());cx,cy=eye[0],(eye[1]+.095);hr=.083
    if hat=='turban':
        v,f=[],[]
        for k in range(5):     # overlapping rolls of wound cloth
            r0=hr+.028-.004*k;zc=eye[2]+.062+.022*k;tl=(R.uniform(-.22,.22),R.uniform(-.2,.2));m_=48;b_=len(v);rr=.027-.002*k
            for i in range(m_):
                an_=2*math.pi*i/m_
                for j in range(9):
                    t_=2*math.pi*j/9;rw=rr*(1+.16*noise.noise(Vector((an_*2.2+k*3,t_,seed))));q_=r0+rw*math.cos(t_);x_,y_=q_*math.cos(an_),q_*1.14*math.sin(an_);v.append((cx+x_,cy+y_,zc+rw*.9*math.sin(t_)+tl[0]*x_+tl[1]*y_+.004*math.sin(an_*11+k)))
            for i in range(m_):
                for j in range(9): i2,j2=(i+1)%m_,(j+1)%9;f.append((b_+i*9+j,b_+i2*9+j,b_+i2*9+j2,b_+i*9+j2))
        add(np.array(v),f,wrap)
    v,f=[],[]
    if hat=='turban': lathe(v,f,[(1.03,.045),(1.04,.075),(.98,.12),(.72,.15),(.1,.162)],cx,cy,eye[2],28,hr+.004,(hr+.004)*1.16);add(np.array(v),f,capm or wrap)
    else:     # doppi: a low stiff cap fitted to the head, a white almond on each side
        u=hd[hd[:,2]>eye[2]+.055];cx,cy=(u[:,0].max()+u[:,0].min())/2,(u[:,1].max()+u[:,1].min())/2;rx,ry=(u[:,0].max()-u[:,0].min())/2+.007,(u[:,1].max()-u[:,1].min())/2+.007;zt=top-eye[2]+.012;z1=.058
        pr=[(1.0,z1),(1.03,z1+.004),(1.02,z1+.012),(1.0,zt-.030),(.95,zt-.013),(.80,zt-.003),(.45,zt+.004),(.05,zt+.006)];lathe(v,f,pr,cx,cy,eye[2],40,rx,ry);add(np.array(v),f,capm or wrap)
        v,f=[],[];hz=(zt-.030-z1)/2
        for k in range(8):
            b_=len(v);n_=12
            for q_ in range(n_):
                g_=2*math.pi*q_/n_;big=k%2==0;du=(.20 if big else .10)*math.cos(g_)*(1-.5*max(0,math.sin(g_)));dz=(.62 if big else .34)*hz*math.sin(g_);a_=math.pi/4*k+du;v.append((cx+rx*1.035*math.cos(a_),cy+ry*1.035*math.sin(a_),eye[2]+z1+.008+hz+dz))
            f.append(tuple(range(b_,b_+n_)))
        add(np.array(v),f,wrap,False)
    if hat=='turban' and R.random()<.6:   # loose end down the back
        v,f=[],[];box(v,f,cx-.03,cy+.105,eye[2]-.20,cx+.035,cy+.118,eye[2]+.07,.0);add(np.array(v),f,wrap)
    # hair, beard and brows as thin strands rooted on the face
    v,f=[],[];mo=eye[2]-.068
    fc=[fa for fa in bf if min(lab[i] for i in fa)>.9];C=np.array([P0[list(fa)].mean(0) for fa in fc]);n=N;eye0=np.array([P0[sorted({i for f in B['G'][g] for i in f})].mean(0) for g in('joint-l-eye','joint-r-eye')]).mean(0);mo=eye0[2]-.068
    def strands(sel,cnt,L,down,w=.0011):
        if not len(sel): return
        for _ in range(cnt):
            fa=fc[sel[R.randrange(len(sel))]];a_,b_,c_=[P[i] for i in R.sample(list(fa),3)];s,t=R.random(),R.random()
            if s+t>1: s,t=1-s,1-t
            p=a_+(b_-a_)*s+(c_-a_)*t;d=N[fa[0]]*.55+np.array([R.gauss(0,.22),R.gauss(0,.12),-down]);d/=np.linalg.norm(d);l=L*R.uniform(.5,1.1);sd=np.cross(d,[R.gauss(0,1),R.gauss(0,1),R.gauss(0,1)]);sd=sd/np.linalg.norm(sd)*w;i=len(v)
            v.extend([tuple(p-sd),tuple(p+sd),tuple(p+d*l*.6+np.array([0,0,-.15*l])+sd*.7),tuple(p+d*l+np.array([0,0,-.35*l])),tuple(p+d*l*.6+np.array([0,0,-.15*l])-sd*.7)]);f.append((i,i+1,i+2,i+3,i+4))
    x,y,z=C[:,0]-eye0[0],C[:,1],C[:,2];eye_=eye;eye=eye0
    if beard:
        strands(np.where((z<mo-.012)&(z>mo-.075)&(y<eye[1]+.075)&(np.abs(x)<.075))[0],5200 if old>.5 else 3400,.075 if old>.5 else .035,1.0)
        strands(np.where((z<mo+.024)&(z>mo+.008)&(y<eye[1]+.015)&(np.abs(x)<.034))[0],900,.018,.9)
    strands(np.where((np.abs(z-eye[2]-.020)<.006)&(np.abs(np.abs(x)-.033)<.019)&(y<eye[1]+.02))[0],420,.009,.05,.0007)
    if v: add(np.array(v),f,hair,False)
    m=merged(name,parts);return m
def skinmat(D,c=(.40,.24,.155)):
    m=bpy.data.materials.new('skin');nt=NT(m);p=nt.n('ShaderNodeTexCoord').outputs['Object'];no=nt.n('ShaderNodeTexNoise',{'Vector':p,'Scale':30.0,'Detail':5.0}).outputs[0];n2=nt.n('ShaderNodeTexNoise',{'Vector':p,'Scale':420.0,'Detail':2.0}).outputs[0]
    col=ramp(nt,no,[(.3,tuple(x*.72 for x in c)),(.55,c),(.75,(c[0]*1.15,c[1]*1.0,c[2]*.95))])
    s=nt.n('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':.48,'Normal':nt.n('ShaderNodeBump',{'Strength':.25,'Distance':.001,'Height':n2}).outputs[0],'Subsurface Weight':.12,'Subsurface Radius':(.02,.008,.004)}).outputs[0];finish(nt,s,D,flat=c);return m
SP=[('stand',(.17,.21,.34),((.42,.36,.24),5.0),.7,'turban'),('talk',(.33,.09,.07),((.55,.42,.20),6.0),.2,'turban'),('hold',(.24,.17,.10),None,.3,'cap'),('talk',(.12,.24,.19),((.50,.44,.30),7.0),.85,'turban'),('stand',(.42,.36,.26),None,.1,'cap'),('hold',(.30,.27,.24),((.12,.14,.22),6.0),.6,'turban'),('stand',(.44,.34,.12),((.36,.08,.06),5.5),.4,'turban'),('stand',(.20,.12,.20),((.46,.40,.32),8.0),.9,'turban')]
CYC=6
_w={}
def crowd(D,pose=None,who=range(8)):
    """different men; pose None = everyone's own pose"""
    if not _w: _w.update(sk=[skinmat(D),skinmat(D,(.33,.19,.12))],wh=cloth('turban',(.74,.70,.62),D,.2),sh=plain('shoe',(.05,.03,.02),.5,D),st=cloth('shirt',(.62,.58,.50),D,.2),bk=plain('hair',(.035,.028,.024),.6,D,.2),gr=plain('grey_hair',(.50,.48,.45),.7,D,.3),cp=cloth('doppi',(.05,.05,.06),D,.05),robe=[cloth(f'robe{i}',q[1],D,.3,q[2]) for i,q in enumerate(SP)],sash=[cloth(f'sash{i}',c,D,.15) for i,c in enumerate([(.45,.08,.05),(.50,.46,.38),(.10,.14,.25)])])
    w=_w;out=[]
    for i in who: p,c,s,o,h=SP[i];out.append(folk(f'man{i}',pose or p,w['robe'][i],w['wh'],w['sk'][i%2],w['sh'],w['st'],w['sash'][i%3],w['gr'] if o>.65 else w['bk'],o,i*7+1,h,i!=4,w['cp']))
    return out
def people_set(D,walkers=range(8),seated=range(5),riders=(1,3)):
    """standing men, seated men, riders, and a walk cycle for each walker"""
    men=crowd(D);cyc={}
    for i in walkers: cyc[i]=[crowd(D,walk(2*math.pi*k/CYC),[i])[0] for k in range(CYC)]
    return men,crowd(D,POSES['sit'],seated),crowd(D,POSES['ride'],riders),cyc
MOV=[]
def stroll(cyc,i,x,y,dx,dy,speed=1.0,ph=0,s=1):
    """a walking man; dx,dy is his heading"""
    m=cyc[i][0].copy();o=obj('walk',m,(x,y,0),math.atan2(dx,-dy),(s,s,s));C=[]
    for q in cyc[i]: a=np.empty(len(q.vertices)*3,'f');q.vertices.foreach_get('co',a);C.append(a)
    l=math.hypot(dx,dy);MOV.append(dict(o=o,C=C,p=(x,y),d=(dx/l*speed,dy/l*speed),w=speed/1.25/s,ph=ph));return o
def coords(q,t):
    """local vertices and place of a walker at time t"""
    u=(q['ph']+q['w']*t)*CYC;k=int(math.floor(u));f=u-k;return (1-f)*q['C'][k%CYC]+f*q['C'][(k+1)%CYC],(q['p'][0]+q['d'][0]*t,q['p'][1]+q['d'][1]*t,q.get('z',0))
def tick_folk(t):
    for q in MOV: a,l=coords(q,t);q['o'].data.vertices.foreach_set('co',a);q['o'].data.update();q['o'].location=l
