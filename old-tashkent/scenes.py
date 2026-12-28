import sys,os,math,random,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import numpy as np
which,W,H,spp,frames,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6]
FPS=24;R=random.Random(11);reset();setup(W,H,spp)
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
if which=='street':
    M=materials(330);world(40,-50,sun=6.2,cloud=.5);cam=camera(27);ground(M['ground'],500,.045)
    men,sit,wom=people_set(230)
    # left row, sunlit; right row, shaded   (x, y centre, depth, length, height)
    for i,(x,y,sx,sy,h) in enumerate([(-6.1,4,5,13,4.3),(-6.6,15.6,5,10,3.1),(-6.0,27,5,12.5,5.0),(-6.9,40,6,13,3.4),(-6.2,55,5,16,4.4)]): mudblock('L',x,y,sx,sy,h,M['mud'],seed=i+1,res=.4 if y<20 else .8)
    for i,(x,y,sx,sy,h) in enumerate([(5.9,3,5,11,3.5),(6.3,13.4,5,9.4,5.2),(5.8,24,5,11.4,3.6),(6.5,37,6,14,4.7),(6.0,54,5,18,3.3)]): mudblock('R',x,y,sx,sy,h,M['mud2'],seed=i+20,res=.4 if y<20 else .8)
    beams(M,-3.55,-1,10,3.75,1);beams(M,-3.5,21.5,33,4.4,1);beams(M,3.8,9.2,18,4.6,-1);beams(M,3.5,31,43,4.1,-1)
    door(M,-3.55,7.2,math.pi/2);door(M,-4.05,16.6,math.pi/2);door(M,3.75,12.4,-math.pi/2,1.3,2.2);door(M,3.35,24,-math.pi/2)
    # small lattice windows and a clay bench
    for x,y,z,s in((-3.52,3.4,2.2,1),(3.78,15.6,2.9,-1),(-3.46,26,3.0,1)):
        boxobj('w',x-.05,y-.4,z,x+.05,y+.4,z+.8,M['dark']);v,f=[],[]
        for k in range(6): box(v,f,x-.09,y-.42+k*.16,z-.04,x+.09,y-.38+k*.16,z+.84)
        for k in range(6): box(v,f,x-.085,y-.42,z-.02+k*.16,x+.085,y+.42,z+.02+k*.16)
        obj('lat',mesh('lat',v,f,M['wood']))
    mudblock('bench',-3.0,10.6,.9,3.2,.45,M['mud'],seed=50,res=.2,wob=.03,taper=.03)
    # upper balcony with vine on the right
    v,f=[],[]
    for k in range(9): box(v,f,2.9,9.4+k*.9,4.75,6.5,9.5+k*.9,4.86)
    obj('pergola',mesh('pergola',v,f,M['wood']))
    # arik (irrigation ditch) on the right side
    boxobj('arik',1.75,-6,-.02,2.45,70,.012,M['water']);
    for x,s in((1.62,61),(2.58,62)): mudblock('bank',x,30,.34,74,.13,M['ground'],seed=s,res=.35,wob=.045,taper=.08)
    pop=[leafmesh('pop%d'%i,M['leaf'],M['bark'],'poplar',i,15000) for i in range(2)];mul=[leafmesh('mul%d'%i,M['leaf2'],M['bark'],'m',i+5,17000) for i in range(2)]
    for x,y,s in((3.0,20.5,1.0),(3.05,29,1.1),(3.0,33,.9),(2.95,46,1.1),(-8.5,33,1.1),(-9,21,.95),(9.5,20,1.1),(9,45,1.2),(-10,50,1.2)): obj('p',pop[R.randrange(2)],(x,y,0),R.random()*6,(s*1.1,s*1.1,s*.78))
    for x,y,s in((-6.6,20.5,1.0),(7.3,8.6,1.0),(-8,46,1.2),(8.6,31,1.1)): obj('m',mul[R.randrange(2)],(x,y,0),R.random()*6,(s,s,s))
    kukeldash(.2,86,0,M,.86)
    walker(men[0],-.7,11,.0,1,.95,.4);walker(men[2],-1.5,19,.05,-1,.8,2);walker(wom[0],.75,10.6,-.02,-1,.85,1);walker(men[5],.2,26,0,1,.9,3);walker(men[3],-1.9,31,0,-1,.9,1);walker(men[1],.6,38,0,1,.7,5)
    walker(wom[1],-.6,43,.02,-1,.8,2);walker(men[4],-1.2,50,0,1,.8,0)
    walker(donkey(M,0,0,0),-.4,16.5,0.02,1,.75,.7)
    obj('s1',sit[1],(-2.95,10.0,.45),-math.pi/2+.3);obj('s2',sit[3],(-2.95,11.2,.45),-math.pi/2-.4)
    for i in range(9): obj('far',men[R.randrange(7)],(R.uniform(-2.3,1.3),R.uniform(54,68),0),R.random()*6)
    stones(M['mud'],-3.3,1.6,1,26,300,(.01,.032));stones(M['reed'],-3.2,3,2,22,260,(.01,.025))
    smoke((-5.5,34,3.6),7,10,.55,seed=2);smoke((4.2,50,2),10,14,.5,seed=5);smoke((-2,66,0),16,12,.4,(.78,.72,.62),seed=9)
    def cam_at(t): aim(cam,(-.55+.05*t,-1.2+.62*t,1.62+.02*t),(-.15,40,4.9))
elif which=='gate':
    M=materials(900);world(25,-72,sun=6.0,cloud=.50);cam=camera(26);ground(M['ground'],1500,.25)
    men,sit,wom=people_set(520)
    def wall(x0,x1,y,h=7.2,seed=0):
        L=x1-x0;mudblock('wall',(x0+x1)/2,y,L,3.4,h,M['mud'],seed=seed,res=1.0,wob=.20,taper=.7);v,f=[],[];x=x0+.6
        while x<x1-.8: box(v,f,x,y-1.15,h-.15,x+.95,y-.55,h+1.05+R.uniform(-.2,.1),.08);x+=1.5
        obj('mer',mesh('mer',v,f,M['mud']))
    def tower(x,y,r,h,seed=0):
        v,f=[],[];lathe(v,f,[(r*1.18,-.2),(r*1.1,h*.3),(r*1.02,h*.7),(r,h),(r*.93,h),(r*.9,h-.4)],n=30)
        v=[(a+.18*noise.noise(Vector((a,b,c+seed))),b+.18*noise.noise(Vector((b,c,a+seed))),c) for a,b,c in v]
        for k in range(12): t=k*math.pi/6;box(v,f,r*.93*math.cos(t)-.42,r*.93*math.sin(t)-.42,h-.1,r*.93*math.cos(t)+.42,r*.93*math.sin(t)+.42,h+1.15,.07)
        obj('tower',mesh('tower',v,f,M['mud']),(x,y,0))
    for s in(-1,1):
        for k in range(5): wall(*sorted((s*(5.5+k*32),s*(5.5+(k+1)*32))),k*k*1.6,7.0,seed=k+10*s);tower(s*(5.5+(k+1)*32),(k+.5)**2*1.6-1.0,3.4,8.4,k)
        tower(s*6.6,-1.6,3.1,10.2,s)
    boxobj('lintel',-4.5,-1.6,6.0,4.5,2,8.6,M['mud']);v,f=[],[]
    for k in range(6): box(v,f,-3.6+k*1.2,-1.75,5.7,-3.4+k*1.2,2.2,6.0)
    for s in(-1,1):   # open timber leaves
        for k in range(5): box(v,f,s*3.4-.09,-1.6-k*.62-.58,.1,s*3.4+.09,-1.6-k*.62,5.4)
    for k in range(5): box(v,f,-3.4+k*1.6,-1.3,8.6,-3.2+k*1.6,-1.1,11);box(v,f,-3.4+k*1.6,1.4,8.6,-3.2+k*1.6,1.6,11)
    box(v,f,-4.2,-1.9,11,4.2,2.2,11.25);obj('gatewood',mesh('gw',v,f,M['wood']))
    # city: compounds with flat roofs around courtyards; lanes wind between them
    pop=[leafmesh('pop%d'%i,M['leaf'],M['bark'],'poplar',i,1500,2.0) for i in range(2)];mul=[leafmesh('mul%d'%i,M['leaf2'],M['bark'],'m',i+5,1700,2.0) for i in range(3)]
    KX,KY=34,215;JX,JY=-62,175
    A,B,Dk=([],[]),([],[]),([],[]);trees=0
    def lane(y): return 7*math.sin(y*.028)+KX*max(0,min(1,(y-20)/170))**1.4
    y=16
    while y<620:
        cd=12.5+y*.008;x=-330 if y>150 else -160-y;x+=R.uniform(0,9)
        while x<(330 if y>150 else 160+y):
            cw=R.uniform(11,17);cx,cy=x+cw/2,y+cd/2+3*math.sin(x*.05)+R.uniform(-1,1);x+=cw+(R.uniform(2.2,3.6) if R.random()<.45 else .3)
            if abs(cx-lane(cy))<cw/2+2.6: continue
            if abs(cx-KX)<38 and -36<cy-KY<54: continue
            if abs(cx-JX)<24 and -14<cy-JY<34: continue
            if cy<14+((abs(cx)/32)**2)*1.6: continue
            tgt=A if R.random()<.6 else B;w2,d2=cw/2,cd/2-.3
            if R.random()<.12:   # garden
                for a in((-w2,-d2,w2,-d2+.5),(-w2,d2-.5,w2,d2),(-w2,-d2,-w2+.5,d2),(w2-.5,-d2,w2,d2)): box(*tgt,cx+a[0],cy+a[1],-.3,cx+a[2],cy+a[3],2.3,.05)
                nt_=5
            else:
                wd=R.uniform(3.4,4.8)
                sides=[(-w2,d2-wd,w2,d2),(-w2,-d2,-w2+wd,d2-wd),(w2-wd,-d2,w2,d2-wd),(-w2+wd,-d2,w2-wd,-d2+wd*.8)]
                for q,a in enumerate(sides):
                    if q and R.random()<.32: a=(a[0],a[1],a[2],a[1]+.5) if q==3 else ((a[0],a[1],a[0]+.5,a[3]) if q==1 else (a[2]-.5,a[1],a[2],a[3]));h=2.4
                    else:
                        h=R.uniform(2.9,4.1)+(2.3 if R.random()<.13 else 0)
                        if cy<260:   # parapet rim
                            for e in((a[0],a[1],a[2],a[1]+.3),(a[0],a[3]-.3,a[2],a[3]),(a[0],a[1],a[0]+.3,a[3]),(a[2]-.3,a[1],a[2],a[3])): box(*tgt,cx+e[0],cy+e[1],h-.1,cx+e[2],cy+e[3],h+.32)
                            if h>2.5 and R.random()<.6: fx=cx+R.uniform(a[0],a[2]-1);fy=cy+a[1];box(*Dk,fx,fy-.05,.2,fx+.9,fy+.02,2.0)
                    box(*tgt,cx+a[0],cy+a[1],-.3,cx+a[2],cy+a[3],h,.08)
                nt_=R.choice([0,1,1,2])
            for _ in range(nt_ if cy<420 else min(nt_,1)):
                p=R.random()<.38;s=R.uniform(.75,1.15);o=obj('t',(pop[R.randrange(2)] if p else mul[R.randrange(3)]),(cx+R.uniform(-w2*.4,w2*.4),cy+R.uniform(-d2*.4,d2*.4),0),R.random()*6,(s,s,s*(1 if p else .95)));trees+=1
        y+=cd+R.uniform(.6,3.2)
    for (v,f),m in((A,M['mud']),(B,M['mud2']),(Dk,M['dark'])): obj('city',mesh('city',v,f,m))
    print('city faces',len(A[1])+len(B[1]),'trees',trees)
    kukeldash(KX,KY,0,M,1.0)
    # congregational mosque with low domes (generic form)
    boxobj('mosq',JX-20,JY,0,JX+20,JY+28,6.5,M['brick']);panel('mp',12,14,[arch_pts(6.4,6.5,3.6)],1.4,M['brick'],(JX,JY-.8,0));boxobj('mbk',JX-6,JY,6,JX+6,JY+2.5,13.8,M['brick'])
    boxobj('md',JX-3.3,JY-.06,0,JX+3.3,JY-.02,10.2,M['dark'])
    v,f=[],[]
    for i in range(5):
        for j in range(3): lathe(v,f,[(3.3*math.cos(k*math.pi/12),2.5*math.sin(k*math.pi/12)) for k in range(6)]+[(.05,2.5)],JX-15+i*7.5,JY+6+j*8,6.4,16)
    lathe(v,f,[(6,0),(6,2.6)]+[(6*math.cos(k*math.pi/16),2.6+5.4*math.sin(k*math.pi/16)) for k in range(8)]+[(.05,8)],JX,JY+14,6.4,28);obj('domes',mesh('domes',v,f,M['brick'],True))
    # small neighbourhood mosques
    # caravan outside and people on the road
    dk=donkey(M,0,0,0)
    for i in range(9): walker(dk,-.4+R.uniform(-.7,.7),-9-i*4.6,0,1,.9,i)
    for i in range(40): walker(men[R.randrange(7)] if R.random()<.8 else wom[R.randrange(2)],R.uniform(-3,3)*(1+(i%5)*.5),R.uniform(-58,60) ,R.uniform(-.1,.1),R.choice([-1,1]),R.uniform(.7,1.1),i)
    for i in range(8): obj('ot',(pop+mul)[R.randrange(5)],(R.choice([-1,1])*R.uniform(16,60),R.uniform(-44,-14),0),R.random()*6,(1,1,1))
    boxobj('hut',9.8,-9,-.2,14.6,-4.4,3.1,M['mud2'],.1)
    boxobj('moatL',-150,-13.5,-.2,-7,-9.5,.5,M['water']);boxobj('moatR',7,-13.5,-.2,150,-9.5,.5,M['water'])
    for sx in(-1,1):
        for yy in(-14.2,-8.9): mudblock('bk',sx*78.5,yy,143.5,1.7,.95,M['ground'],seed=int(yy)+sx,res=1.2,wob=.22,taper=.5)
    for i,(x,y) in enumerate([(-28,58),(22,92),(-70,120),(62,130),(-12,150),(95,230),(-120,250),(20,300)]): smoke((x,y,3),13+y*.04,20+y*.05,.5,(.66,.67,.70),seed=i+2)
    def cam_at(t): aim(cam,(-16+1.6*t,-55+3.3*t,21+.8*t),(8+.7*t,95,-4+.9*t))
else:
    M=materials(420);world(30,-58,sun=6.0,cloud=.50);cam=camera(28);ground(M['ground'],600,.06)
    men,sit,wom=people_set(260);kukeldash(6,74,-.05,M,1.0)
    allm=men*3+wom
    # rows of open shops both sides
    for s in(-1,1):
        y=2
        while y<52:
            L=R.uniform(4.2,6.2);x=s*(9.6+.9*math.sin(y*.13));h=R.uniform(2.9,3.6)
            mudblock('shop',x+s*2.6,y+L/2,3.4,L+.1,h,M['mud' if R.random()<.5 else 'mud2'],seed=int(y*7)+(s>0),res=.6,wob=.09);boxobj('in',x+s*.83,y+.5,.6,x+s*.95,y+L-.5,2.5,M['dark'])
            mudblock('plat',x+s*.1,y+L/2,1.9,L-.4,.55,M['mud'],seed=int(y)+90,res=.45,wob=.04,taper=.05)
            v,f=[],[];
            for k in range(24): q=y+k*L/24;box(v,f,x-1.7,q,2.45+(.06 if k%2 else 0)+(.1*noise.noise(Vector((q,0,s)))),x+1.9,q+L/24*.96,2.53)
            for a in(y+.1,y+L-.1): box(v,f,x-s*1.45-.06,a-.06,0,x-s*1.45+.06,a+.06,2.5)
            obj('reed',mesh('reed',v,f,M['reed']));obj('sel',sit[R.randrange(5)],(x-s*.1,y+L*.5,.55),s*math.pi/2+R.uniform(-.4,.4))
            melons(M,x-s*.35,y+L*.24,.8,1.1,.5,16,int(y),R.choice(['melon','wmelon','fruit']));melons(M,x-s*.35,y+L*.78,.8,1.0,.5,14,int(y)+3,R.choice(['melon','fruit','melon']))
            y+=L+R.uniform(.1,.8)
    # open-air stalls
    k=0
    for x,y in((-5.3,9),(4.9,8),(-5.0,15.5),(5.4,15),(-4.2,22.5),(4.6,23),(-5.2,30),(5.3,31),(-3.9,38),(4.4,39),(0.2,46),(-6,47),(6.5,48)):
        k+=1;x+=R.uniform(-.4,.4);rot=R.uniform(-.25,.25);awning(M,x,y,R.uniform(3.2,4.4),R.uniform(2.6,3.4),R.uniform(2.3,2.8),rot,k,M['cloth'] if k%3 else M['cloth2'])
        boxobj('rug',x-1.5,y-1.1,.0,x+1.5,y+1.0,.05,M['cloth2']);melons(M,x-.6,y-.5,1.5,1.1,.05,34,k,['melon','wmelon','fruit'][k%3]);melons(M,x+.95,y-.6,.9,.9,.05,16,k+40,['fruit','melon','melon'][k%3]);obj('v',sit[k%5],(x+.2,y+.6,.05),math.pi+R.uniform(-.5,.5))
    melons(M,-2.9,4.3,2.0,1.3,0,60,77);melons(M,3.6,4.0,1.5,1.1,0,38,78,'wmelon')
    # copper cauldron over a hearth
    v,f=[],[];lathe(v,f,[(.05,.45),(.42,.55),(.60,.85),(.62,1.05),(.55,1.05),(.5,.9),(.05,.88)],n=24);obj('kazan',mesh('kazan',v,f,M['copper'],True),(1.9,12.5,0));mudblock('hearth',1.9,12.5,1.3,1.3,.6,M['mud2'],seed=5,res=.25,wob=.05)
    smoke((1.9,12.7,.9),3.4,7,.75,seed=3);smoke((-7,27,1.5),6,10,.6,seed=6);smoke((8,42,1.5),8,12,.55,seed=8);smoke((-1,60,0),30,9,.35,(.80,.73,.62),seed=1)
    ps=[]
    def free(x,y,r): return all((x-a)**2+(y-b)**2>r*r for a,b in ps)
    for i in range(64):
        for _ in range(30):
            x,y=R.uniform(-3.0,3.0),R.uniform(9,58)
            if y>42: x*=3.2
            if free(x,y,1.15) and not(.8<x<3 and 11<y<14): break
        ps.append((x,y));m=allm[R.randrange(len(allm))]
        if i%3==0: obj('st',m,(x,y,0),R.random()*6.28)
        else: walker(m,x,y,R.uniform(-.12,.12),R.choice([-1,1]),R.uniform(.45,.8),i*1.3,R.uniform(.95,1.05))
    dk=donkey(M,0,0,0);walker(dk,-1.2,17.5,.02,1,.5,0);walker(dk,.6,30,0,-1,.5,1)
    mul=[leafmesh('mul%d'%i,M['leaf2'],M['bark'],'m',i+5,15000) for i in range(2)];pop=leafmesh('pop',M['leaf'],M['bark'],'poplar',2,14000)
    for x,y,s in((-14.5,20,1.3),(14.8,33,1.4),(-13,50,1.3),(-17,40,1.2)): obj('m',mul[R.randrange(2)],(x,y,0),R.random()*6,(s,s,s))
    for x,y in((-20,62),(-23,58),(-17,66),(16.5,12),(41,60)): obj('p',pop,(x,y,0),R.random()*6,(1.2,1.2,1.05))
    stones(M['mud'],-7,7,1,24,300,(.01,.03));stones(M['reed'],-7,7,1,24,420,(.01,.028))
    def cam_at(t): aim(cam,(-1.0+.22*t,-4.6+.62*t,3.5+.10*t),(1.6,40,4.2))
os.makedirs(out,exist_ok=True);S=bpy.context.scene
wn=[m.node_tree.nodes[m['w']] for m in bpy.data.materials if 'w' in m]
if ':' in frames: a,b,c=map(int,frames.split(':'));fr=range(a,b,c)
else: fr=[int(q) for q in frames.split(',')]
for i in fr:
    p=f'{out}/{i:04d}.jpg'
    if os.path.exists(p) and ':' in frames: continue
    t=i/FPS;cam_at(t);tick_walk(t);tick_smoke(t,cam)
    for w in wn: w.inputs['W'].default_value=t*.35
    S.cycles.seed=i;S.render.filepath=p;t0=time.time();bpy.ops.render.render(write_still=True);print(which,i,'%.1fs'%(time.time()-t0),flush=True)
