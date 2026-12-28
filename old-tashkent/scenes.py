import sys,os,math,random,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from folk import *
import folk,lib
import numpy as np
which,W,H,spp,frames,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6]
FPS=24;R=random.Random(11);reset();setup(W,H,spp);D_=300
def ground(mat,size=600,amp=.05,y0=0,n=90,near=40):
    # dense near the camera, coarse further away
    g=[math.copysign(abs(q)**2.2,q)*size for q in np.linspace(-1,1,n*2+1)]
    v=[(x,y+y0,amp*noise.noise(Vector((x*.5,y*.5,0)))*2-.02) for x in g for y in g];N=len(g)
    f=[(i*N+j,(i+1)*N+j,(i+1)*N+j+1,i*N+j+1) for i in range(N-1) for j in range(N-1)]
    return obj('ground',mesh('ground',v,f,mat,True))
def stones(mat,x0,x1,y0,y1,n,r=(.015,.06)):
    v,f=[],[]
    for _ in range(n):
        q=R.uniform(*r);lathe(v,f,[(q*.8,0),(q,q*.4),(q*.5,q*.9)],R.uniform(x0,x1),R.uniform(y0,y1),-.01,6,1,R.uniform(.7,1.3))
    obj('stones',mesh('stones',v,f,mat,True))
def door(M,x,y,rot,w=1.15,h=2.1):
    v,f=[],[]
    for i in range(6): a=-w/2+i*w/6;box(v,f,a+.01,-.05,.12,a+w/6-.01,.02,h)
    for z in(.45,1.2,1.85): box(v,f,-w/2,-.09,z,w/2,-.04,z+.08)
    box(v,f,-w/2-.16,-.14,0,-w/2,.05,h+.14);box(v,f,w/2,-.14,0,w/2+.16,.05,h+.14);box(v,f,-w/2-.3,-.18,h,w/2+.3,.05,h+.2);box(v,f,-w/2-.2,-.3,0,w/2+.2,0,.13)
    obj('door',mesh('door',v,f,M['wood']),(x,y,0),rot);boxobj('dk',-w/2,-.02,0,w/2,.0,h,M['dark']).matrix_world=Matrix.Translation((x,y,0))@Matrix.Rotation(rot,4,'Z')
def beams(M,x,y0,y1,z,sgn,step=.9,L=.75):
    v,f=[],[];y=y0
    while y<y1:
        r=R.uniform(.05,.08);l=L*R.uniform(.6,1.15);n=len(v)
        for k in(0,1):
            for a in range(8): t=a*math.pi/4;v.append((x+sgn*(k*l-.3*(1-k)),y+r*math.cos(t),z+r*math.sin(t)-.03*k))
        f+= [(n+a,n+(a+1)%8,n+8+(a+1)%8,n+8+a) for a in range(8)]+[tuple(n+8+a for a in range(8))];y+=step*R.uniform(.7,1.4)
    obj('beams',mesh('beams',v,f,M['wood']))
def tree(m,x,y,s=1,lean=(0,0),sz=1): o=obj('tree',m,(x,y,0),R.random()*6.28,(s,s,s*sz));o.rotation_euler=(lean[0],lean[1],R.random()*6.28) if lean==(0,0) else (lean[0],lean[1],0);return o
def tufts(P,x0,x1,y0,y1,n,z=0,keep=lambda x,y:True,s=(.9,1.9)):
    for _ in range(n):
        x,y=R.uniform(x0,x1),R.uniform(y0,y1)
        if keep(x,y): q=R.uniform(*s);obj('tuft',R.choice(P['grass']),(x,y,z),R.random()*6.28,(q,q,q*R.uniform(.8,1.4)))
def strip(xf,hf,y0,y1,mat,seed,side,res=.35,thick=.8,wob=.09):
    """clay wall that follows a winding street"""
    ny=int((y1-y0)/res);nz=12;v=[];f=[]
    for i in range(ny+1):
        y=y0+(y1-y0)*i/ny;h=hf(y)
        for k in range(nz+1):
            z=h*k/nz;n=noise.noise_vector(Vector((y*.7+seed*9,z*.8,seed)))+.4*noise.noise_vector(Vector((y*3,z*3,seed)));v.append((xf(y)+side*(.03*z)+n.x*wob,y+n.y*wob*.4,z-.1+(n.z*wob if k==nz else 0)))
        v.append((xf(y)+side*thick,y,h-.05+.05*noise.noise(Vector((y,seed,1)))));v.append((xf(y)+side*(thick+.1),y,-.1))
    N=nz+3
    for i in range(ny):
        for k in range(N-1): q=i*N+k;f.append((q,q+1,q+N+1,q+N) if side<0 else (q,q+N,q+N+1,q+1))
    obj('strip',mesh('strip',v,f,mat,True))
ROT=.20   # yaw of Kukeldash that matches the photograph
if which=='street':
    # winding lane between high clay walls, darkened by overhanging trees; a mosque portico; a stream and low wooden bridge
    M=materials(300);world(56,-24,sky_=1.6,sun=5.6,rot=215);cam=camera(23);ground(M['ground'],500,.05);men,sit,ride,cyc=people_set(300,[0,1,3,5],range(5),(1,3));P=props()
    c=lambda y:2.6*math.sin((y+2)/13)-.4
    step=lambda a:(lambda y:a[0]+a[1]*(.5+.5*math.tanh(6*math.sin(y/a[2]+a[3]))))
    strip(lambda y:c(y)-2.35,step((2.2,.7,5.5,.6)),-6,9.2,M['mud'],1,-1);strip(lambda y:c(y)-2.4,step((2.6,1.2,6.0,2)),25.6,75,M['mud'],2,-1,.6)
    strip(lambda y:c(y)+2.45,step((2.4,1.2,6.3,1.9)),-6,75,M['mud2'],3,1,.4)
    ayvan(M,c(17.5)-3.4,17.4,math.pi/2+.03,14,6,4.9,.9)
    mudblock('house1',c(1)-7.4,-.5,6.4,8,4.4,M['mud'],seed=8,res=.6);mudblock('house2',c(33)-6.6,34,6.6,12,4.7,M['mud2'],seed=9,res=.8);mudblock('house3',c(12)+6.3,12,6.4,9,4.9,M['mud2'],seed=10,res=.7);mudblock('house4',c(38)+6.4,38,6.4,14,4.4,M['mud'],seed=12,res=.8)
    def wdoor(y,side,**k): door(M,c(y)+side*2.36,y,(math.pi/2 if side<0 else -math.pi/2)+side*0-math.atan(.2*math.cos((y+2)/13)),**k)
    wdoor(6.4,-1);wdoor(12.8,1,w=1.3,h=2.2);wdoor(29,-1);wdoor(27,1)
    # stream across the lane with a plank bridge
    boxobj('w',-14,8.7,-.02,14,10.2,.035,canalwater(300));
    for yy,sd in((8.45,4),(10.45,5)):
        for sg in(-1,1): mudblock('bank',c(9.4)+sg*2.3,yy,2.2,.45,.17,M['ground'],seed=sd+sg,res=.22,wob=.05,taper=.08)
    v,f=[],[]
    for k in range(13): q=c(9.4)-1.35+k*.21;box(v,f,q,8.1+R.uniform(-.08,.08),.17,q+.19,10.8+R.uniform(-.08,.08),.23+R.uniform(0,.02))
    for yy in(8.5,10.3): box(v,f,c(9.4)-1.5,yy,.05,c(9.4)+1.5,yy+.16,.17)
    obj('bridge',mesh('bridge',v,f,M['wood2']))
    pop,mul=trees(300,15000,1.0)
    for x,y,s_,l in((c(5)+3.4,5.0,1.25,-.20),(c(14)+3.5,15,1.35,-.24),(c(23)+3.4,23.5,1.2,-.20),(c(1)-4.2,7.7,1.1,.2),(c(29)-3.8,29,1.35,.22),(c(33)+3.7,33,1.3,-.2),(c(44)-3.9,44,1.4,.2)): tree(mul[R.randrange(3)],x,y,s_,(0,l))
    for x,y,s_ in((c(9)+3.6,9.2,1.0),(c(20)+3.7,20,1.1),(c(27)-3.7,26.6,1.05),(c(30)+3.8,29,1.15),(c(38)-4,38,1.1),(c(48)+4,48,1.2),(-9,30,1.2),(9,41,1.2),(c(56)-4,56,1.2),(2,66,1.2),(-3,70,1.3),(6,70,1.2)): tree(pop[R.randrange(2)],x,y,s_*1.05,sz=.95)
    W_=lambda k,y,off,d,sp,ph: stroll(cyc,k,c(y)+off,y,.2*math.cos((y+2)/13)*d,d,sp,ph)
    W_(1,7.2,-.55,1,.85,.1);W_(3,14.6,.75,-1,.8,.4);W_(0,17.8,-.2,-1,.85,.8);W_(5,25,.5,1,.8,.2);W_(1,33,.9,-1,.8,.6);W_(3,38,-.6,1,.8,.5)
    obj('m',men[4],(c(11.6)-1.5,11.8,0),-.9);obj('m',men[6],(c(11.6)-1.75,12.7,0),-2.6)
    for i in range(5): obj('sitm',sit[i],(c(17.5)-4.25-.8*(i%2),13.4+i*1.8,1.0),math.pi/2+R.uniform(-.5,.5))
    for x,y,k,q in((c(6)-1.85,7.6,'vase',1.5),(c(6)-1.7,5.4,'basket',1.3),(c(12)+1.95,11.7,'bucket',1),(c(12)+1.85,14.0,'basket',1.5),(c(4)+1.9,4.2,'vase',1.4),(c(4)+1.75,4.7,'vase',1.1)): obj('pr',P[k],(x,y,.01),R.random()*6,(q,q,q))
    ed=lambda x,y: 1.55<abs(x-c(y))<2.3
    tufts(P,-5,5,1,26,900,0,ed);tufts(P,-3,3.5,8.2,10.7,420,0,lambda x,y: abs(x-c(y))>1.45 and (y<8.75 or y>10.15),(1.2,2.6))
    for y in(3.2,11,21): obj('b',P['bush'][0],(c(y)+2.15,y,0),R.random()*6,(.7,.7,.7))
    stones(M['mud'],-3,3,0,24,330,(.012,.045));stones(M['ground'],-3,3,0,20,500,(.006,.02))
    smoke((-4.5,40,3),7,10,.45,seed=2);smoke((1,60,0),16,9,.4,(.72,.63,.50),seed=9)
    def cam_at(t): y=-1.2+.72*t;aim(cam,(c(y)+.55,y,1.75),(c(15)-1.25,16,2.65))
elif which=='wall':
    # clay wall 12-15 ft high, thicker at the base, crenelated; a narrow street inside it; gardens hiding the town; Chatkal mountains
    M=materials(1100);world(23,-64,sun=6.2,cloud=.50);cam=camera(27);ground(M['ground'],2500,.22);men,sit,wom=people_set(1100)
    wy=lambda x:.0011*x*x+1.2*math.sin(x/19)
    def seg(x0,x1,seed):
        n=int((x1-x0)/.9);v=[];f=[];pr=[(-1.9,-.3),(-1.55,1.2),(-1.2,2.6),(-.95,3.7),(-.9,3.75),(.05,3.75),(.05,2.5),(1.35,2.45),(1.7,-.3)]
        for i in range(n+1):
            x=x0+(x1-x0)*i/n;e=.25*noise.noise(Vector((x*.13,seed,0)))
            for k,(d,z) in enumerate(pr): q=noise.noise_vector(Vector((x*.5,z*.7,d+seed)))*.16;v.append((x+q.x,wy(x)+d+q.y,z*(1+e*.35)+q.z*.5))
        N=len(pr)
        for i in range(n):
            for k in range(N-1): q=i*N+k;f.append((q,q+N,q+N+1,q+1))
        x=x0+.5
        while x<x1-.9:
            if R.random()>.05: h=R.uniform(.62,.95);y=wy(x+.4);box(v,f,x,y-.95,3.55,x+.82,y-.48,3.75+h+.3*noise.noise(Vector((x*.13,seed,0))),.07)
            x+=1.22
        obj('citywall',mesh('citywall',v,f,M['mud'],False))
    def bast(x,y,r,h,seed):
        v,f=[],[];lathe(v,f,[(r*1.25,-.3),(r*1.12,h*.35),(r*1.03,h*.75),(r,h),(r*.82,h),(r*.8,h-.5)],n=28)
        for k in range(11): t=k*2*math.pi/11;box(v,f,r*.9*math.cos(t)-.34,r*.9*math.sin(t)-.34,h-.15,r*.9*math.cos(t)+.34,r*.9*math.sin(t)+.34,h+.8,.06)
        v=[(a+.14*noise.noise(Vector((a,b,c_+seed))),b+.14*noise.noise(Vector((b,c_,a+seed))),c_) for a,b,c_ in v];obj('bast',mesh('bast',v,f,M['mud']),(x,y,0))
    seg(-190,-4.2,1);seg(4.2,190,2)
    for x in(-150,-112,-76,-41,40,75,111,150): bast(x,wy(x)-.9,2.7,4.9,x)
    for sg in(-1,1): bast(sg*4.6,-.9,2.2,5.7,sg)
    # timber gate with guard room above and guard hut beside it
    boxobj('gl',-3,-1.2,3.9,3,1.6,5.5,M['mud']);v,f=[],[]
    for k in range(7): box(v,f,-2.9+k*.93,-1.35,3.68,-2.75+k*.93,1.75,3.9)
    for sg in(-1,1):
        for k in range(4): box(v,f,sg*2.45-.07,-1.3-k*.52-.49,.1,sg*2.45+.07,-1.3-k*.52,3.5)
    for k in range(4): box(v,f,-2.6+k*1.7,-1.0,5.5,-2.48+k*1.7,-.88,7.2);box(v,f,-2.6+k*1.7,1.2,5.5,-2.48+k*1.7,1.32,7.2)
    box(v,f,-3.1,-1.5,7.2,3.1,1.8,7.38);obj('gw',mesh('gw',v,f,M['wood']));mudblock('hut',10.6,-4.4,4,3.6,2.7,M['mud2'],seed=4,res=.5)
    pop=[leafmesh('pop%d'%i,M['leaf'],M['bark'],'poplar',i,2000,2.0) for i in range(2)];mul=[leafmesh('mul%d'%i,M['leaf2'],M['bark'],'m',i+5,2300,2.0) for i in range(4)]
    A,B,Dk=([],[]),([],[]),([],[]);nt_=0;lane=lambda y:8*math.sin(y*.03)
    def T_(cx,cy,p,s=1):
        global nt_
        o=obj('t',pop[R.randrange(2)] if p else mul[R.randrange(4)],(cx,cy,0),R.random()*6.28,(s,s,s*R.uniform(.85,1.1)));nt_+=1
    y=9
    while y<700:
        cd=12+y*.012;x=-150-y*.75+R.uniform(0,9)
        while x<150+y*.75:
            cw=R.uniform(11,17)+y*.01;cx,cy=x+cw/2,y+cd/2+3*math.sin(x*.05)+R.uniform(-1,1);x+=cw+(R.uniform(2.0,3.2) if R.random()<.45 else .3)
            if abs(cx-lane(cy))<cw/2+2.2 or cy<wy(cx)+cd/2+5.5: continue
            G=A if R.random()<.6 else B;w2,d2=cw/2,cd/2-.3;garden=R.random()<.40
            if garden:
                for a_ in((-w2,-d2,w2,-d2+.45),(-w2,d2-.45,w2,d2),(-w2,-d2,-w2+.45,d2),(w2-.45,-d2,w2,d2)): box(*G,cx+a_[0],cy+a_[1],-.3,cx+a_[2],cy+a_[3],2.2,.05)
                k=6 if cy<300 else 3
            else:
                wd=R.uniform(3.3,4.6);k=R.choice([1,2,2,3]) if cy<300 else 1
                for q,a_ in enumerate([(-w2,d2-wd,w2,d2),(-w2,-d2,-w2+wd,d2-wd),(w2-wd,-d2,w2,d2-wd),(-w2+wd,-d2,w2-wd,-d2+wd*.8)]):
                    if q and R.random()<.42: a_=((a_[0],a_[1],a_[2],a_[1]+.45) if q==3 else ((a_[0],a_[1],a_[0]+.45,a_[3]) if q==1 else (a_[2]-.45,a_[1],a_[2],a_[3])));h=2.3
                    else:
                        h=R.uniform(2.7,3.7)+(2.2 if R.random()<.08 else 0);box(*B,cx+a_[0]-.18,cy+a_[1]-.18,h,cx+a_[2]+.18,cy+a_[3]+.18,h+.22,.05)
                        if cy<200 and R.random()<.5: fx=cx+R.uniform(a_[0],a_[2]-1);box(*Dk,fx,cy+a_[1]-.05,.2,fx+.9,cy+a_[1]+.03,1.95)
                    box(*G,cx+a_[0],cy+a_[1],-.3,cx+a_[2],cy+a_[3],h,.07)
            for _ in range(k): T_(cx+R.uniform(-w2*.75,w2*.75),cy+R.uniform(-d2*.7,d2*.7),R.random()<.36,R.uniform(.75,1.2)*(1 if cy<300 else 1.5))
        y+=cd+R.uniform(.5,3)
    for (v,f),m in((A,M['mud']),(B,M['mud2']),(Dk,M['dark'])): obj('city',mesh('city',v,f,m))
    # orchards outside the wall
    for i in range(150):
        x,yy=R.choice([-1,1])*R.uniform(13,120),R.uniform(-62,-8)
        if yy>wy(x)-6 or (abs(x)<26 and yy<-20): continue
        T_(x,yy,R.random()<.25,R.uniform(.7,1.05))
    domed(M,-46,118,4.2,6.5,3.0);domed(M,72,190,4.6,7,3.2)
    # Chatkal range about thirty miles away
    v,f=[],[];n=200
    for i in range(n+1):
        x=-2600+5200*i/n;h=max(20,95+150*noise.fractal(Vector((i*.045,3,0)),1.0,2.0,6)+42*noise.fractal(Vector((i*.23,7,0)),1.0,2.0,5));v+=[(x,2600,-20),(x,2600,h)]
    for i in range(n): q=2*i;f.append((q,q+2,q+3,q+1))
    m=bpy.data.materials.new('mount');nt=NT(m);p=nt.n('ShaderNodeSeparateXYZ',{0:nt.n('ShaderNodeNewGeometry').outputs['Position']});no=nt.n('ShaderNodeTexNoise',{'Vector':nt.n('ShaderNodeNewGeometry').outputs['Position'],'Scale':.02,'Detail':6.0})
    hh=nt.n('ShaderNodeMath',{0:p.outputs[2],1:nt.n('ShaderNodeMath',{0:no.outputs[0],1:90.0},operation='MULTIPLY').outputs[0]},operation='ADD');mr=nt.n('ShaderNodeMapRange',{0:hh.outputs[0],1:0.0,2:300.0})
    nt.n('ShaderNodeOutputMaterial',{0:nt.n('ShaderNodeEmission',{'Color':ramp(nt,mr.outputs[0],[(0.05,(.62,.55,.45)),(.30,(.40,.43,.46)),(.55,(.36,.41,.48)),(.62,(.72,.73,.74))]),'Strength':1.0}).outputs[0]});obj('mount',mesh('mount',v,f,m))
    dk=donkey(M,0,0,0);d2_=donkey(M,0,0,0,False)
    for i in range(8): walker(dk,R.uniform(-.8,.6),-7-i*4.2,0,1,.9,i)
    for i in range(4): w_=walker(d2_,R.uniform(1,2.2),-12-i*8,0,-1,1.0,i);q=obj('rd',sit[i],(0,-.05,1.05));q.parent=w_
    for i in range(34): walker(men[R.randrange(7)],R.uniform(-2.0,2.0)*(1+(i%4)*.35),R.uniform(-48,30),R.uniform(-.08,.08),R.choice([-1,1]),R.uniform(.7,1.1),i)
    for i,(x,yy) in enumerate([(-28,58),(22,82),(-70,110),(52,120),(-12,150),(95,200),(20,250)]): smoke((x,yy,3),11+yy*.03,17+yy*.05,.5,(.64,.64,.66),seed=i+2)
    print('trees',nt_)
    def cam_at(t): aim(cam,(-14+1.3*t,-40+3.0*t,11.5+1.15*t),(4+.6*t,60,2.5+1.0*t))
elif which=='roofs':
    # same viewpoint as the photographer of the Turkestan Album (Part 1, pl. 12, no. 29)
    M=materials(900);world(36,-52,sky_=1.05,sun=5.4,rot=150);S_=bpy.context.scene.view_settings;S_.exposure=.12;cam=camera(35);men,sit,ride,cyc=people_set(900,[],[0,1],[1]);P=props();kukeldash(0,0,ROT,M)
    n=130;v=[];f=[]
    def gz(x,y): t=min(1,max(0,(-y-6)/60));return -.35+t*.1+.28*noise.noise(Vector((x*.16,y*.16,2)))+.14*noise.noise(Vector((x*.6,y*.6,5)))
    for i in range(n+1):
        for j in range(n+1): x,y=-75+150*i/n,-72+130*j/n;v.append((x,y,gz(x,y)))
    f=[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(n) for j in range(n)];obj('roofclay',mesh('roofclay',v,f,M['roofclay'],True));ground(M['ground'],900,.05,0).location.z=-1.5
    k=0
    for i in range(74):   # reed-and-pole coverings over the bazaar lanes
        y=-R.uniform(7,57);x=R.uniform(-30,33)*(.45+.55*(1-(-y)/75));z=gz(x,y)+R.uniform(.12,.45);a_=R.gauss(-.12,.22)
        if y<-49 and abs(x+1)<4: continue
        w_=R.uniform(3.5,7);d_=R.uniform(2,4.2);poles(M,x,y,z,d_,R.randrange(4,9),i,a_,(3.5,7.5),(.045,.10));reeds(M,x,y,z+.12,w_,d_,R.randrange(420,700),i,a_+(R.choice([0,0,1.35])),.2)
    for x,y,sx,sy,h,sd in((14.5,-13,13,5.5,2.6,1),(27,-6,9,6,3.0,2),(19,-23,17,5,1.7,3),(-24,-13,10,4,1.6,4),(33,-20,10,7,2.6,5),(-36,-7,12,7,2.4,6),(3,-29,6,3.2,1.3,7),(-17,-32,8,4,1.0,8)):
        mudblock('room',x,y,sx,sy,h,M['mud'],seed=sd+30,res=.4,wob=.10);e_=mudblock('eave',x,y-.1,sx+.7,sy+.6,.34,M['mud2'],seed=sd+60,res=.4,wob=.08,taper=.03);e_.location.z=h-.05;poles(M,x,y-sy/2-.05,h-.22,sy*.3,3,sd,0,(sx*.9,sx*1.05))
        boxobj('win',x+sx*.2,y-sy/2-.14,.5,x+sx*.2+.8,y-sy/2+.1,1.5,M['dark'])
    domed(M,33.5,16,4.3,9.6,3.2);mudblock('hill',38,14,30,26,5.2,M['mud2'],seed=3,res=1.6,wob=.5,taper=5)
    # reed mats hanging at the edge of the roofs
    for i,(x,y) in enumerate(((-5.5,-37),(-3.6,-38),(-7.5,-36.4),(1.5,-41),(4.8,-43))): reeds(M,x,y,-.1,1.6,1.0,130,i+200,1.45,.08,(1.4,1.9))
    pop,mul=trees(900,7000,1.5)
    for x,y,s_ in((-34,14,1.2),(-40,22,1.3),(-46,10,1.2),(45,30,1.3),(-52,30,1.4),(-31,40,1.2),(52,18,1.2)): tree(mul[R.randrange(3)],x,y,s_)
    for x,y in((-38,34),(-43,38),(-49,42),(40,46),(48,44),(-36,46)): tree(pop[R.randrange(2)],x,y,1.1)
    v,f=[],[]     # poppies and grass on the mud roofs in spring (Schuyler)
    for i in range(700):
        x,y=R.uniform(-22,22),R.uniform(-55,-16);q=R.uniform(.03,.055);z=gz(x,y)
        if noise.noise(Vector((x*.25,y*.25,9)))<.08: continue
        lathe(v,f,[(q*.4,.16),(q,.21),(q*1.1,.25)],x,y,z,6)
    if v: obj('poppy',mesh('poppy',v,f,plain('poppy',(.60,.05,.02),.7,900,.3)))
    for i in range(2600):
        x,y=R.uniform(-24,24),R.uniform(-59,-14);z=gz(x,y)
        if noise.noise(Vector((x*.25,y*.25,9)))>.04 or y<-50 and R.random()<.5: q=R.uniform(1.0,2.2);obj('g',R.choice(P['grass']),(x,y,z-.02),R.random()*6.28,(q,q,q*1.2))
    for i in range(4): obj('m',men[i+1],(-6.2+i*1.1-(i%2)*.4,-30-.8*(i%2),gz(-5,-30)+.05),R.random()*6)
    for x,y,z in((-20.5,.9,6.3),(17.2,.9,6.3)): obj('st',men[R.randrange(7)],(x,y,z),0)
    for i in range(7): obj('st',men[i],(R.uniform(-5,5),R.uniform(-5,-3),-.1),R.random()*6)
    smoke((-31,-4,1.5),6,12,.5,seed=3);smoke((29,-3,3),7,13,.5,seed=8)
    def cam_at(t):   # holds the historical framing, then pushes in
        q=max(0,t-1.7);q=q*q/(q+1.2);aim(cam,(1.9-.25*q,-62.5+2.1*q,4.7+.18*q),(-1.6+.2*q,0,6.7+.12*q))
elif which=='canal':
    # Kalkauz, 1916: houses close over the water, plank bridges, doors that open on the canal, a mill wheel, a brick mosque
    M=materials(300);world(56,-14,sky_=1.7,sun=5.2,rot=205);bpy.context.scene.view_settings.exposure=.75;cam=camera(24);men,sit,ride,cyc=people_set(300,[1,4],[1,2,4],[1]);P=props()
    M['blue']=pbr('blue',[('brown_planks_03',1.4,(.30,.62,.86))],300,.012,macro=.45,rough=.7);c=lambda y:1.5*math.sin((y+1)/11);W2=1.75
    WT=canalwater(300);obj('water',mesh('water',[(-9,-14,.0),(9,-14,.0),(9,80,.0),(-9,80,.0)],[(0,1,2,3)],WT));gr=ground(M['ground'],500,.03);gr.location.z=-.9
    def house(s,y0,L,h,mat,seed,up=False,bank=0):
        ym=y0+L/2;x=c(ym)+s*(W2+bank+2.6);a_=-math.atan(1.5/11*math.cos((ym+1)/11));mudblock('hs',x,ym,5.2,L,h+.9,mat,rot=a_,seed=seed,res=.24,wob=.05,taper=.05).location.z=-.9
        rf=mudblock('rf',x,ym,5.9,L+.25,.32,M['mud2'],rot=a_,seed=seed+50,res=.3,wob=.05,taper=.02);rf.location.z=h-.02;fx=x-s*2.6
        v,f=[],[];y=-L/2+.25
        while y<L/2: box(v,f,-.55,y,-.12,.6,y+.11,.0);y+=.46
        if up:   # upper room carried over the water on poles
            box(v,f,-1.0,-L*.36,-1.55,.5,L*.36,-1.43)
            for q in np.linspace(-L*.34,L*.34,5): box(v,f,-.98,q-.05,-1.65,.7,q+.05,-1.55)
            for q in np.linspace(-L*.36,L*.36,13): box(v,f,-1.0,q-.022,-1.43,-.955,q+.022,-.62)
            box(v,f,-1.02,-L*.37,-.62,-.93,L*.37,-.55)
            for q in(-L*.35,0,L*.35): box(v,f,-1.01,q-.05,-1.43,-.91,q+.05,-.05)
        v=[(s*a,b,k) for a,b,k in v];obj('bm',mesh('bm',v,f,M['wood2']),(fx,ym,h),a_);return fx,ym,a_
    def wd(fx,ym,a_,s,off,z,w=1.0,h=1.9,mat='blue',steps=0):
        v,f=[],[];n=5
        for i in range(n): q=-w/2+i*w/n;box(v,f,q+.006,-.03,.05,q+w/n-.006,.02,h)
        for q in(.35,h-.4): box(v,f,-w/2,-.06,q,w/2,-.025,q+.08)
        g=[],[];
        for q in(-w/2-.1,w/2): box(*g,q,-.10,0,q+.1,.06,h+.1)
        box(*g,-w/2-.16,-.12,h,w/2+.16,.06,h+.12);box(*g,-w/2-.12,-.16,-.06,w/2+.12,.06,.05);r_=a_+(math.pi/2 if s<0 else -math.pi/2);X=fx+off*-math.sin(a_)-s*.03;Y=ym+off*math.cos(a_)
        obj('dr',mesh('dr',v,f,M[mat]),(X,Y,z),r_);obj('df',mesh('df',*g,M['wood2']),(X,Y,z),r_)
        for k in range(steps): st=mudblock('st',X-s*(.26+.24*k),Y,.34,w+.5,z+.9-.17*k,M['brick'],rot=a_,seed=k+int(ym),res=.2,wob=.015,taper=.02);st.location.z=-.9
        return X,Y
    q=[]
    for i,(s,y0,L,h,mt,up,bk) in enumerate(((-1,-3,5.6,3.1,'mud',0,0),(-1,2.8,5.0,3.6,'brick',0,0),(-1,12.6,6.0,3.3,'plaster',1,0),(-1,18.9,5.2,2.9,'mud2',0,0),(-1,24.4,6.5,3.6,'mud',0,0),(-1,31.2,7,3.1,'brick',1,0),(-1,38.6,8,3.4,'mud2',0,0),
                                   (1,-4,5.4,3.4,'mud2',0,0),(1,1.6,6.2,4.5,'plaster',1,0),(1,8.1,5.2,3.0,'mud',0,0),(1,17.6,5.8,3.7,'brick',1,0),(1,23.6,5,3.0,'mud2',0,0),(1,36,7,3.3,'mud',0,0),(1,43.4,8,3.2,'mud2',0,0))): q.append((s,h,L)+house(s,y0,L,h,M[mt],i+3,up,bk))
    for k,o,z,st,m_ in((1,-.6,.55,3,'blue'),(2,1.2,.5,2,'blue'),(2,-1.6,.6,0,'wood'),(3,.8,.45,2,'blue'),(4,0,.5,2,'wood'),(5,0,.5,1,'blue'),(8,-1.2,.5,2,'blue'),(8,1.4,.6,0,'blue'),(9,.4,.55,3,'wood'),(10,-.8,.5,2,'blue'),(11,0,.5,2,'blue'),(12,0,.5,0,'blue')):
        s_,h,L,fx,ym,a_=q[k];wd(fx,ym,a_,s_,o,z,1.0,1.85,m_,st)
    for k,o,z in((1,1.5,1.7),(2,-.2,2.0),(3,-1.4,1.5),(8,.2,1.6),(9,-1.4,1.6),(10,1.4,1.9),(0,1.2,1.6),(7,1.4,1.7)): s_,h,L,fx,ym,a_=q[k];wd(fx,ym,a_,s_,o,z,.55,.75,'blue')
    # sloping banks in the gaps between the houses
    for s,y0,y1 in((-1,7.8,12.6),(1,13.3,17.6),(1,28.6,36)):
        v,f=[],[];n=18;m_=9
        for i in range(n+1):
            y=y0+(y1-y0)*i/n
            for k in range(m_+1): t=k/m_;v.append((c(y)+s*(W2-.45+t*5.5),y,-.55+1.25*(1-(1-t)**2.6)+.10*noise.noise(Vector((t*5,y*.8,s)))))
        f=[(i*(m_+1)+k,(i+1)*(m_+1)+k,(i+1)*(m_+1)+k+1,i*(m_+1)+k+1)[::1 if s<0 else 1] for i in range(n) for k in range(m_)];b=obj('bank',mesh('bank',v,f,M['ground'],True))
        for _ in range(int(110*(y1-y0))): t=R.random();y=R.uniform(y0,y1);z=-.55+1.25*(1-(1-t)**2.6);k=R.uniform(1.1,2.6);obj('g',R.choice(P['grass']),(c(y)+s*(W2-.45+t*5.5),y,z-.02),R.random()*6.28,(k,k,k*1.2))
        for _ in range(4): t=R.uniform(.15,.5);y=R.uniform(y0+.5,y1-.5);k=R.uniform(.6,.95);obj('b',R.choice(P['bush']),(c(y)+s*(W2-.45+t*5.5),y,-.55+1.25*(1-(1-t)**2.6)),R.random()*6,(k,k,k))
    # bridges
    def bridge(y,z,wd_=1.7,rail=True):
        v,f=[],[];x0,x1=c(y)-W2-.7,c(y)+W2+.7;n=int((x1-x0)/.2)
        for k in range(n): x=x0+k*(x1-x0)/n;zz=z+.22*math.sin(math.pi*k/n);box(v,f,x+.008,y-wd_/2+R.uniform(-.06,.06),zz,x+(x1-x0)/n-.008,y+wd_/2+R.uniform(-.06,.06),zz+.055)
        for sy in(-.55,.55):
            for k in range(12): xa=x0+k*(x1-x0)/12;za=z+.22*math.sin(math.pi*(k+.5)/12);box(v,f,xa,y+sy-.08,za-.17,xa+(x1-x0)/12+.02,y+sy+.08,za)
        if rail:
            for sy in(-wd_/2+.06,wd_/2-.06):
                for k in range(6): xa=x0+.3+k*(x1-x0-.6)/5;za=z+.22*math.sin(math.pi*(xa-x0)/(x1-x0));box(v,f,xa-.035,y+sy-.035,za,xa+.035,y+sy+.035,za+.86)
                for k in range(12): xa=x0+.25+k*(x1-x0-.5)/12;za=z+.22*math.sin(math.pi*(xa-x0)/(x1-x0));box(v,f,xa,y+sy-.03,za+.80,xa+(x1-x0-.5)/12+.03,y+sy+.03,za+.87)
        obj('br',mesh('br',v,f,M['wood2']));return z+.22
    zb=bridge(10.6,.72);bridge(29.5,.8);bridge(20.6,.75,.8,False)
    # mill wheel on the right-hand bank
    wh=link(bpy.data.objects.new('wheel',None));wh.location=(c(15.4)+W2-.35,15.4,.62);v,f=[],[]
    for k in range(16):
        t=k*math.pi/8;u=Vector((0,math.cos(t),math.sin(t)));w_=Vector((0,-math.sin(t),math.cos(t)))
        for sx in(-.28,.28):
            for a0,a1,hw in((u*.08,u*1.32,.03),):
                i=len(v);v+=[tuple(p+Vector((sx+e,0,0))+w_*g) for p in(a0,a1) for e in(-.025,.025) for g in(-hw,hw)];f+=[(i,i+1,i+3,i+2),(i+4,i+6,i+7,i+5),(i,i+4,i+5,i+1),(i+2,i+3,i+7,i+6),(i,i+2,i+6,i+4),(i+1,i+5,i+7,i+3)]
            t2=t+math.pi/8;u2=Vector((0,math.cos(t2),math.sin(t2)));i=len(v);v+=[tuple(p*r_+Vector((sx+e,0,0))) for p in(u,u2) for r_ in(1.12,1.24) for e in(-.03,.03)];f+=[(i,i+1,i+3,i+2),(i,i+4,i+5,i+1),(i+2,i+3,i+7,i+6),(i,i+2,i+6,i+4),(i+1,i+5,i+7,i+3)]
        i=len(v);v+=[tuple(p+Vector((sx,0,0))) for p in(u*1.02,u*1.42) for sx in(-.30,.30)]+[tuple(p+w_*.04+Vector((sx,0,0))) for p in(u*1.02,u*1.42) for sx in(-.30,.30)];f+=[(i,i+1,i+3,i+2),(i+4,i+6,i+7,i+5),(i+2,i+3,i+7,i+6),(i,i+2,i+6,i+4),(i+1,i+5,i+7,i+3)]
    obj('wh',mesh('wh',v,f,M['wood2'])).parent=wh;v,f=[],[];box(v,f,-.9,-.07,-.07,1.3,.07,.07);obj('ax',mesh('ax',v,f,M['wood'])).parent=wh
    for sx in(-.62,.62): v,f=[],[];box(v,f,sx-.07,-.10,-1.5,sx+.07,.10,.12);o=obj('ps',mesh('ps',v,f,M['wood2']),tuple(wh.location))
    # mosque of burnt brick behind the far bridge
    domed(M,c(33)+6.4,32.6,2.5,4.0,1.5)
    pop,mul=trees(300)
    for x,y,k,s_,l in((c(10)-4.4,10.2,0,.95,.10),(c(15)+4.9,15.6,2,1.0,-.12),(c(27)-6.5,27,1,1.0,0),(c(31)+4.2,30.2,0,1.0,-.1),(-9.5,6,1,1.05,0),(9.8,8,1,1.0,0),(-8.5,18,0,1.1,0),(9.5,24,1,1.1,0),(3,50,1,1.2,0),(-5,48,0,1.3,0)): tree(mul[k],x,y,s_,(0,l))
    for x,y in((-9,14),(-10,24),(8.6,20),(10.5,30),(-7.5,41),(6.4,42),(1.5,56),(-3,58)): tree(pop[R.randrange(2)],x,y,1.0)
    # people of the lane
    stroll(cyc,1,c(10.6)+1.5,10.45,-1,0,.42,.1).location.z=zb;folk.MOV[-1]['z']=zb-.08
    obj('m',men[4],(c(10.6)-1.0,10.95,zb-.06),.5);obj('m',men[3],(c(29.5),29.5,1.0),-.3);obj('m',men[0],(c(20)-.6,20.6,.93),1.2)
    s_,h,L,fx,ym,a_=q[1];obj('s',sit[1],(fx+.42,ym-.55,.10),math.pi/2);s_,h,L,fx,ym,a_=q[8];obj('s',sit[2],(fx-.42,ym-1.15,.10),-math.pi/2)
    for x,y,z,k,g in((c(5)-W2+.28,4.0,.18,'vase',1.1),(c(5)-W2+.55,5.6,.02,'goblet',1.6),(c(10)-2.6,11.6,.35,'basket',1.6),(c(4)+W2-.35,4.5,.15,'bucket',1),(c(10)-2.2,8.7,.12,'vase',1.5),(c(10)-2.5,9.0,.25,'vase',1.2)): obj('pr',P[k],(x,y,z),R.random()*6,(g,g,g))
    # washing on a line, and a carpet over the rail
    for i,(x,y,z,w_,h_,c_) in enumerate(((c(12.6)-.9,12.9,3.0,.8,1.0,(.62,.58,.50)),(c(12.6)+.1,12.9,2.92,.65,.8,(.18,.26,.40)),(c(12.6)+.95,12.9,2.98,.7,1.05,(.45,.14,.09)))):
        n=14;v=[(x+w_*(a/n-.5),y+.05*math.sin(a*1.1+i)*(b/n)+.03*math.sin(b*.5+i),z-h_*b/n-.05*math.sin(math.pi*a/n)) for a in range(n+1) for b in range(n+1)];obj('cl',mesh('cl',v,[(a*(n+1)+b,(a+1)*(n+1)+b,(a+1)*(n+1)+b+1,a*(n+1)+b+1) for a in range(n) for b in range(n)],cloth(f'wash{i}',c_,300,.2,trans=.3),True))
    v,f=[],[];box(v,f,c(12.6)-W2-.4,12.89,2.99,c(12.6)+W2+.4,12.905,3.005);obj('rope',mesh('rope',v,f,M['wood']))
    smoke((c(26)-5,27,3.6),5,8,.4,seed=2)
    def cam_at(t):
        wh.rotation_euler=(-.55*t,0,0);y=-2.6+.62*t;aim(cam,(c(y)+.15,y,1.12+.05*t),(c(13)+.15,13,1.62))
elif which=='bazaar':
    # bazaar lane: small open shops, raised side paths, round reed awnings, riders in the crowd
    M=materials(300);world(47,-24,sky_=1.35,sun=5.4,rot=190);bpy.context.scene.view_settings.exposure=.2;cam=camera(27);ground(M['ground'],500,.05);men,sit,ride,cyc=people_set(300,riders=(1,3));PR=props()
    c=lambda y:2.4*math.sin(y/12);goods=[cloth('g%d'%i,q,300,.18,((.60,.52,.36),9.0+i) if i%2 else None) for i,q in enumerate([(.42,.07,.05),(.08,.14,.32),(.55,.38,.09),(.10,.26,.17),(.50,.44,.34),(.30,.08,.20)])]
    for s in(-1,1):
        y=-3
        while y<58:
            L=R.uniform(2.7,3.7);yc=y+L/2;x=c(yc)+s*(3.7+(1.7 if 13<yc<26 else 0));h=R.uniform(2.5,3.0);al=-math.atan(.2*math.cos(yc/12))
            g=link(bpy.data.objects.new('shop',None));P=[]
            v,f=[],[];box(v,f,-L/2-.06,2.6,0,L/2+.06,2.9,h);box(v,f,-L/2-.06,0,0,-L/2+.14,2.9,h);box(v,f,L/2-.14,0,0,L/2+.06,2.9,h);P.append(obj('sw',mesh('sw',v,f,M['mud2'])))
            P.append(mudblock('fl',0,1.0,L-.1,3.4,.62,M['mud'],seed=int(y*3)+s,res=.4,wob=.04,taper=.03));P.append(mudblock('path',0,-1.05,L+.1,1.1,.26,M['ground'],seed=int(y*5)+s,res=.35,wob=.04,taper=.06))
            rf=mudblock('roof',0,1.2,L+.35,3.9,.40,M['mud'],seed=int(y*7)+s,res=.45,wob=.08,taper=.04);rf.location.z=h;P.append(rf)
            v,f=[],[]
            for k in range(8): q=-L/2+.1+k*(L-.2)/7;box(v,f,q-.05,-1.15,h-.10,q+.05,2.8,h+.0)
            for q in(-L/2+.05,L/2-.05): box(v,f,q-.07,-.12,.2,q+.07,.03,h)
            for z in(1.25,1.75,2.2): box(v,f,-L/2+.16,2.25,z,L/2-.16,2.58,z+.05)
            P.append(obj('wd',mesh('wd',v,f,M['wood2'])));kind=R.randrange(4)
            for z in(1.30,1.80,2.25,.62):
                v,f=[],[];q=-L/2+.25
                while q<L/2-.3:
                    w_=R.uniform(.13,.26)
                    if kind<2: box(v,f,q,2.28,z,q+w_*.9,2.54,z+R.uniform(.14,.36))
                    else: r_=w_*.5;lathe(v,f,[(r_*.5,0),(r_,r_*.8),(r_*.75,r_*1.6),(r_*.45,r_*1.9),(r_*.6,r_*2.2)],q+r_,2.42,z,9)
                    q+=w_+.03
                P.append(obj('goods',mesh('goods',v,f,goods[R.randrange(6)] if kind<2 else (M['copper'] if kind==2 else goods[R.choice([1,3,4])]))))
            for k in range(2):
                v,f=[],[]
                for j in range(9): q=R.uniform(-L/2+.3,L/2-.3);w_=R.uniform(.12,.22);box(v,f,q-w_,.0+R.uniform(0,.5),.62,q+w_,.55+R.uniform(0,.5),.62+R.uniform(.08,.3))
                P.append(obj('gd',mesh('gd',v,f,goods[R.randrange(6)])))
            P.append(obj('sel',sit[R.randrange(5)],(R.uniform(-.4,.4),1.0,.64),R.uniform(-.3,.3)))
            for q in range(3): P.append(obj('pr',PR[R.choice(['basket','vase','basket','crate'] if s>0 else ['basket','vase','bucket'])],(R.uniform(-L/2+.3,L/2-.3),R.uniform(-1.3,-.8),.26),R.random()*6,(1.2,1.2,1.2)))
            for p in P: p.parent=g
            g.location=(x,yc,0);g.rotation_euler=(0,0,(-math.pi/2 if s>0 else math.pi/2)+al)
            if R.random()<.45: reeds(M,x+s*.55,yc,h+.36,1.5,L,260,int(y)+s,0,.25,(1.0,2.0))
            y+=L+R.uniform(.05,.25)
    for i,(x,y) in enumerate(((-2.4,15.2),(2.2,17.0),(-2.0,20.2),(2.5,22.6),(-2.7,24.6))):   # open space with round awnings
        x+=c(y);mushroom(M,x,y,R.uniform(1.35,1.65),R.uniform(2.1,2.4),i);mudblock('st',x,y,1.5,1.2,.42,M['mud'],seed=i+80,res=.3,wob=.05,taper=.05);melons(M,x-.2,y-.1,1.1,.8,.42,22,i,['melon','fruit','wmelon','melon','fruit'][i]);obj('v',sit[i],(x+.72,y+.72,.0),(-.6 if x>c(y) else .6))
        for q in range(46): a_=R.random();obj('ap',PR['pom' if i%2 else 'apple'],(x-.62+.05+R.uniform(0,.5),y-.52+R.uniform(0,.35),.44+.10*a_*a_),R.random()*6,(1,1,1))
        obj('bs',PR['basket'],(x-.9,y-.75,0),1,(1.5,1.5,1.5))
    v,f=[],[];lathe(v,f,[(.05,.45),(.40,.55),(.58,.85),(.60,1.05),(.53,1.05),(.48,.9),(.05,.88)],n=24);kx=c(12)+1.9;obj('kazan',mesh('kazan',v,f,M['copper'],True),(kx,11.6,0));mudblock('hearth',kx,11.6,1.2,1.2,.6,M['mud2'],seed=5,res=.25,wob=.05);obj('cook',men[5],(kx+.1,12.5,0),0)
    smoke((kx,11.8,.95),2.6,5.5,.75,seed=3);smoke((c(33),33,1),6,9,.5,seed=6);smoke((c(48),52,0),14,8,.4,(.74,.66,.54),seed=1)
    ps=[(kx,11.6)]
    for i in range(44):
        for _ in range(40):
            y=5.5+42*R.random()**.8;x=R.uniform(-1.75,1.75)
            if all((x+c(y)-a_)**2+(y-b_)**2>1.35 for a_,b_ in ps): break
        ps.append((x+c(y),y));d=R.choice([-1,1])
        if i%4==0: obj('st',men[(i*3+2)%8],(x+c(y),y,0),R.random()*6.28)
        else: stroll(cyc,(i*3+i//8)%8,x+c(y),y,.2*math.cos(y/12)*d,d,R.uniform(.5,.8),R.random(),R.uniform(.95,1.05))
    dn=donkey(M,0,0,0,False);dl=donkey(M,0,0,0,True)
    for y,x,m_,k in((12.6,-.75,dn,1),(17.0,.3,dl,None),(21,.5,dn,3),(30,-.4,dn,0)):
        w_=walker(m_,c(y)+x,y,.2*math.cos(y/12)*-1,-1,.6,y)
        if k is not None: q=obj('rd',ride[k%2],(0,-.05,.62));q.parent=w_
    pop,mul=trees(300,9000,1.2)
    for x,y,s_ in((-10,20,1.3),(11,28,1.4),(-11,40,1.4),(10,46,1.4),(1,66,1.5),(-6,64,1.4)): tree(mul[R.randrange(3)],x,y,s_)
    for x,y in((-13,33),(13,38),(5,70),(-9,58)): tree(pop[R.randrange(2)],x,y,1.15)
    # carpets and cloth hung out for sale, sun-shades across the lane, buyers at the shops, trays of fruit
    rug=[cloth(f'rug{i}',a_,300,.12,(b_,f_),.1) for i,(a_,b_,f_) in enumerate((((.36,.04,.03),(.05,.06,.16),7.0),((.30,.05,.04),(.50,.36,.14),11.0),((.06,.10,.26),(.45,.40,.30),9.0),((.42,.26,.06),(.30,.05,.04),6.0),((.08,.22,.17),(.52,.46,.32),8.0)))]
    def hang(x,y,z,w_,h_,a_,m):
        n=16;v=[];ca,sa=math.cos(a_),math.sin(a_)
        for a in range(n+1):
            for b in range(n+1): u=w_*(a/n-.5);q=.05*math.sin(a*1.3+y)*(b/n)**.6;v.append((x+u*ca-q*sa,y+u*sa+q*ca,z-h_*b/n-.04*math.sin(math.pi*a/n)))
        obj('rug',mesh('rug',v,[(a*(n+1)+b,(a+1)*(n+1)+b,(a+1)*(n+1)+b+1,a*(n+1)+b+1) for a in range(n) for b in range(n)],m,True))
    for i in range(22):
        s_=1 if i%2 else -1;y=2.2+i*1.55+R.uniform(-.3,.3)
        if 13<y<26: continue
        hang(c(y)+s_*3.42,y,2.42,R.uniform(.9,1.3),R.uniform(1.2,1.7),math.pi/2+R.uniform(-.06,.06),rug[i%5])
    for i,(y,w_) in enumerate(((7.2,2.6),(11.4,2.2),(28,3),(33,2.6),(39,3))):
        n=22;v=[];x0,x1=c(y)-3.3,c(y)+3.3
        for a in range(n+1):
            for b in range(9): u=a/n;v.append((x0+(x1-x0)*u,y+w_*(b/8-.5)+.15*math.sin(u*5+i),3.05-.42*math.sin(math.pi*u)+.05*math.sin(b*1.9+a*.7)))
        obj('shade',mesh('shade',v,[(a*9+b,(a+1)*9+b,(a+1)*9+b+1,a*9+b+1) for a in range(n) for b in range(8)],[M['cloth'],M['cloth2'],rug[3]][i%3],True))
    for i in range(16):
        s_=1 if i%2 else -1;y=3.6+i*1.9+R.uniform(-.4,.4)
        if 13<y<26: continue
        obj('buy',men[(i*5+1)%8],(c(y)+s_*2.35,y,0),(math.pi/2 if s_>0 else -math.pi/2)+R.uniform(-.5,.5))
    for i in range(12):
        s_=1 if i%2 else -1;y=1.0+i*.85;x=c(y)+s_*(3.0+.15*(i%3))
        if i%3==0: obj('bs',PR['basket'],(x,y,.27),R.random()*6,(1.4,1.4,1.4))
        for q in range(26): a_=R.random()*6.28;r_=.17*R.random()**.5;obj('fr',PR[['apple','pom'][i//3%2]],(x+r_*math.cos(a_)*1.3,y+r_*math.sin(a_),(.38 if i%3==0 else .30)+.10*(1-r_/.17)*R.random()),R.random()*6,(1,1,1))
    stones(M['ground'],-3,3,1,22,420,(.008,.022));stones(M['mud'],-3,3,1,22,160,(.01,.028))
    def cam_at(t): y=-2.4+.62*t;aim(cam,(c(y)+.05,y,2.05+.03*t),(c(17)-.1,18,1.95))
imported(1100 if which=='wall' else 900 if which=='roofs' else 300)
os.makedirs(out,exist_ok=True);S=bpy.context.scene
wn=[m.node_tree.nodes[m['w']] for m in bpy.data.materials if 'w' in m]
if ':' in frames: fr=range(*map(int,frames.split(':')))
else: fr=[int(q) for q in frames.split(',')]
K=int(os.environ.get('GEO','0'))
if K:   # geometry only: where every pixel was at the neighbouring key frames (read by tween.py)
    vl=bpy.context.view_layer;S.cycles.samples=1;S.cycles.use_denoising=False;S.cycles.filter_width=.01;S.cycles.max_bounces=0;S.cycles.use_adaptive_sampling=False
    vl.use_pass_position=vl.use_pass_z=vl.use_pass_object_index=True
    for a_ in('pa','pb'): x=vl.aovs.add();x.name=a_;x.type='COLOR'
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        for a_ in('pa','pb'): n1=m.node_tree.nodes.new('ShaderNodeAttribute');n1.attribute_name=a_;n2=m.node_tree.nodes.new('ShaderNodeOutputAOV');n2.aov_name=a_;m.node_tree.links.new(n1.outputs['Vector'],n2.inputs['Color'])
    for o in bpy.data.objects:
        if o.name.startswith('smoke'): o.hide_render=True
    im=S.render.image_settings
    try: im.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='32';im.exr_codec='ZIP'
    for q in MOV:
        q['o'].pass_index=999
        for a_ in('pa','pb'): q['o'].data.attributes.new(a_,'FLOAT_VECTOR','POINT')
    rig=[];
    for o in bpy.data.objects:
        r=o
        while r.parent: r=r.parent
        if o.type=='MESH' and o.pass_index==0 and (r in [w[0] for w in getattr(lib,'WALK',[])] or r.name.startswith('wheel')): o.pass_index=len(rig)+1;rig.append(o)
def state(t):
    cam_at(t);tick_walk(t);bpy.context.view_layer.update();c_=cam.matrix_world.copy();return np.array(c_),[np.array(o.matrix_world) for o in rig]
for i in fr:
    p=f'{out}/{i:04d}.'+('exr' if K else 'jpg')
    if os.path.exists(p) and ':' in frames: continue
    t=i/FPS;t0=time.time()
    if K:
        a_=i//K*K;ta,tb=a_/FPS,(a_+K)/FPS;ca,ra=state(ta);cb,rb=state(tb);ct,rt=state(t)
        for q in MOV:
            for nm,tt in(('pa',ta),('pb',tb)):
                co,l=coords(q,tt);co=co.reshape(-1,3);e=Matrix.Rotation(q['o'].rotation_euler[2],3,'Z')@Matrix.Diagonal(q['o'].scale);w_=co@np.array(e).T+np.array(l);q['o'].data.attributes[nm].data.foreach_set('vector',w_.astype('f').ravel())
        np.savez(f'{out}/{i:04d}.npz',ca=ca,cb=cb,ct=ct,ra=ra,rb=rb,rt=rt,f=cam.data.lens/cam.data.sensor_width,k=K)
    cam_at(t);tick_walk(t);tick_folk(t);tick_smoke(t,cam)
    for w in wn: w.inputs['W'].default_value=t*.35
    S.cycles.seed=i;S.render.filepath=p;bpy.ops.render.render(write_still=True);print(which,i,'%.1fs'%(time.time()-t0),flush=True)
