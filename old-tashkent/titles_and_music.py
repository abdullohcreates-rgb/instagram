# Makes the title plates and the synthesised soundtrack in build/
import os
import numpy as np,wave
from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)));os.makedirs('build',exist_ok=True)
F='fonts/OldStandard-Regular.ttf';W,H=1920,1080;Z=1.5
def spaced(d,x,y,t,f,sp,fill,center=False):
    x,y,sp=x if center else x*Z,y*Z,sp*Z
    w=sum(d.textlength(c,font=f)+sp for c in t)-sp
    if center:x=x-w/2
    for c in t: d.text((x,y),c,font=f,fill=fill);x+=d.textlength(c,font=f)+sp
def plate(name,items,shadow=True):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    for a in items: spaced(d,*a)
    if shadow:
        a=im.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v:min(255,int(v*1.7)));s=Image.merge('RGBA',[Image.new('L',(W,H),12)]*3+[a.point(lambda v:int(v*.75))]);im=Image.alpha_composite(s,im)
    if any(k in name for k in('street','roofs','bazaar','canal')):
        yy,xx=np.mgrid[0:H,0:W];g=np.clip(1-np.hypot((xx-150*Z)/620/Z,(yy-650*Z)/210/Z),0,1);g=g*g*(3-2*g)*175
        b=np.zeros((H,W,4),'uint8');b[...,:3]=(18,13,8);b[...,3]=g.astype('uint8');im=Image.alpha_composite(Image.fromarray(b,'RGBA'),im)
    im.save('build/'+name)
fo=lambda s:ImageFont.truetype(F,int(s*Z));C=(248,241,228,255);C2=(238,226,205,255)
A='\u02bb'
plate('t_title.png',[(W/2,44,'TOSHKENT',fo(92),22,(52,34,18,255),True),(W/2,152,'1871',fo(46),10,(70,48,28,255),True)],False)
plate('t_roofs.png',[(74,566,'Ko'+A+'kaldosh madrasasi',fo(46),2.5,C),(76,628,'1871\u20131872-yillarda olingan surat asosida',fo(25),2,C2)])
plate('t_street.png',[(74,566,'Eski shahar ko'+A+'chasi',fo(46),2.5,C),(76,628,'1870-yillar',fo(25),2,C2)])
plate('t_bazaar.png',[(74,566,'Toshkent bozori',fo(46),2.5,C),(76,628,'Har hunarning o'+A+'z rastasi',fo(25),2,C2)])
plate('t_canal.png',[(74,566,'Kalkovuz kanali',fo(46),2.5,C),(76,628,'1916-yil yozi',fo(25),2,C2)])
plate('t_end.png',[(W/2,262,'Eski Toshkent',fo(66),5,C,True),(W/2,362,'\u201cTurkiston albomi\u201d suratlari (1871\u20131872) va',fo(26),2,C2,True),(W/2,400,'Yudjin Skaylerning \u201cTurkistan\u201d (1876) kitobi asosida',fo(26),2,C2,True),(W/2,640,'Surat: Library of Congress',fo(19),1.5,(170,160,145,255),True)],False)
# ---- sound: wind, low drone, sparse plucked strings (all synthesised) ----
sr=44100;T=25.0;n=int(sr*T);R=np.random.default_rng(3);t=np.arange(n)/sr
def lp(x,fc):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr);return np.fft.irfft(X/(1+(f/fc)**4),len(x))
wind=lp(R.standard_normal(n),420);wind/=abs(wind).max();wind*=.5+.35*np.sin(2*np.pi*t/7.3)+.15*np.sin(2*np.pi*t/3.1+1)
def pluck(f,d,b=.5):
    N=int(sr/f);buf=lp(R.uniform(-1,1,N*4),5200)[:N];out=np.empty(int(sr*d))
    for i in range(0,len(out),N):
        k=min(N,len(out)-i);out[i:i+k]=buf[:k];buf=.9965*(b*buf+(1-b)*np.roll(buf,1))
    return out*np.minimum(1,np.arange(len(out))/60)
D=146.83;sc=lambda s:D*2**(s/12)
mix=np.zeros(n);notes=[(1.0,0),(1.5,7),(2.4,8),(2.7,7),(3.3,5),(3.6,7),(5.0,3),(5.5,2),(6.1,0),(7.0,7),(7.5,10),(7.8,8),(8.1,7),(9.1,5),(9.4,3),(10.2,2),(11.0,3),(12.2,12),(12.8,10),(13.1,8),(13.7,7),(14.5,8),(14.8,7),(15.4,5),(16.1,3),(16.6,2),(17.6,0),(19.2,7),(19.8,3),(20.4,0)]
for a,s in notes:
    for det,g,off in((1,1,0),(1.004,.6,.018)):
        p=pluck(sc(s)*det,2.6);i=int((a+off)*sr);k=min(len(p),n-i);mix[i:i+k]+=g*p[:k]
    if s in(0,7,12): p=pluck(D/1,3);i=int(a*sr);k=min(len(p),n-i);mix[i:i+k]+=.5*p[:k]
dr=sum(np.sin(2*np.pi*D/2*h*t+.3*np.sin(2*np.pi*.11*h*t))/h**1.6 for h in(1,2,3,4))*(.75+.25*np.sin(2*np.pi*t/9))
dry=.30*mix/abs(mix).max()+.10*dr/abs(dr).max()
ir=R.standard_normal((2,int(sr*2.2)))*np.exp(-np.arange(int(sr*2.2))/(sr*.5));L=n+ir.shape[1]
st=[]
for c in ir:
    wet=np.fft.irfft(np.fft.rfft(dry,L)*np.fft.rfft(lp(c,3500),L),L)[:n];st.append(dry+.16*wet/abs(wet).max()+.13*wind)
# street murmur under the bazaar and running water under the canal
def bed(a,b,f=.5): return np.clip((t-a)/f,0,1)*np.clip((b-t)/f,0,1)
band=lambda x,lo,hi: lp(x,hi)-lp(x,lo)
mur=sum(band(R.standard_normal(n),f*.8,f*1.25)*np.clip(lp(R.standard_normal(n),3.5)*sr**.5/9,0,None) for f in(240,330,420,560,700,1100));mur/=abs(mur).max()
wat=band(R.standard_normal(n),500,3200)*(.6+.4*np.clip(lp(R.standard_normal(n),9)*sr**.5/12,-1,1))
for _ in range(260):   # drops and gurgles
    a=int(R.uniform(12.6,17.8)*sr);d=int(sr*R.uniform(.02,.07));q=np.arange(d)/sr;f0=R.uniform(420,1300);wat[a:a+d]+=abs(wat[:sr*3]).max()*.8*R.uniform(.2,1)*np.sin(2*np.pi*(f0*q+f0*3*q*q))*np.exp(-q*60)
wat/=abs(wat).max()
st=[c+.20*mur*(.25*bed(3.9,8.6)+bed(8.2,13.2))+.17*wat*bed(12.7,18.4) for c in st]
s=np.stack(st,1);env=np.minimum(1,t/1.2)*np.clip((T-t)/2.5,0,1);s=s*env[:,None];s=s/abs(s).max()*.82
w=wave.open('build/music.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((s*32767).astype('<i2').tobytes());w.close()
