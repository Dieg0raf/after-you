import sys; sys.path.insert(0,'.')
from f2_kit import *
def e1(n):
    init(24,exposure=.0,bloom=.45); sun=Vector((0,1,0)); stars(.55,(.3,1.1,.4)); sunlamp(sun,4.0)
    ph=lambda u:math.radians(lerp(-43.6,-38.6,u)); D=134; mid=math.radians(-41+24)
    E=globe('earth',100,earthmat(sun,11.),1440,720); E.rotation_euler=place(41,14,(0,math.sin(mid),math.cos(mid)),(-.75,.65,0)); atmo(100,sun,k=2.6)
    sundisc(sun,3500,17,900)
    c=cam(30,8,False)
    def pos(t,u): a=ph(u); return (lerp(-1.5,1.5,u),D*math.sin(a),D*math.cos(a))
    def look(t,u): a=ph(u); p=Vector(pos(t,u)); f=Vector((0,math.cos(a),-math.sin(a))); up=Vector((0,math.sin(a),math.cos(a))); e=math.radians(lerp(-47.5,-45.0,u)); return p+(f*math.cos(e)+up*math.sin(e))*50
    camrun(c,n,pos,look,None,(.0,.0006),.3)
def e2(n):
    init(24,exposure=.1,bloom=.35); sun=Vector((-.72,.70,.10)).normalized(); stars(.5,(.3,1.1,.4)); sunlamp(sun,3.0); m=earthmat(sun,10.,wave=True); E=globe('earth',100,m,1024,512); T=(0.10,-1,.12); E.rotation_euler=place(34,-88,T,(.12,.15,1)); atmo(100,sun,k=2.2)
    c=cam(42,8,False); w=m.node_tree
    def ex(t,u): w.nodes['wave'].outputs[0].default_value=lerp(.30,1.22,ease((u-.04)/.90))
    camrun(c,n,lambda t,u:(lerp(8,4,u),lerp(-268,-284,u),lerp(16,18,u)),lambda t,u:(lerp(4,2,u),0,lerp(4,2,u)),None,(0,.0004),.3); bake(n,ex,[(w,['nodes["wave"].outputs[0].default_value'])])
def craters(X,Y,rng,n,size,r0,r1):
    Z=np.zeros_like(X)
    for i in range(n):
        r=r0*(r1/r0)**(rng.random()**2.2); x,y=rng.uniform(-size/2,size/2,2); d=np.hypot(X-x,Y-y)/r; k=d<2.4; dd=d[k]; Z[k]+=r*.17*np.where(dd<1,(dd**2-1)*1.0+.24,.24*np.exp(-(dd-1)*3.2))
    return Z
def moontower(rnd,near,far,step,wid,keep=.8,road=0,clear=None):
    P=[]
    for j in range(int((far-near)/step)):
        y=near+j*step; hw=wid+y*.75
        for i in range(-int(hw/step),int(hw/step)+1):
            x=(i+.5)*step+rnd.uniform(-.06,.06)*step
            if abs(x)<road or rnd.random()>keep: continue
            if clear and math.hypot(x-clear[0],y-clear[1])<clear[2]: continue
            w=step*rnd.uniform(.34,.52); P.append((x,y+rnd.uniform(-.05,.05)*step,-3,w,w*rnd.uniform(.7,1.2),step*rnd.choice((.9,1.2,1.6,2.1,2.9))))
    return P
def t3(n,alt=False):
    init(24,exposure=.35,bloom=.35); stars(.10,(.3,1.1,.4)); rnd=random.Random(5); rng=np.random.default_rng(5); sd=Vector((-.86,-.30,.36)).normalized(); sunlamp(sd,7.5,(1,.97,.93))
    def Z(X,Y): 
        return fbm(X,Y,520,7,3,.48)*9+craters(X,Y,rng,900,5200,9,150)+np.clip((Y-2050)/600,0,2)**1.5*150*(1+.5*fbm(X,Y,380,5,9))
    m=tex('moon_01',.045,1,(.62,.61,.60),1.0); P(m).inputs['Roughness'].default_value=1; terrain('moon',5200,1300,Z,m,(0,1500,0))
    mb=mat('mono',(.010,.010,.012),.36,.3); ml=emitmat('seam',(1,.42,.10),16.); towers(moontower(rnd,560,2150,104,60,.62,52),mb,ml,rnd,1.15)
    l=[(rnd.uniform(-30,30),rnd.uniform(150,2600),rnd.uniform(5,9),(.55,.55,.55)) for _ in range(26)]
    dirE=Vector((.20,1,.20)).normalized(); se=sd; ER=170; EP=dirE*4600; E=globe('earth',ER,earthmat(se,3.),512,256,EP); E.rotation_euler=place(12,-60,-dirE,(.15,0,1)); atmo(ER,se,H=.008,k=1.6,loc=EP)
    c=cam(38 if not alt else 24,8,False); 
    if not alt: camrun(c,n,lambda t,u:(lerp(-60,-20,u),lerp(-120,90,u),lerp(150,128,u)),lambda t,u:(lerp(110,130,u),1500,lerp(205,235,u)),None,(.15,.0008),.3)
    else: camrun(c,n,lambda t,u:(0,lerp(420,1150,u),lerp(30,46,u)),lambda t,u:(lerp(0,12,u),lerp(420,1150,u)+300,lerp(60,95,u)),None,(.3,.002),1.0)
def hexmesh(P,Nr,Up,s):
    "hexagon per point; returns verts, faces"
    A=np.cross(Nr,Up); A/=np.linalg.norm(A,axis=1,keepdims=True); B=np.cross(Nr,A); an=np.arange(6)*np.pi/3; V=P[:,None]+s[:,None,None]*(np.cos(an)[None,:,None]*A[:,None]+np.sin(an)[None,:,None]*B[:,None]); return V.reshape(-1,3),np.arange(len(P)*6).reshape(-1,6)
def t4(n,alt=False):
    init(24,exposure=0,bloom=.55); stars(.35,(1.2,.3,.4)); rng=np.random.default_rng(8)
    m,t,q,o=newmat('star'); oc=nd(t,'TexCoord').outputs['Object']; g=nd(t,'NewGeometry'); mu=q.m('ABSOLUTE',q.dot(g.outputs['Normal'],g.outputs['Incoming'])); g1=q.noise(oc,1.6,8,.62,.6); g2=q.noise(oc,.35,4,.5,.4); k=q.add(q.ss(g1,.28,.72,.45,1.35),q.ss(g2,.62,.78,0.,1.2)); lim=q.add(q.mul(q.pw(mu,.7),.8),.2); v=q.val('dim',1.); col=q.mix(q.ss(q.mul(k,lim),.2,1.2),(1.,.24,.03),(1.,.66,.28)); e=nd(t,'Emission',[col,q.mul(q.mul(q.mul(q.pw(q.mul(k,lim),1.7),v),1.0),2.6)]); t.links.new(e.outputs[0],o.inputs[0]); globe('star',10,m,256,128)
    pl=light('POINT',(0,0,0),45000,(1,.70,.42),10.2); pl.visible_camera=False
    pan=mat('pan',(.02,.022,.03),.28,.75); grime(pan,.1,2.0); bands=[]
    for b in range(11):
        inc=rng.uniform(-1.3,1.3); az=rng.uniform(0,6.28); r=16.5+b*1.15; M_=np.array((Matrix.Rotation(az,3,'Z')@Matrix.Rotation(inc,3,'X'))); W=rng.uniform(.16,.34); s0=rng.uniform(.10,.20); lat=np.arange(-W*r,W*r,s0*1.80); V=[]
        for li,l in enumerate(lat):
            rr=math.sqrt(max(r*r-l*l,1)); cnt=int(2*np.pi*rr/(s0*2.08)); a=(np.arange(cnt)+.5*(li%2))*2*np.pi/cnt; keep=rng.random(cnt)<(.95-.5*abs(l)/(W*r)); V.append(np.stack([rr*np.cos(a),rr*np.sin(a),np.full(cnt,l)],1)[keep])
        V=np.concatenate(V); N=V/np.linalg.norm(V,axis=1,keepdims=True); tan=np.cross([0,0,1.],N); tan/=np.linalg.norm(tan,axis=1,keepdims=True); s=np.full(len(V),s0); 
        th=rng.uniform(1.15,1.45,len(V))[:,None]; No=N*np.cos(th)+tan*np.sin(th); th2=rng.uniform(0,.10,len(V))[:,None]; Nc=N*np.cos(th2)+tan*np.sin(th2); up=np.cross(N,tan)
        v0,F=hexmesh(V,No,up,s); v1,_=hexmesh(V,Nc,up,s); ob=npmesh(f'band{b}',v0,F,pan,None,smooth=False); ob.shape_key_add(name='Basis'); kb=ob.shape_key_add(name='shut'); kb.data.foreach_set('co',v1.astype(np.float32).ravel()); ob.matrix_world=Matrix(M_).to_4x4(); bands.append((ob,rng.choice((-1,1))*.16/(r/16)**1.5,ob.rotation_euler.copy(),Matrix(M_)))
    c=cam(34,8,False); tr=t
    def ex(tt,u):
        tr.nodes['dim'].outputs[0].default_value=1.
        for i,(ob,w,e0,M0) in enumerate(bands): ob.rotation_euler=(M0@Matrix.Rotation(w*tt*.55,3,'Z')).to_euler('XYZ',ob.rotation_euler); ob.data.shape_keys.key_blocks['shut'].value=ease((u-.12-.035*((i*7)%11)/2)/.62)
    camrun(c,n,lambda t,u:(lerp(10,14,u),lerp(-41,-38.5,u),lerp(6,8.5,u)),lambda t,u:(lerp(1.5,2.5,u),0,lerp(.3,1.2,u)),None,(.02,.0008),.3)
    bake(n,ex,[(ob,['rotation_euler']) for ob,*_ in bands]+[(ob.data.shape_keys.key_blocks['shut'].id_data,[f'key_blocks["shut"].value']) for ob,*_ in bands])
def panels(m):
    "plated hull: seams, plate-to-plate tone changes, soot streaks"
    t=m.node_tree; q=M(t); p=P(m); oc=nd(t,'TexCoord').outputs['Object']; s=nd(t,'SeparateXYZ',[oc]); an=q.mul(q.m('ARCTAN2',s.outputs[1],s.outputs[2]),9.); v=nd(t,'CombineXYZ',[s.outputs[0],an,0.]).outputs[0]
    b=nd(t,'TexBrick',{'Vector':v,'Color1':(.30,.30,.32,1),'Color2':(.60,.61,.62,1),'Mortar':(.03,.03,.035,1),'Scale':1.,'Mortar Size':.035,'Brick Width':3.1,'Row Height':1.45}); n=q.noise(oc,.5,6,.65); x=q.mix(q.ss(n,.45,.75,0.,.6),b.outputs[0],(.10,.09,.085)); t.links.new(x,p.inputs['Base Color']); t.links.new(q.add(q.mul(n,.5),.18),p.inputs['Roughness'])
    k=nd(t,'Bump',{'Strength':.5,'Distance':.08}); t.links.new(q.sub(1.,b.outputs[1]),k.inputs['Height']); t.links.new(k.outputs[0],p.inputs['Normal']); return m
def ship(win=5.):
    rnd=random.Random(3); wh=panels(mat('hull',(.46,.47,.49),.42,.15)); dk=grime(mat('dark',(.05,.052,.058),.45,.6),.15,.5); gold=mat('foil',(.75,.45,.13),.32,1.); wn=emitmat('win',(1,.66,.33),win); red=emitmat('nav',(1,.05,.02),30); rad=grime(mat('rad',(.16,.165,.175),.38,.3),.15,.12)
    root=link(bpy.data.objects.new('ship',None)); ring=link(bpy.data.objects.new('ring',None)); ring.parent=root; b=bmesh.new(); w=bmesh.new(); RR=62; NS=60
    def put(bm,start,M0):
        bm.verts.ensure_lookup_table()
        for v in bm.verts[start:]: v.co=M0@v.co
    for i in range(NS):
        a=i/NS*2*math.pi; M0=Matrix.Rotation(a,4,'X')@Matrix.Translation((0,0,RR)); L=2*math.pi*RR/NS; s=len(b.verts); box(b,(0,0,0),(15,L*.955,7.5),0,.7); box(b,(0,0,-3.0),(12,L*1.02,3.),1,0); box(b,(0,0,4.1),(9 if i%3 else 12,L*.7,1.1),1 if i%3 else 0,.2)
        if i%5==0: box(b,(0,0,4.6),(4,L*.5,3.),2,.3)
        for k in range(6): box(b,(rnd.uniform(-6,6),rnd.uniform(-.4,.4)*L,3.9),(rnd.uniform(.4,2),rnd.uniform(.4,1.6),rnd.uniform(.3,1.3)),rnd.choice((0,1)),0)
        put(b,s,M0); s=len(w.verts)
        for side in(-1,1):
            for lv in(-1.4,.9):
                for k in range(6):
                    if rnd.random()<.55: box(w,(side*7.52,(k-2.5)*L/6.6,lv),(.10,L/16,.42))
        for k in range(5):
            if rnd.random()<.35: box(w,((k-2)*2.4,0,-4.55),(.7,L*.28,.08))
        put(w,s,M0)
    for i in range(4):
        a=i*math.pi/2; s=len(b.verts); M0=Matrix.Rotation(a,4,'X'); box(b,(0,0,RR/2+3),(4.4,4.4,RR-12),0,.5)
        for k in range(9): box(b,(0,0,9+k*5.6),(5.2,5.2,.8),1,.1)
        put(b,s,M0); s=len(w.verts)
        for k in range(9): box(w,(2.24,0,11.5+k*5.6),(.08,.35,.8))
        put(w,s,M0)
    o1=obj('ringhull',b,[wh,dk,gold]); o2=obj('ringwin',w,[wn]); o1.parent=o2.parent=ring
    b=bmesh.new()
    def cyl(x0,x1,r0,r1,mi,seg=96,y=0,z=0):
        s=len(b.faces); bmesh.ops.create_cone(b,cap_ends=True,segments=seg,radius1=r0,radius2=r1,depth=abs(x1-x0),matrix=Matrix.Translation(((x0+x1)/2,y,z))@Matrix.Rotation(math.pi/2,4,'Y')); b.faces.ensure_lookup_table()
        for f in b.faces[s:]: f.material_index=mi
    cyl(-14,20,9,9,0); cyl(20,30,9,4.5,0); cyl(30,42,4.5,4.5,1); cyl(42,46,5.6,3.2,0); cyl(-22,-14,6,9,1)
    for k in range(4): cyl(-12+k*8,-10+k*8,9.4,9.4,1)
    # truss spine
    for sy in(-1,1):
        for sz in(-1,1): box(b,(-88,sy*3.4,sz*3.4),(134,.6,.6),1)
    for k in range(23):
        x=-24-k*5.8; box(b,(x,0,3.4),(.4,7,.4),1); box(b,(x,0,-3.4),(.4,7,.4),1); box(b,(x,3.4,0),(.4,.4,7),1); box(b,(x,-3.4,0),(.4,.4,7),1)
        s=len(b.verts); box(b,(0,0,0),(8.6,.35,.35),1); b.verts.ensure_lookup_table(); M0=Matrix.Translation((x-2.9,3.4,0))@Matrix.Rotation(math.radians(48 if k%2 else -48),4,'Y')
        for v in b.verts[s:]: v.co=M0@v.co
    for k in range(4):
        for i in range(6): a=i*math.pi/3+k*.52; x=-48-k*19; r=11.; s=len(b.faces); bmesh.ops.create_uvsphere(b,u_segments=24,v_segments=14,radius=5.6,matrix=Matrix.Translation((x,r*math.cos(a),r*math.sin(a)))@Matrix.Diagonal((1.45,1,1,1))); b.faces.ensure_lookup_table(); [setattr(f,'material_index',2 if k==1 else 0) or setattr(f,'smooth',True) for f in b.faces[s:]]
    for sg in(-1,1):
        for k in range(5): box(b,(-34-k*21,0,sg*37),(17,.5,40),3,.05); box(b,(-34-k*21,0,sg*18),(1.,1.,30),1)
    cyl(-160,-152,15,12,1); 
    for i in range(5):
        a=i*2*math.pi/5; y,z=9.5*math.cos(a),9.5*math.sin(a); cyl(-184,-160,6.2,2.2,1,32,y,z)
    cyl(-184,-160,6.2,2.2,1)
    o3=obj('spine',b,[wh,dk,gold,rad]); o3.parent=root
    for f in o3.data.polygons:
        if f.center.x<-151.5: f.material_index=1
    b=bmesh.new()
    for x,y,z in((46.5,0,0),(-14,0,9.6),(-150,0,15),(-34,0,58),(-34,0,-58)): bmesh.ops.create_icosphere(b,subdivisions=1,radius=.45,matrix=Matrix.Translation((x,y,z)))
    w=obj('nav',b,[red]); w.parent=root; fl=bmesh.new()
    for i in range(6):
        a=i*2*math.pi/5; y,z=(9.5*math.cos(a),9.5*math.sin(a)) if i<5 else(0,0); bmesh.ops.create_circle(fl,cap_ends=True,segments=32,radius=5.6,matrix=Matrix.Translation((-184.15,y,z))@Matrix.Rotation(-math.pi/2,4,'Y'))
    fm,ft,fq,fo=newmat('burn'); fv=fq.val('burn',0.); fe=nd(ft,'Emission',[(.45,.65,1.,1),fq.mul(fv,60.)]); ft.links.new(fe.outputs[0],fo.inputs[0]); fl=obj('burn',fl,[fm]); fl.parent=root; return root,ring,ft
def saturn(R0,loc,sun,tilt):
    m,t,q,o=newmat('sat'); uv=nd(t,'TexCoord').outputs['UV']; p=nd(t,'BsdfPrincipled'); t.links.new(q.mix(1.,q.img(f'{R}/space/saturn.jpg',vec=uv).outputs[0],(1.,.92,.80),'MULTIPLY'),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.9; t.links.new(p.outputs[0],o.inputs[0]); s=globe('saturn',R0,m,512,256,loc); s.rotation_euler=tilt
    m,t,q,o=newmat('rings'); oc=nd(t,'TexCoord').outputs['Object']; r=nd(t,'VectorMath',[oc],operation='LENGTH').outputs['Value']; u=q.div(q.sub(r,1.235*R0),(2.27-1.235)*R0); v=nd(t,'CombineXYZ',[u,.5,0.]).outputs[0]; im=q.img(f'{R}/space/ring.png',vec=v,ext='CLIP'); n1=nd(t,'TexNoise',{'Vector':nd(t,'CombineXYZ',[q.mul(u,1.),0.,0.]).outputs[0],'Scale':220.,'Detail':4.}).outputs[0]
    al=q.mul(im.outputs[1],q.ss(n1,.25,.65,.55,1.)); d=nd(t,'BsdfDiffuse',[q.mix(1.,im.outputs[0],(1.,.93,.84),'MULTIPLY')]); tl=nd(t,'BsdfTranslucent',[q.mix(1.,im.outputs[0],(1.,.93,.84),'MULTIPLY')]); a=nd(t,'MixShader',[.45,d.outputs[0],tl.outputs[0]]); x=nd(t,'MixShader',[q.m('MINIMUM',q.mul(al,1.15),1.),nd(t,'BsdfTransparent').outputs[0],a.outputs[0]]); t.links.new(x.outputs[0],o.inputs[0])
    k=720; an=np.linspace(0,2*np.pi,k+1); V=np.concatenate([np.stack([rr*R0*np.cos(an),rr*R0*np.sin(an),0*an],1) for rr in(1.235,2.27)]); i=np.arange(k); g=npmesh('rings',V,np.stack([i,i+1,i+k+2,i+k+1],1),m,None,loc); g.rotation_euler=tilt
def h3(n,alt=False):
    init(28,exposure=.15,bloom=.35); stars(.45,(1.2,.3,.4)); sun=Vector((-.80,-.30,.36)).normalized(); sunlamp(sun,5.2,(1,.96,.90),.004); saturn(5200,(-5200,15800,600),sun,(.30,.24,.5)); root,ring,ft=ship(); root.rotation_euler=(0,0,math.radians(-14)); light('AREA',(200,-500,-200),2.2e5,(.95,.78,.55),400,(math.radians(100),0,0))
    def ex(t,u): root.location=(lerp(-30,45,u),lerp(0,18,u),0); ring.rotation_euler=(t*.16,0,0); ft.nodes['burn'].outputs[0].default_value=0. if not alt else ease((u-.18)/.12)*(1+.06*math.sin(t*50))
    if not alt: c=cam(38,8,False); c.data.clip_end=1e5; camrun(c,n,lambda t,u:(lerp(205,160,u),lerp(-235,-205,u),lerp(20,48,u)),lambda t,u:(lerp(-35,-20,u),lerp(20,26,u),lerp(14,6,u)),None,(.10,.0008),.3)
    else: c=cam(26,8,False); c.data.clip_end=1e5; camrun(c,n,lambda t,u:(lerp(-232,-236,u),lerp(-52,-60,u),lerp(-14,-16,u)),lambda t,u:(-120,20,lerp(4,8,u)),None,(.35,.004),3.)
    bake(n,ex,[(root,['location']),(ring,['rotation_euler']),(ft,['nodes["burn"].outputs[0].default_value'])])
SH=dict(e1=(e1,216),e2=(e2,108),t3=(t3,120),t4=(t4,132),h3=(h3,144),h3b=(lambda n:h3(n,True),40),t3b=(lambda n:t3(n,True),40))
def main(SH):
    import time
    a=sys.argv[sys.argv.index('--')+1:]; fn,n=SH[a[0]]; T=time.time(); fn(n); print('BUILT',a[0],round(time.time()-T,1),flush=True)
    if a[1]=='all':
        if len(a)>2: common.S.cycles.samples=int(a[2])
        go(n,a[0])
    else:
        for f in a[1:]: T=time.time(); go(n,a[0],[int(f)]); print('FRAME',a[0],f,round(time.time()-T,1),flush=True)
if __name__=='__main__': main(SH)
