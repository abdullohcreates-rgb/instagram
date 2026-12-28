"""Full frames from clean key frames: every pixel is looked up where it was in the key before and after.
usage: tween.py <keys dir> <geometry dir> <out dir> [first:last]"""
import sys,os,glob
import numpy as np,cv2,OpenEXR
from concurrent.futures import ProcessPoolExecutor
KD,GD,OD=sys.argv[1:4]
def geo(i):
    f=OpenEXR.File(f'{GD}/{i:04d}.exr',separate_channels=True);c={}
    for p in f.parts:
        for k,v in p.channels.items(): c[k]=v.pixels
    def g(n,q='XYZ'):
        for ax in(q,'RGB'):
            r=[next((v for k,v in c.items() if k.endswith(f'{n}.{a}')),None) for a in ax]
            if r[0] is not None: return np.stack(r,-1).astype(np.float64)
        raise KeyError((n,list(c)))
    z=next(v for k,v in c.items() if 'Depth' in k);ix=next(v for k,v in c.items() if 'Index' in k)
    return g('Position'),z,np.rint(ix).astype(int),g('pa'),g('pb'),dict(np.load(f'{GD}/{i:04d}.npz'))
def rays(M,f,W,H):
    x,y=np.meshgrid((np.arange(W)+.5-W/2)/W/f,-(np.arange(H)+.5-H/2)/W/f);return np.stack([x,y,-np.ones_like(x)],-1)@M[:3,:3].T
def project(P,M,f,W,H):
    q=(P-M[:3,3])@M[:3,:3];d=-q[...,2];d=np.where(np.abs(d)<1e-6,1e-6,d);return (q[...,0]/d*f*W+W/2-.5).astype('f'),(-q[...,1]/d*f*W+H/2-.5).astype('f'),d
def look(img,kd,P,M,f,sky):
    H,W=sky.shape;u,v,d=project(P,M,f,W,H);c=cv2.remap(img,u,v,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE);e=np.ones((3,3));n=dict(borderMode=cv2.BORDER_REPLICATE);c=np.clip(c,cv2.remap(cv2.erode(img,e),u,v,cv2.INTER_LINEAR,**n),cv2.remap(cv2.dilate(img,e),u,v,cv2.INTER_LINEAR,**n))
    lo=cv2.erode(kd,np.ones((3,3)));hi=cv2.dilate(kd,np.ones((3,3)));o=dict(borderMode=cv2.BORDER_CONSTANT,borderValue=-1);a=cv2.remap(lo,u,v,cv2.INTER_NEAREST,**o);b=cv2.remap(hi,u,v,cv2.INTER_NEAREST,**o)
    t=.03*d+.06;ok=np.where(sky,b>1e5,(a<d+t)&(b>d-t))&(a>=0)&(d>0);ok=cv2.erode(ok.astype('f'),np.ones((2,2)));return c,cv2.GaussianBlur(ok,(3,3),0)*ok
def patch(r,v,ix,z):
    # pixels seen in neither key take the colour of close neighbours on the same surface
    H,W=v.shape;y,x=np.nonzero(v<.35);S=np.zeros((len(y),3));N=np.full(len(y),1e-9);n=5
    for dy in range(-n,n+1):
        for dx in range(-n,n+1):
            Y=np.clip(y+dy,0,H-1);X=np.clip(x+dx,0,W-1);q=(v[Y,X]>.7)*(ix[Y,X]==ix[y,x])*np.exp(-np.abs(z[Y,X]-z[y,x])/(.02*z[y,x]+.05))*np.exp(-(dx*dx+dy*dy)/5);S+=r[Y,X]*q[:,None];N+=q
    k=np.minimum(N/.05,1)[:,None]*(1-v[y,x]/.35)[:,None];o=r.copy();o[y,x]=r[y,x]*(1-k)+S/N[:,None]*k;return o
def depth(i): P,z,ix,_,_,m=geo(i);return np.minimum(z,1e6).astype('f')
def frame(i):
    o=f'{OD}/{i:04d}.jpg'
    P,z,ix,pa,pb,m=geo(i);K=int(m['k']);a=i//K*K;b=a+K;f=float(m['f']);ka=cv2.imread(f'{KD}/{a:04d}.jpg').astype('f')
    if i==a or not os.path.exists(f'{KD}/{b:04d}.jpg'): cv2.imwrite(o,ka.astype(np.uint8),[1,96]);return
    kb=cv2.imread(f'{KD}/{b:04d}.jpg').astype('f');H,W=z.shape;sky=z>1e5;R=m['ct'][:3,3]+rays(m['ct'],f,W,H)*1e6;P=np.where(sky[...,None],R,P);A,B=P.copy(),P.copy();w=ix==999;A[w],B[w]=pa[w],pb[w]
    for j in range(len(m['rt'])):
        w=ix==j+1
        if w.any():
            T=np.linalg.inv(m['rt'][j]);h=np.c_[P[w],np.ones(w.sum())];A[w]=(h@(m['ra'][j]@T).T)[:,:3];B[w]=(h@(m['rb'][j]@T).T)[:,:3]
    x,va=look(ka,depth(a),A,m['ca'],f,sky);y,vb=look(kb,depth(b),B,m['cb'],f,sky);t=(i-a)/K;wa,wb=(1-t)*va+1e-4*(1-t),t*vb+1e-4*t;r=(x*wa[...,None]+y*wb[...,None])/(wa+wb)[...,None]
    r=patch(r,np.maximum(va,vb),ix,np.minimum(z,1e6))
    cv2.imwrite(o,np.clip(r,0,255).astype(np.uint8),[1,96])
if __name__=='__main__':
    os.makedirs(OD,exist_ok=True);cv2.setNumThreads(1);n=sorted(int(os.path.basename(p)[:4]) for p in glob.glob(GD+'/*.exr'))
    if len(sys.argv)>4: a,b=map(int,sys.argv[4].split(':'));n=[i for i in n if a<=i<b]
    with ProcessPoolExecutor(4) as e: list(e.map(frame,n))
    print(OD,len(n))
