# black hole (Schwarzschild geodesics) and galaxy (star splatting), pure numpy
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import numpy as np,cv2,sys,math,time
from scipy.ndimage import gaussian_filter
cv2.setNumThreads(2)
W,H=1440,604
def tone(x,k=1.0): x=np.maximum(x*k,0); y=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); return np.clip(y,0,1)**(1/2.2)   # filmic
def out(img,p): os.makedirs(os.path.dirname(p),exist_ok=True); cv2.imwrite(p,(np.clip(img[...,::-1],0,1)*65535).astype(np.uint16),[cv2.IMWRITE_PNG_COMPRESSION,2])
def bloom(x,s=((3,.10),(12,.09),(45,.09),(130,.07))):
    o=x.copy()
    for a,b in s:
        k=max(1,int(a/4)); y=cv2.resize(x,(x.shape[1]//k,x.shape[0]//k),interpolation=cv2.INTER_AREA); y=cv2.GaussianBlur(y,(0,0),a/k); o+=b*cv2.resize(y,(x.shape[1],x.shape[0]),interpolation=cv2.INTER_LINEAR)
    return o
def look1(T,u,v):
    n=len(u); W=8192; p=(-n)%W; q=lambda x:np.pad(x.astype(np.float32),(0,p)).reshape(-1,W)
    return cv2.remap(T,q(u),q(v),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).ravel()[:n]
_st=None
def stars():
    global _st
    if _st is None:
        if not os.path.exists('cache/stars4k.npy'):
            s=cv2.imread('space/stars.exr',cv2.IMREAD_UNCHANGED)[...,:3][...,::-1].astype(np.float32); s=cv2.resize(s,(8192,4096),interpolation=cv2.INTER_AREA); np.save('cache/stars4k.npy',s.astype(np.float16))
        _st=np.load('cache/stars4k.npy').astype(np.float32)
    return _st
def sky(d):
    s=stars(); u=((np.arctan2(d[...,1],d[...,0])/(2*np.pi)+.5)%1)*(s.shape[1]-1); v=(np.arccos(np.clip(d[...,2],-1,1))/np.pi)*(s.shape[0]-1)
    u=np.asarray(u,np.float32); v=np.asarray(v,np.float32); sh=u.shape; n=u.size; W=8192; p=(-n)%W
    q=lambda x:np.pad(x.ravel(),(0,p)).reshape(-1,W)
    return cv2.remap(s,q(u),q(v),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).reshape(-1,3)[:n].reshape(*sh,3)
# ------------------------------------------------------------- black hole. rs=1
SS=1.6; BW,BH=int(W*SS),int(H*SS)
def trace():
    f='cache/bh.npz'
    if os.path.exists(f): return np.load(f)
    inc=math.radians(83.5); D=26.0; fov=24; cam=np.array([D*math.sin(inc),0,D*math.cos(inc)]); fw=-cam/D; right=np.array([0,1,0.]); up=np.cross(right,fw)*1.0
    if up[2]<0: up=-up
    a=fov/36/2; X,Y=np.meshgrid(np.linspace(-1,1,BW),np.linspace(1,-1,BH)*BH/BW); k=36/(2*33)
    d=fw[None,None]+X[...,None]*k*right+Y[...,None]*k*up; d/=np.linalg.norm(d,axis=-1,keepdims=True); d=d.reshape(-1,3).astype(np.float32); p=np.repeat(cam[None].astype(np.float32),len(d),0)
    h2=(np.cross(p,d)**2).sum(1); n=len(d); hitR=np.zeros((3,n),np.float32); hitP=np.zeros((3,n),np.float32); hitD=np.zeros((3,n,3),np.float32); cnt=np.zeros(n,np.int8); esc=np.zeros((n,3),np.float32); state=np.zeros(n,np.int8); idx=np.arange(n)
    for it in range(900):
        r=np.sqrt((p**2).sum(1)); dt=np.clip(.055*r,.02,1.2)[:,None]
        ac=lambda q:-1.5*h2[idx][:,None]*q/((q**2).sum(1)**2.5)[:,None]
        a1=ac(p); d2=d+a1*dt*.5; pn=p+d2*dt; dn=d2+ac(pn)*dt*.5
        c=(p[:,2]*pn[:,2]<0)
        if c.any():
            t=(p[c,2]/(p[c,2]-pn[c,2]))[:,None]; q=p[c]+(pn[c]-p[c])*t; rr=np.sqrt((q**2).sum(1)); ii=idx[c]; ok=(rr>2.6)&(rr<13.5)&(cnt[ii]<3); jj=ii[ok]; hitR[cnt[jj],jj]=rr[ok]; hitP[cnt[jj],jj]=np.arctan2(q[ok,1],q[ok,0]); dd=dn[c][ok]; hitD[cnt[jj],jj]=dd/np.linalg.norm(dd,axis=1,keepdims=True); cnt[jj]+=1
        p,d=pn,dn; r=np.sqrt((p**2).sum(1)); cap=r<1.02; far=(r>34)&((p*d).sum(1)>0); 
        esc[idx[far]]=d[far]/np.linalg.norm(d[far],axis=1,keepdims=True); state[idx[far]]=1; state[idx[cap]]=2; k_=~(cap|far); p,d,idx=p[k_],d[k_],idx[k_]
        if len(idx)==0: break
    print('traced',it,len(idx)); np.savez(f,R=hitR,P=hitP,D=hitD,E=esc,S=state,C=cnt); return np.load(f)
def disktex():
    r=np.random.default_rng(4); A=2048; B=512; o=np.zeros((B,A),np.float32)
    for sa,sr,w in((60,3,1),(26,1.6,.8),(10,1.0,.6),(4,.8,.45),(150,7,.9)): n=gaussian_filter(r.standard_normal((B,A)),(sr*2.0,sa),mode=('nearest','wrap')); o+=w*n/n.std()
    return ((o-o.mean())/o.std()).astype(np.float32)
_b={}
def bh(fr,n,path='frames/bh'):
    if not _b: z=trace(); _b.update({k:z[k] for k in z.files}); _b['T']=disktex()
    t=fr/24; img=np.zeros((BH*BW,3),np.float32); sk=(_b['S']==1); s=np.zeros_like(img); s[sk]=sky(_b['E'][sk][None])[0]; trans=np.ones(BH*BW,np.float32)
    T=_b['T']; col=np.zeros_like(img)
    for i in range(3):
        m=np.nonzero(_b['C']>i)[0]
        if len(m)==0: continue
        r=_b['R'][i,m]; ph=_b['P'][i,m]; om=.95*r**-1.5*2.4; den=0
        per=9.0
        for q in(0,.5): # two phases cross-faded so the shear never winds up
            a=((t/per+q)%1); w=1-abs(2*a-1); u=((ph-om*(a*per-per/2)+q*3.1)/(2*np.pi)%1)*(T.shape[1]-1); v=(np.log(r/2.6)/np.log(13.5/2.6))*(T.shape[0]-1)
            den=den+w*look1(T,u,v)
        g=np.clip(.62+.30*den,0.02,2.2)**1.5; edge=np.clip((r-2.75)/.55,0,1)**1.2*np.clip((13.4-r)/6.5,0,1)**1.4
        v=np.sqrt(.5/np.maximum(r-1,1.2)); vd=np.stack([-np.sin(ph),np.cos(ph)],1)*v[:,None]; cs=-(vd*_b['D'][i,m][:,:2]).sum(1); gf=np.sqrt(np.clip(1-1.5/r,.05,1))/(1+ -cs*.80); 
        br=g*edge*(3.0/r)**1.9*np.clip(gf,.2,2.2)**3.0*9.0; tem=np.clip((3.2/r)**.55*gf,.25,1.6)
        c=np.stack([np.ones_like(tem),np.clip(.16+.50*tem,0,1.1)**1.25,np.clip(-.16+.52*tem,0.02,1.2)**1.5],1); al=np.clip(g*edge*1.35,0,.97)
        col[m]+=trans[m][:,None]*c*br[:,None]; trans[m]*=1-al
    img=col+s*trans[:,None]*1.6; img=img.reshape(BH,BW,3)
    u=fr/n; z=1.0+.20*u; rot=lerp(-7,-3.5,u); M=cv2.getRotationMatrix2D((BW/2,BH/2),rot,z*1.30); img=cv2.warpAffine(img,M,(BW,BH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); img=cv2.resize(img,(W,H),interpolation=cv2.INTER_AREA)
    out(tone(bloom(img),.62),f'{path}/f_{fr:04d}.png')
def lerp(a,b,t): return a+(b-a)*t
# ------------------------------------------------------------- galaxy (units: kpc)
_g={}
def fract(rng,s0,n=1024):
    o=np.zeros((n,n),np.float32)
    for i in range(6):
        a=gaussian_filter(rng.standard_normal((n,n)),s0/2**i,mode='wrap'); o+=a/a.std()*.62**i
    return (o/o.std()).astype(np.float32)
def build():
    r=np.random.default_rng(12); L=[]; F=[fract(r,40) for _ in range(4)]
    def at(f,P): return f[np.clip((P[:,1]+20)/40*1023,0,1023).astype(int),np.clip((P[:,0]+20)/40*1023,0,1023).astype(int)]
    def warp(P,a=.17):
        q=P.copy(); k=a*np.clip(np.hypot(P[:,0],P[:,1])/5,.15,1.3); q[:,0]+=k*at(F[0],P); q[:,1]+=k*at(F[1],P); return q
    def arm(n,w,z,off=0,rmin=2.6,rmax=16,p=.225):
        R=rmin+(rmax-rmin)*r.beta(1.15,2.0,n); k=r.integers(0,4,n); wt=np.where(k%2==0,1,.62); keep=r.random(n)<wt; R,k=R[keep],k[keep]; th=np.log(R/2.6)/p+k*np.pi/2+off+r.normal(0,1,len(R))*w/np.sqrt(R)*1.0; th+=.13*np.sin(R*1.9+k)+.06*np.sin(R*5+k*2); return np.stack([R*np.cos(th),R*np.sin(th),r.normal(0,z,len(R))],1),R
    def add(P,c,b,wp=1):
        if wp: b=b*np.exp(.50*at(F[2],P)); P=warp(P)
        L.append((P.astype(np.float32),np.broadcast_to(np.asarray(c,np.float32),(len(P),3)).copy(),b.astype(np.float32)))
    n=1500000; R=r.exponential(3.4,n); th=r.uniform(0,2*np.pi,n); add(np.stack([R*np.cos(th),R*np.sin(th),r.normal(0,.20,n)],1),(1,.80,.60),.40*r.lognormal(0,.7,n))
    P,R=arm(1700000,.80,.09); add(P,(.62,.76,1.0),.40*r.lognormal(0,.95,len(P)))
    P,R=arm(600000,.36,.055,.05); add(P,(.50,.70,1.0),.62*r.lognormal(0,1.1,len(P)))
    # clustered HII regions
    P,R=arm(3000,.42,.04,.03); reps=r.integers(8,60,len(P)); Q=np.repeat(P,reps,0)+r.normal(0,.045,(reps.sum(),3)); add(Q,(1,.34,.46),.85*r.lognormal(0,.6,len(Q)))
    P,R=arm(4600,.50,.05,.06); reps=r.integers(5,50,len(P)); Q=np.repeat(P,reps,0)+r.normal(0,.05,(reps.sum(),3)); add(Q,(.55,.74,1.0),1.1*r.lognormal(0,.7,len(Q)))
    n=700000; q=r.normal(0,1,(n,3))*np.array([1.0,.62,.50])*r.exponential(.85,n)[:,None]; a=.5; q[:,:2]=q[:,:2]@np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]]); add(q,(1,.70,.40),.13*r.lognormal(0,.5,n),0)
    n=60000; q=r.normal(0,1,(n,3))*r.exponential(6,n)[:,None]; add(q,(1,.9,.78),.25*r.lognormal(0,.8,n),0)
    P=np.concatenate([a for a,_,_ in L]); C=np.concatenate([b*c[:,None] for _,b,c in L]); D,R=arm(1000000,.34,.045,-.20,1.6,14.5); D=np.concatenate([D,arm(700000,.95,.05,-.10,1.6,13)[0]]); cl=np.sin(D[:,0]*3.1+np.sin(D[:,1]*2.3)*2)*np.sin(D[:,1]*2.7+1+np.sin(D[:,0]*1.9)*2); D=D[r.random(len(D))<np.clip((np.hypot(D[:,0],D[:,1])-1.2)/3.2,0,1)**1.3]; cl=np.sin(D[:,0]*3.1+np.sin(D[:,1]*2.3)*2)*np.sin(D[:,1]*2.7+1+np.sin(D[:,0]*1.9)*2); D=warp(D[(at(F[3],D)+.4*cl+r.normal(0,1.25,len(D)))>.15],.20)
    _g.update(P=P,C=C.astype(np.float32),D=D.astype(np.float32)); 
def proj(P,cam,tgt,mm,roll):
    f=tgt-cam; f/=np.linalg.norm(f); rt=np.cross(f,[0,0,1]); rt/=np.linalg.norm(rt); up=np.cross(rt,f); c,s=math.cos(roll),math.sin(roll); rt,up=rt*c+up*s,up*c-rt*s
    q=P-cam.astype(np.float32); z=q@f.astype(np.float32); x=q@rt.astype(np.float32); y=q@up.astype(np.float32); k=mm/36*W; ok=z>.15; return np.where(ok,x/np.maximum(z,.15)*k+W/2,-9),np.where(ok,-y/np.maximum(z,.15)*k+H/2,-9),z
def splat(x,y,w,S=1):
    WW,HH=W//S,H//S; x=x/S-.5; y=y/S-.5; ix=np.floor(x).astype(np.int32); iy=np.floor(y).astype(np.int32); fx=x-ix; fy=y-iy; ok=(ix>=0)&(iy>=0)&(ix<WW-1)&(iy<HH-1); ix,iy,fx,fy=ix[ok],iy[ok],fx[ok],fy[ok]; w=w[ok]; o=np.zeros((HH*WW,w.shape[1]),np.float32)
    for dx,dy,a in((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):
        j=(iy+dy)*WW+ix+dx
        for c in range(w.shape[1]): o[:,c]+=np.bincount(j,weights=w[:,c]*a,minlength=HH*WW).astype(np.float32)
    return o.reshape(HH,WW,-1)
SUN=np.array([6.4,-5.0,.02])
def smooth(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def gal(fr,n,path='frames/gal'):
    if not _g: build()
    u=fr/n; e=smooth(u); an=lerp(-1.05,-.52,u); D=lerp(17.5,25.5,e); el=lerp(.20,.62,e); cam=np.array([D*math.cos(an)*math.cos(el),D*math.sin(an)*math.cos(el),D*math.sin(el)]); tgt=np.array([lerp(1.6,.2,e),lerp(-1.4,-.3,e),0.]); mm=lerp(30,31,u); roll=lerp(.16,.05,e)
    x,y,z=proj(_g['P'],cam,tgt,mm,roll); at=np.minimum((21/np.maximum(z,.6))**2,30)[:,None]; C=_g['C']*at
    # one message, leaving home at the speed of light
    d=np.linalg.norm(_g['P']-SUN.astype(np.float32),axis=1); rad=lerp(.15,5.2,smooth((u-.10)/.95)); ring=np.exp(-((d-rad)/.10)**2)+.10*(d<rad)*np.exp(-np.clip(rad-d,0,40)/.9); k=smooth((u-.08)/.08); C=C*(1+0*ring[:,None])+ring[:,None]*k*np.array([1.0,.50,.14],np.float32)*2.6*at
    im=splat(x,y,C)
    dx,dy,dz=proj(_g['D'],cam,tgt,mm,roll); tau=splat(dx,dy,np.minimum((21/np.maximum(dz,.6))**2,12)[:,None].astype(np.float32),2)[...,0]; tau=cv2.resize(cv2.GaussianBlur(tau,(0,0),1.1),(W,H),interpolation=cv2.INTER_CUBIC)*.34; tau=np.clip(tau,0,3.2)[...,None]; soft=cv2.GaussianBlur(im,(0,0),1.0)*.55+im*.30+cv2.GaussianBlur(im,(0,0),5)*.40
    ext=np.exp(-tau*np.array([.62,.86,1.12],np.float32)); im=soft*(.16+.84*ext)
    f=tgt-cam; f/=np.linalg.norm(f); rt=np.cross(f,[0,0,1]); rt/=np.linalg.norm(rt); up=np.cross(rt,f); c,s=math.cos(roll),math.sin(roll); rt,up=rt*c+up*s,up*c-rt*s; X,Y=np.meshgrid((np.arange(W)-W/2)/(mm/36*W),-(np.arange(H)-H/2)/(mm/36*W)); dr=f+X[...,None]*rt+Y[...,None]*up; dr/=np.linalg.norm(dr,axis=-1,keepdims=True)
    M=np.array([[.36,.48,-.8],[-.8,.6,0],[.48,.64,.6]]); bg=sky(dr@M); im=im*.060+np.clip(bg-.035,0,3)*.35
    out(tone(bloom(im,((2,.10),(9,.10),(36,.12),(120,.08))),1.0),f'{path}/f_{fr:04d}.png')
N=dict(bh=156,gal=216)
if __name__=='__main__':
    k=sys.argv[1]; fn=globals()[k]
    if sys.argv[2]=='all':
        from multiprocessing import Pool
        if k=='bh': trace()
        stars(); jobs=[(f,N[k]) for f in range(1,N[k]+1) if not os.path.exists(f'frames/{k}/f_{f:04d}.png')]
        with Pool(int(sys.argv[3])) as p: p.starmap(fn,jobs,chunksize=4)
        print('done',k,len(jobs))
    else:
        for f in sys.argv[2:]: t=time.time(); fn(int(f),N[k],'stills/'+k); print(k,f,round(time.time()-t,1),flush=True)
