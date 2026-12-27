import sys; sys.path.insert(0,'.')
from f2_kit import *
from f2_a import main,craters
def skyworld(sun,zen,hor,glow,gk=6.,gp=24.,st=1.,stars_=0.,hp=2.6):
    "painted atmosphere: horizon to zenith, plus forward-scattered glow round the sun"
    t=S_().world.node_tree; q=M(t); b=bgnode(); d=nd(t,'TexCoord').outputs['Generated']; z=nd(t,'SeparateXYZ',[d]).outputs[2]; k=q.pw(q.m('MAXIMUM',q.sub(1.,q.m('ABSOLUTE',z)),0.),hp); c=q.mix(k,zen,hor); s=q.m('MAXIMUM',q.dot(d,tuple(sun)),0.); g=q.add(q.mul(q.pw(s,gp),.55),q.add(q.mul(q.pw(s,gp*14),1.4),q.mul(q.pw(s,4.),.035))); gl=nd(t,'VectorMath',{0:glow,'Scale':q.mul(g,gk)},operation='SCALE').outputs[0]; r=nd(t,'VectorMath',[c,gl],operation='ADD').outputs[0]
    n=q.noise(nd(t,'VectorMath',[d,(1.,1.,7.)],operation='MULTIPLY').outputs[0],2.2,7,.6,.4); r=nd(t,'VectorMath',{0:r,'Scale':q.ss(n,.3,.7,.86,1.14)},operation='SCALE').outputs[0]; t.links.new(r,b.inputs[0]); b.inputs[1].default_value=st
def rover(loc,rot,tilt=0):
    "Perseverance with the mast raised; returns root and a function that turns the head"
    e,d=imp('rover'); S_().frame_set(240); bpy.context.view_layer.update(); mw={o:o.matrix_world.copy() for o in d.values()}
    for o in d.values(): o.animation_data_clear(); o.parent=None
    bpy.context.view_layer.update()
    for o,m in mw.items(): o.matrix_world=m; o.parent=e
    S_().frame_set(1); names=('top','Cylinder.002','head','lens','Mastcam_Z_cams','NavCams','microphones.001'); piv=mw[d['top']].translation.copy(); hp=mw[d['head']].translation.copy(); hd=link(bpy.data.objects.new('pan',None)); hd.parent=e; hd.location=(piv.x,piv.y,hp.z)
    for k in names: o=d[k]; o.parent=hd; o.matrix_parent_inverse=Matrix.Translation(-Vector((piv.x,piv.y,hp.z)))
    bc=lambda o:sum((mw[o]@Vector(c) for c in o.bound_box),Vector())/8
    f=bc(d['Mastcam_Z_cams'])-bc(d['head']); hd['front']=math.atan2(f.y,f.x); print('NOTE head front deg',round(math.degrees(hd['front']),1),[round(v,3) for v in f]); e.location=loc; e.rotation_euler=(tilt,0,rot); return e,hd,d
def gaze(e,hd,target):
    "pan angle that points the cameras at a world position"
    p=Matrix.LocRotScale(e.location,e.rotation_euler,None)@hd.location; v=Vector(target)-p; a=math.atan2(v.y,v.x)-e.rotation_euler.z-hd['front']; return (a+math.pi)%(2*math.pi)-math.pi
def z2(loc,rot):
    e,d=imp('z2'); e.location=loc; e.rotation_euler=(0,0,rot); return e,d
def dustparts(n,box_,rnd,size,m):
    pts=[(rnd.uniform(*box_[0]),rnd.uniform(*box_[1]),rnd.uniform(*box_[2]),(size*rnd.uniform(.5,1.6),)*3) for _ in range(n)]; return scatter('dust',pts,m)
def rocks(names,n,area,rnd,Zf,s0,s1,avoid=None,m=None):
    for nm in names:
        e,o=lib(nm); e.location=(0,0,-500); lod=[q for q in o if q.name.endswith('LOD1')] or o[:1]
        for q in o:
            q.hide_render=True
        for i in range(n):
            x,y=rnd.uniform(*area[0]),rnd.uniform(*area[1])
            if avoid and avoid(x,y): continue
            s=s0*(s1/s0)**(rnd.random()**2.6); k=inst(lod,(x,y,float(Zf(np.array([[x]]),np.array([[y]]))[0,0])-.05*s),(rnd.uniform(-.2,.2),rnd.uniform(-.2,.2),rnd.uniform(0,6.3)),s)
            if m:
                for c in k.children: c.data=c.data.copy() if c.data.users<0 else c.data; 
MARS=(.34,.20,.115)
def mars(rnd,sun,hz=(.47,.31,.21),tint=(1.0,.80,.66),pad=None):
    Z=lambda X,Y: fbm(X,Y,60,6,21,.46)*.55*np.clip(np.hypot(X,Y-6)/26,.05,1)+np.clip((np.hypot(X,Y)-260)/500,0,2)**1.4*26*(1+.6*fbm(X,Y,190,6,9))
    mic=lambda X,Y:fbm(X,Y,1.6,4,5)*.035; Nr=(lambda X,Y:Z(X,Y)+mic(X,Y)+.03) if pad is None else (lambda X,Y:pad(X,Y,Z(X,Y)+mic(X,Y)+.03,mic(X,Y))) # pad: ground levelled to meet wheels and boots
    g=hazed(tex('red_sand',.32,1,tint,1.0),hz,900,.92); terrain('mars',2600,1200,Z,g,(0,0,0)); g2=hazed(tex('red_sand',.32,1,tint,1.0),hz,900,.92); terrain('near',60,700,Nr,g2,(0,0,0)); return Z if pad is None else Nr
SS=lambda x,a,b:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def h1(n):
    init(32,exposure=.35,bloom=.3); rnd=random.Random(9); sun=Vector((-.30,1,.115)).normalized(); skyworld(sun,(.20,.13,.10),(.62,.40,.25),(.55,.72,1.),3.0,30.,.75); sunlamp(sun,3.4,(1,.86,.74),.02); Z=mars(rnd,sun,pad=lambda X,Y,z,m:(lambda k:z*(1-k)+(.072+m*.35)*k)(1-SS(np.hypot(X+.6,Y-12.9),3.6,7.)))
    wh=grime(mat('rib',(.66,.67,.68),.38,.2),.12,4); dk=grime(mat('deck',(.10,.105,.11),.55,.4),.2,5,.3); gl,t,q,o=newmat('glass'); fr=nd(t,'Fresnel',[1.35]).outputs[0]; dirt=q.noise(nd(t,'TexCoord').outputs['Object'],.9,8,.65); t.links.new(nd(t,'MixShader',[q.add(q.mul(fr,.75),q.ss(dirt,.55,.85,0.,.10)),nd(t,'BsdfTransparent').outputs[0],nd(t,'BsdfGlossy',[(.9,.92,.95,1),.05]).outputs[0]]).outputs[0],o.inputs[0])
    R0=3.6; Y0,Y1=-13,5.5; b=bmesh.new(); NA=22
    def arch(y,w,d):
        for i in range(NA):
            a=math.pi*(i+.5)/NA; s=len(b.verts); box(b,(0,0,0),(d,w,math.pi*R0/NA*1.04),0,.01); b.verts.ensure_lookup_table(); M0=Matrix.Translation((R0*math.cos(a),y,R0*math.sin(a)))@Matrix.Rotation(-a,4,'Y')
            for v in b.verts[s:]: v.co=M0@v.co
    ys=[Y0+i*1.85 for i in range(11)]; [arch(y,.11,.20) for y in ys]
    for i in range(1,8): a=math.pi*i/8; box(b,(R0*math.cos(a),(Y0+Y1)/2,R0*math.sin(a)),(.05,Y1-Y0,.05))
    for x in(-2.2,-.75,.75,2.2): h=math.sqrt(R0*R0-x*x); box(b,(x,Y1,h/2),(.07,.10,h))
    box(b,(0,Y1,1.05),(2*math.sqrt(R0*R0-1.1),.08,.06)); box(b,(0,Y1,2.35),(2*math.sqrt(R0*R0-5.5),.08,.06)); obj('ribs',b,[wh])
    an=np.linspace(0,np.pi,65); V=np.concatenate([np.stack([R0*np.cos(an),0*an+y,R0*np.sin(an)],1) for y in(Y0,Y1)]); i=np.arange(64); npmesh('skin',V,np.stack([i,i+1,i+66,i+65],1),gl); V=np.concatenate([[[0,Y1,0]],np.stack([R0*np.cos(an),0*an+Y1,R0*np.sin(an)],1)]); npmesh('end',V,np.stack([0*i,i+1,i+2],1),gl,smooth=False)
    cube('deck',(0,(Y0+Y1)/2,.05),(2*R0,Y1-Y0+.4,.12),dk); cube('walk',(0,(Y0+Y1)/2,.125),(1.15,Y1-Y0,.03),grime(mat('walk',(.22,.22,.22),.5,.6),.2,9))
    soil=mat('soil',(.045,.028,.018),.95); b=bmesh.new(); bd=bmesh.new(); lt=emitmat('grow',(1,.86,.94),7.); L=bmesh.new()
    for sx in(-1,1):
        for lv,(x,z) in enumerate(((1.15,.52),(2.25,1.02))):
            box(b,(sx*x,(Y0+Y1)/2,z),(.95,Y1-Y0-.6,.30),0,.02); box(bd,(sx*x,(Y0+Y1)/2,z+.135),(.86,Y1-Y0-.7,.05)); [box(b,(sx*x+s*.4,y,z/2),(.05,.05,z)) for y in ys for s in(-1,1)]
        box(L,(sx*1.55,(Y0+Y1)/2,2.72),(.07,Y1-Y0-1,.03)); box(b,(sx*1.55,(Y0+Y1)/2,2.76),(.16,Y1-Y0-1,.05))
    obj('bench',b,[wh]); obj('soil',bd,[soil]); obj('grow',L,[lt])
    kinds=[]
    for nm in('fern_02','calathea_orbifolia_01','pachira_aquatica_01','potted_plant_02','potted_plant_01'):
        e,o=lib(nm); e.location=(0,0,-60); bpy.context.view_layer.update()
        if nm=='pachira_aquatica_01':
            for s in 'abcd': g=[q for q in o if q.name.endswith('_'+s)]; kinds.append((g,.62,1.25))
        elif nm.startswith('potted'): kinds.append(([q for q in o if 'leaves' in q.name or 'stem' in q.name],.95,1.0))
        else: kinds+=[([q],1.0,1.0) for q in o]
    def put(k,x,y,z,s,r):
        g,_,_2=k; pts=[q.matrix_world@Vector(c) for q in g for c in q.bound_box]; cx=(min(p.x for p in pts)+max(p.x for p in pts))/2; cy=(min(p.y for p in pts)+max(p.y for p in pts))/2; e=inst(g,(x,y,z),(0,0,r),s)
        for c,q in zip(e.children,[q for q in g if q.type=='MESH']): c.matrix_basis=Matrix.Translation((-cx,-cy,60))@q.matrix_world.copy() if False else Matrix.Translation((-cx,-cy,60))@q.matrix_world
    sm=[k for k in kinds if k[2]==1.0]; big=[k for k in kinds if k[2]!=1.0]
    for sx in(-1,1):
        y=Y0+.5
        while y<Y1-.35:
            put(rnd.choice(sm),sx*(1.12+rnd.uniform(-.2,.2)),y,.66,rnd.uniform(.75,1.15),rnd.uniform(0,6.3)); y+=rnd.uniform(.20,.32)
        y=Y0+.4
        while y<Y1-.35:
            put(rnd.choice(big if rnd.random()<.45 else sm),sx*(2.25+rnd.uniform(-.2,.2)),y,1.16,rnd.uniform(.7,1.2),rnd.uniform(0,6.3)); y+=rnd.uniform(.24,.42)
    for sx in(-1,1): l=light('AREA',(sx*1.55,-3.5,2.66),150,(1,.88,.94),.2,(0,0,0),shape='RECTANGLE',size_y=17)
    light('AREA',(0,-5,3.2),45,(1,.80,.62),2.,(0,0,0))
    e,hd,d=rover((-1.5,13.2,.05),math.radians(152)); hd.rotation_euler=(0,0,gaze(e,hd,(.95,11.6,1.7))); a,ad=z2((.95,11.6,.06),math.radians(188)); rocks(('namaqualand_boulder_02','namaqualand_boulder_04','rock_07'),26,((-60,60),(9,120)),rnd,Z,.15,1.5,lambda x,y:abs(x)<4 and y<19)
    c=cam(30,3.2); c.data.clip_end=5000; camrun(c,n,lambda t,u:(lerp(.12,-.05,u),lerp(-6.2,-1.3,u),lerp(1.42,1.55,u)),lambda t,u:(lerp(-.1,-.05,u),12,lerp(1.42,1.60,u)),lambda t,u:lerp(3.2,15,ease((u-.05)/.45)),(.010,.003),.6)
def h1b(n):
    "close on wheel tracks: the rover climbing past the lens"
    init(28,exposure=.35,bloom=.3); rnd=random.Random(9); sun=Vector((.75,.75,.20)).normalized(); skyworld(sun,(.22,.14,.10),(.62,.40,.25),(.6,.72,1.),3.,30.,.8); sunlamp(sun,5.,(1,.84,.70),.012); Z=mars(rnd,sun,pad=lambda X,Y,z,m:(lambda k,l:z*(1-k)+(-.004+(.016+m*.6)*(1-l))*k)(1-SS(np.abs(X),1.8,5.),1-SS(np.abs(np.abs(X)-1.12),.24,.36))); e,hd,d=rover((0,0,.05),math.pi); rocks(('rock_07','moon_rock_02'),60,((-5,5),(-5,9)),rnd,Z,.3,2.2,lambda x,y:abs(abs(x)-1.15)<.4)
    m=mat('d',(.5,.30,.18),1.); dust=dustparts(700,((-1.6,1.6),(-3,2),(.05,.5)),rnd,.004,m)
    w=d['Wheels_objs']; mw=w.data; 
    c=cam(30,2.8); camrun(c,n,lambda t,u:(-2.1,2.4,.34),lambda t,u:(-1.0,lerp(.2,.7,u),.27),lambda t,u:lerp(2.4,1.9,u),(.02,.012),4.)
    def ex(t,u): e.location=(0,lerp(-.9,1.0,u),-.015); dust.location=(0,lerp(-.7,.9,u),lerp(0,.12,u))
    bake(n,ex,[(e,['location']),(dust,['location'])])
def planet(dirn,dist,R0,sun,cols,name='giant'):
    "banded gas giant seen through air: light side adds to the sky, night side vanishes into it"
    m,t,q,o=newmat(name); oc=nd(t,'TexCoord').outputs['Object']; g=nd(t,'NewGeometry'); s=nd(t,'SeparateXYZ',[oc]); n1=q.noise(nd(t,'VectorMath',[oc,(1.3/R0,1.3/R0,7./R0)],operation='MULTIPLY').outputs[0],1.6,8,.62,1.1); z=q.add(q.div(s.outputs[2],R0),q.mul(q.sub(n1,.5),.10)); b=nd(t,'TexNoise',{'Vector':nd(t,'CombineXYZ',[0.,0.,z]).outputs[0],'Scale':5.5,'Detail':5.,'Roughness':.7}).outputs[0]; col=q.mix(q.ss(b,.36,.62),cols[0],cols[1]); col=q.mix(q.ss(n1,.52,.80,0.,.6),col,cols[2]); sd=q.ss(q.dot(g.outputs['Normal'],tuple(sun)),-.08,.85); e=nd(t,'Emission',[col,q.mul(sd,1.)]); t.links.new(nd(t,'AddShader',[nd(t,'BsdfTransparent').outputs[0],e.outputs[0]]).outputs[0],o.inputs[0]); L=Vector(dirn).normalized()*dist; p=globe(name,R0,m,384,192,L); p.visible_shadow=False; return p,L
def rings(L,R0,tilt,col,st,sun):
    m,t,q,o=newmat('rg'); oc=nd(t,'TexCoord').outputs['Object']; r=q.div(nd(t,'VectorMath',[oc],operation='LENGTH').outputs['Value'],R0); v=nd(t,'CombineXYZ',[r,0.,0.]).outputs[0]; n1=nd(t,'TexNoise',{'Vector':v,'Scale':9.,'Detail':9.,'Roughness':.75}).outputs[0]; a=q.mul(q.mul(q.ss(r,1.32,1.42),q.ss(r,2.35,2.18)),q.ss(n1,.36,.62)); gap=q.sub(1.,q.mul(q.ss(r,1.90,1.92),q.ss(r,1.99,1.97))); a=q.mul(a,gap)
    d=tuple(-Vector(sun)); ax=q.dot(oc,d); per=q.m('SQRT',q.m('MAXIMUM',q.sub(q.mul(q.mul(r,R0),q.mul(r,R0)),q.mul(ax,ax)),0.)); sh=q.sub(1.,q.mul(q.ss(ax,0.,R0*.1),q.ss(per,R0*1.03,R0*.97)))
    t.links.new(nd(t,'AddShader',[nd(t,'BsdfTransparent').outputs[0],nd(t,'Emission',[(*col,1),q.mul(q.mul(a,sh),st)]).outputs[0]]).outputs[0],o.inputs[0]); k=720; an=np.linspace(0,2*np.pi,k+1); V=np.concatenate([np.stack([x*R0*np.cos(an),x*R0*np.sin(an),0*an],1) for x in(1.3,2.4)]); i=np.arange(k); g=npmesh('rg',V,np.stack([i,i+1,i+k+2,i+k+1],1),m,None,L); g.rotation_euler=tilt; g.visible_shadow=False; return g
def alien(rnd,sun,hz=(.29,.165,.125),st=1.):
    skyworld(sun,(.012,.048,.085),(.40,.215,.145),(1.,.52,.22),3.4,26.,st,hp=4.2); sunlamp(sun,5.0,(1,.72,.46),.02); a=.0
    def Z(X,Y):
        r=np.hypot(X,Y); drop=np.clip((Y-7)/60,0,1); base=-150*drop**.8*(1-0*X); m=np.clip((Y-900)/2600,0,1)**.9*300*np.clip(.35+.75*fbm(X,Y,900,8,31,.52),0,3)+np.clip((np.abs(X)-500)/1500,0,1)*np.clip((Y-200)/900,0,1)*190*np.clip(.5+.8*fbm(X,Y,560,8,33,.52),0,3); val=fbm(X,Y,160,7,37,.5)*13*np.clip((Y-20)/80,0,1); return base+m+val+fbm(X,Y,9,5,3,.5)*.16*np.clip(1-drop*3,0,1)
    g=hazed(tex('rocky_terrain_02',.035,1,(.42,.34,.30),1.),hz,4200,.93,1.15); terrain('far',9000,1300,Z,g,(0,4200,0)) if False else None
    def T(size,nn,cx,cy,mt,dz=0):
        x=np.linspace(-size/2,size/2,nn); X,Y=np.meshgrid(x+cx,x+cy); z=Z(X,Y)+dz; i=np.arange(nn-1)[:,None]*nn+np.arange(nn-1)[None]; F=np.stack([i,i+1,i+nn+1,i+nn],-1).reshape(-1,4); npmesh('T',np.stack([X,Y,z],-1).reshape(-1,3),F,mt)
    T(9000,1400,0,4560,g,-1); g2=tex('rocky_terrain_02',.30,1,(.50,.40,.34),1.); T(90,900,0,0,g2); return Z
def w1(n,alt=False):
    init(30,exposure=.2,bloom=.35); rnd=random.Random(6); sun=Vector((-.42,1,.105)).normalized(); Z=alien(rnd,sun); sundisc(sun,30000,230,60,(1,.80,.55)); ps=Vector((-.86,-.10,.50)).normalized()
    p,L=planet((.40,1,.305),26000,3300,ps,((.36,.24,.17),(.62,.50,.38),(.28,.33,.38))); p.rotation_euler=(.74,.34,0); rings(L,3300,(.74,.34,0),(.62,.48,.36),1.0,ps); planet((-.62,1,.42),25000,520,ps,((.30,.32,.34),(.42,.42,.42),(.2,.2,.22)),'moon2')
    e,hd,d=rover((2.35,3.1,0),math.radians(168)); e.location.z=float(Z(np.array([[2.35]]),np.array([[3.1]]))[0,0])+.02; hd.rotation_euler=(0,0,gaze(e,hd,(6,60,14))); a,ad=z2((-.35,3.3,0),math.radians(176)); a.location.z=float(Z(np.array([[-.35]]),np.array([[3.3]]))[0,0])+.02
    rocks(('namaqualand_boulder_02','namaqualand_boulder_06','rock_07'),22,((-16,16),(-3,8)),rnd,Z,.12,1.3,lambda x,y:-2<x<4.4 and -7<y<6)
    m=mat('d',(.6,.45,.33),1.,emit=(1,.6,.35),es=.6); dust=dustparts(500,((-9,9),(-5,7),(.1,4)),rnd,.0045,m); c=cam(27 if not alt else 50,4); c.data.clip_end=6e4
    camrun(c,n,lambda t,u:(lerp(.55,.75,u),lerp(-4.6,-3.0,u),lerp(1.05,1.55,ease(u))),lambda t,u:(lerp(.85,.95,u),10,lerp(2.75,2.55,u)),lambda t,u:7.5,(.006,.002),.4); bake(n,lambda t,u:setattr(dust,'location',(t*.35,0,t*.05)),[(dust,['location'])])
def d1(n):
    init(32,exposure=.15,bloom=.5); rnd=random.Random(6); sun=Vector((-.12,1,.13)).normalized(); Z=alien(rnd,sun); sundisc(sun,30000,260,70,(1,.80,.55)); ps=Vector((-.86,-.10,.50)).normalized(); p,L=planet((.52,1,.40),26000,3000,ps,((.36,.24,.17),(.62,.50,.38),(.28,.33,.38))); p.rotation_euler=(.74,.34,0); rings(L,3000,(.74,.34,0),(.52,.42,.33),.75,ps)
    hu=grime(mat('hu',(.10,.105,.115),.45,.5),.2,3,.3); lg=grime(mat('lg',(.34,.35,.36),.42,.3),.18,4,.3); dk=mat('dk',(.012,.012,.014),.5); am=emitmat('am',(1,.42,.10),5.); W,H=1.7,2.45; b=bmesh.new()
    box(b,(0,-4.3,-.06),(3.4,8.6,.12),0); box(b,(0,-4.3,2.98),(3.4,8.6,.12),0)
    for sx in(-1,1):
        box(b,(sx*1.62,-4.3,1.45),(.16,8.6,3.0),0)
        for i in range(8): y=-.75-i*1.05; box(b,(sx*1.50,y,1.45),(.14,.86,1.25),1,.03); box(b,(sx*1.50,y,.42),(.12,.86,.55),0,.03); box(b,(sx*1.50,y,2.50),(.18,.86,.42),0,.03); box(b,(sx*1.40,y-.52,1.45),(.22,.10,2.9),1,.02)
        for k in range(4): box(b,(sx*(1.30-.11*k),-4.3,2.78-.012*k),(.07,8.4,.07),1 if k%2 else 0,.01)
    for sx in(-1,1): box(b,(sx*(W/2+.42),-.02,1.45),(.84,.42,3.0),1,.03); box(b,(sx*(W/2+.02),-.02,1.25),(.10,.52,2.5),0,.02)
    box(b,(0,-.02,H+.30),(W+.2,.42,.62),1,.03); box(b,(0,-.05,.02),(W,.6,.05),0,.01); [box(b,(x,-4.3,.012),(.018,8.4,.012),0) for x in(-.6,-.3,0,.3,.6)]; obj('lock',b,[hu,lg]); cube('blk',(0,-8.7,1.4),(4,.1,3.2),dk)
    b=bmesh.new(); [box(b,(sx*1.418,-.75-i*1.05,2.24),(.012,.60,.018)) for sx in(-1,1) for i in range(8)]; led=obj('led',b,[am]); [light('POINT',(sx*1.2,-1.8-i*2.,2.2),2.2,(1,.55,.24),.1) for sx in(-1,1) for i in range(3)]
    dm=grime(mat('dm',(.20,.205,.21),.4,.5),.18,5,.3); b=bmesh.new(); box(b,(0,0,H/2),(W,.16,H),0,.02); [box(b,(x,-.10,z),(.62,.05,.78),0,.03) for x in(-.40,.40) for z in(.62,1.80)]; box(b,(0,-.11,1.22),(1.5,.07,.12),0,.02); door=obj('door',b,[dm]); st=cube('stripe',(0,-.150,1.22),(1.1,.01,.03),am); st.parent=door
    cube('ramp',(0,2.1,-.14),(2.3,4.0,.10),lg,(math.radians(-3),0,0)); e,hd,d=rover((1.30,4.5,-.18),math.radians(-35)); z0=lambda x,y:float(Z(np.array([[x]]),np.array([[y]]))[0,0])
    e.location.z=z0(1.3,4.5)-.02; G1=gaze(e,hd,(-.1,-4.8,1.6)); G0=G1+1.45
    rocks(('namaqualand_boulder_02','rock_07'),16,((-12,12),(3,9)),rnd,Z,.12,1.,lambda x,y:abs(x)<3.6)
    m=mat('d',(.6,.45,.33),1.,emit=(1,.6,.35),es=.35); dust=dustparts(420,((-1.4,1.4),(-6,3),(.05,2.6)),rnd,.0022,m); c=cam(27,3.5); c.data.clip_end=6e4
    def ex(t,u): 
        door.location=(0,0,(H+.05)*ease((t-.75)/2.0)); hd.rotation_euler=(.0,0,lerp(G0,G1,ease((t-3.7)/1.3))); dust.location=(0,-t*.10,t*.03)
    wk=lambda t:ease((t-7.6)/2.6); camrun(c,n,lambda t,u:(lerp(-.16,-.40,wk(t)),lerp(-4.6,-4.1,u)+wk(t)*4.4,1.62+.018*math.sin(t*7.2)*min(1,max(0,(t-7.7)*2))),lambda t,u:(lerp(.12,-.25,wk(t)),10,lerp(1.72,2.3,wk(t))),lambda t,u:lerp(4.8,9.4,ease((t-1.2)/1.6)),(.008,.004),.5); bake(n,ex,[(door,['location']),(hd,['rotation_euler']),(dust,['location'])])
def v1(n):
    "visor: the whole future in one curved reflection"
    init(30,exposure=.25,bloom=.4); rnd=random.Random(6); sun=Vector((-.5,-1,.16)).normalized(); skyworld(sun,(.035,.085,.135),(.46,.32,.26),(1.,.62,.32),3.2,20.,1.,hp=3.2); sunlamp(sun,4.,(1,.72,.46),.02); a,ad=z2((0,0,0),0); vm=ad[[k for k in ad if ad[k].type=='MESH'][0]].data.materials[0]; vt=vm.node_tree; vq=M(vt); vp=P(vm); bs=vp.inputs['Base Color'].links[0].from_socket; lm=nd(vt,'SeparateColor',[bs]).outputs[1]; dk_=vq.ss(lm,.012,.05,1.,0.)
    for k_ in('Roughness','Metallic'):
        for l_ in list(vp.inputs[k_].links): vt.links.remove(l_)
    vt.links.new(vq.ss(lm,.012,.05,.035,.8),vp.inputs['Roughness']); vt.links.new(dk_,vp.inputs['Metallic']); vt.links.new(vq.mix(dk_,bs,(.62,.46,.26)),vp.inputs['Base Color']); g=tex('rocky_terrain_02',.3,1,(.5,.4,.34),1.); terrain('g',400,400,lambda X,Y:fbm(X,Y,60,6,3)*2.*np.clip(np.hypot(X,Y)/60,0,1),g); L_=Vector((.5,-1,.42)); ps=Vector((-.9,.2,.4)).normalized(); p,L=planet(L_,26000,7000,ps,((.36,.24,.17),(.62,.50,.38),(.28,.33,.38))); rings(L,7000,(.42,.30,0),(.52,.42,.33),.9,ps); e,hd,d=rover((1.5,-5.5,0),math.radians(20))
    c=cam(112,3.2); c.data.clip_end=6e4; camrun(c,n,lambda t,u:(lerp(-.62,-.46,u),lerp(-1.40,-1.22,u),1.72),lambda t,u:(.01,-.05,1.705),None,(.003,.002),.6)
SH=dict(h1=(h1,144),h1b=(h1b,36),w1=(w1,108),d1=(d1,248),v1=(v1,48))
if __name__=='__main__': main(SH)
