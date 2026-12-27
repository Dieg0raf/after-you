import sys; sys.path.insert(0,'.')
from f2_kit import *
from f2_a import main
def books(loc,rot,n,seed,sc=.055,flat=False):
    "a stack or row of plain cloth-bound books"
    r=random.Random(seed); cols=((.16,.05,.04),(.05,.08,.12),(.10,.11,.07),(.20,.15,.09),(.06,.05,.05),(.24,.20,.14)); pg=mat('page',(.62,.56,.44),.9); x=0; root=link(bpy.data.objects.new('bk',None)); root.location=loc; root.rotation_euler=rot
    for i in range(n):
        t=r.uniform(.018,.042); h=r.uniform(.19,.25); w=h*r.uniform(.66,.74); b=bmesh.new(); box(b,(0,0,0),(t,w,h),0,.0015); box(b,(0,.004,0),(t*.8,w,h*.965),1); m=grime(mat('cl',r.choice(cols),.75),.15,30,.3); o=obj('b',b,[m,pg]); o.parent=root
        if flat: o.rotation_euler=(0,math.pi/2,r.uniform(-.25,.25)); o.location=(0,0,x+t/2)
        else: o.location=(x+t/2,0,h/2); o.rotation_euler=(0,r.uniform(-.02,.05),0)
        x+=t+.0012
    return root
def room(night):
    wall=tex('plastered_wall',.55,1,(.62,.60,.55),.6); fl=tex('wood_floor_worn',.5,.8,(.75,.68,.6),1); tr=grime(mat('trim',(.50,.48,.43),.5),.1,6)
    cube('floor',(0,.2,-.05),(5.6,5.6,.1),fl); cube('back',(0,2.5,1.4),(5.6,.12,2.8),wall); cube('right',(2.7,.2,1.4),(.12,5.6,2.8),wall); cube('ceil',(0,.2,2.8),(5.6,5.6,.1),mat('ceil',(.55,.54,.5),.9)); cube('front',(0,-2.9,1.4),(5.6,.12,2.8),wall)
    x=-2.7; W0,W1,Z0,Z1=-.75,1.25,.75,2.35
    cube('l1',(x,(-2.9+W0)/2,1.4),(.12,W0+2.9,2.8),wall); cube('l2',(x,(2.5+W1)/2,1.4),(.12,2.5-W1,2.8),wall); cube('l3',(x,(W0+W1)/2,Z0/2),(.12,W1-W0,Z0),wall); cube('l4',(x,(W0+W1)/2,(Z1+2.8)/2),(.12,W1-W0,2.8-Z1),wall)
    b=bmesh.new()
    for i in range(4): y=W0+(W1-W0)*i/3; box(b,(x,y,(Z0+Z1)/2),(.07,.05 if i in(0,3) else .028,Z1-Z0))
    for i in range(4): z=Z0+(Z1-Z0)*i/3; box(b,(x,(W0+W1)/2,z),(.07,W1-W0,.05 if i in(0,3) else .028))
    box(b,(x+.10,(W0+W1)/2,Z0-.02),(.26,W1-W0+.2,.04)); obj('win',b,[tr]); cube('sk',(0,2.43,.07),(5.4,.02,.14),tr); cube('sk2',(-2.63,.2,.07),(.02,5.4,.14),tr)
def r1(n):
    init(32,exposure=.55,bloom=.35); room(True); world((.05,.09,.18),.35)
    e,o=lib('WoodenTable_01'); e.location=(-1.35,.9,0); e.scale=(1.0,1.25,1.36); e.rotation_euler=(0,0,math.radians(0)); zt=.55*1.36
    e,o=lib('classic_laptop'); e.location=(-1.32,.90,zt); e.scale=(.74,)*3; e.rotation_euler=(0,0,.10)
    s=[q for q in o if q.name.startswith('classic_laptop_screen')][0]; k=[i for i,m in enumerate(s.data.materials) if m.name.startswith('classic_laptop_screen')][0]; vs=[s.data.vertices[v].co for p in s.data.polygons if p.material_index==k for v in p.vertices]; lo=[min(v[i] for v in vs) for i in range(3)]; hi=[max(v[i] for v in vs) for i in range(3)]; print('NOTE screen',[round(v,3) for v in lo+hi])
    m,t,q,out=newmat('lcd'); oc=nd(t,'SeparateXYZ',[nd(t,'TexCoord').outputs['Object']]); u=q.div(q.sub(oc.outputs[0],lo[0]),hi[0]-lo[0]); v=q.div(q.sub(oc.outputs[2],lo[2]),hi[2]-lo[2]); im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(f'{R}/seq/ask/f_0001.png'); im.image.source='SEQUENCE'; im.image_user.frame_duration=n; im.image_user.frame_start=1; im.image_user.use_auto_refresh=True; im.extension='EXTEND'; t.links.new(nd(t,'CombineXYZ',[u,v,0.]).outputs[0],im.inputs[0]); em=nd(t,'Emission',[im.outputs[0],2.6]); g=nd(t,'BsdfGlossy',[(.04,.04,.04,1),.12]); t.links.new(nd(t,'AddShader',[em.outputs[0],g.outputs[0]]).outputs[0],out.inputs[0]); s.data.materials[k]=m
    bg=mat('bez',(.42,.40,.34),.6); st=cube('st',(.278,-.012,.365),(.072,.022,.125),bg,bev=.003); st.parent=s
    ek,ok=lib('SchoolChair_01'); ek.location=(-1.15,-.05,0); ek.rotation_euler=(0,0,math.radians(200))
    books((-1.98,1.02,zt),(0,0,.3),5,3,flat=True); books((-.72,1.16,zt),(0,0,-.2),3,8,flat=True)
    e,o=lib('potted_plant_04'); e.location=(-.62,.82,zt); e,o=lib('vintage_oil_lamp'); e.location=(-1.93,.70,zt); e.scale=(.62,)*3; o[0].hide_render=True
    light('POINT',(-1.93,.66,zt+.62),13,(1,.50,.19),.03); light('AREA',(-4.2,.5,2.6),70,(.42,.60,1),1.6,(0,math.radians(-62),0)); books((-.3,2.28,.0),(0,0,0),1,1)
    e,o=lib('wooden_bookshelf_worn'); e.location=(.25,2.14,0)
    for i,(z,x0) in enumerate(((.42,-.32),(.83,-.36),(1.24,-.30),(1.65,-.2))): books((x0,2.12,z),(0,0,0),14+i,20+i)
    c=cam(42,2.4); fx=lambda t,u:(Vector((-1.30,.92,zt+.20))-c.location).length
    camrun(c,n,lambda t,u:(lerp(-.35,-1.10,ease(u)),lerp(-1.75,-.42,ease(u)),lerp(1.48,1.16,ease(u))),lambda t,u:(lerp(-1.22,-1.30,ease(u)),.92,lerp(.98,.965,ease(u))),fx,(.006,.003),.5)
def r2(n):
    init(30,exposure=.45,bloom=.3); room(False); FL=light('AREA',(-2.55,.25,1.55),0,(1,.9,.8),1.5,(0,math.radians(-90),0)); FL.visible_camera=False; w=S_().world.node_tree
    e,o=lib('ArmChair_01'); e.location=(.25,1.15,0); e.rotation_euler=(0,0,math.radians(-24)); e,o=lib('side_table_01'); e.location=(1.10,1.55,0); books((1.08,1.55,.55),(0,0,.4),4,5,flat=True); e,o=lib('vintage_oil_lamp'); e.location=(1.20,1.48,.55+.0); e.scale=(.55,)*3; e.location.x=1.27
    e,o=lib('potted_plant_01'); e.location=(-1.35,1.75,0); e,o=lib('wooden_bookshelf_worn'); e.location=(1.98,2.14,0)
    for i,(z,x0) in enumerate(((.42,1.42),(.83,1.38),(1.24,1.42),(1.65,1.5))): books((x0,2.12,z),(0,0,0),14+i,30+i)
    rug=grime(mat('rug',(.16,.05,.045),.95),.05,40,.6); cube('rug',(.1,.6,.006),(2.6,1.8,.012),rug,(0,0,-.08)); fr=mat('frame',(.05,.035,.025),.4)
    for x,z,a,h in((-.62,1.62,.42,.56),(.20,1.72,.62,.44)): cube('f',(x,2.425,z),(a,.03,h),fr); cube('p',(x,2.408,z),(a-.10,.01,h-.10),grime(mat('pic',(.28,.25,.20),.8),.1,3))
    s=light('SUN',(0,0,0),0,(1,.78,.52)); s.data.angle=.012; b=bgnode(); D=n/4.35
    def ex(t,u):
        f=(t*24)/D+.12; d=f%1; day=math.sin(math.pi*min(d/.72,1)) if d<.72 else 0; el=math.radians(9+24*day); az=math.radians(lerp(-46,38,d/.72)) if d<.72 else math.radians(lerp(38,-46,(d-.72)/.28)); v=Vector((-math.cos(el)*math.cos(az),math.cos(el)*math.sin(-az),math.sin(el))); s.rotation_euler=v.to_track_quat('Z','Y').to_euler(); k=ease(day/.35); FL.data.energy=lerp(9,75,k); FL.data.color=(lerp(.35,1,k),lerp(.52,.90,k),lerp(1,.76,k)); s.data.energy=15*k*(.55+.45*day); s.data.color=(1,lerp(.50,.86,day),lerp(.22,.68,day)); b.inputs[0].default_value=(lerp(.10,.55,k),lerp(.16,.66,k),lerp(.34,.85,k),1); b.inputs[1].default_value=lerp(.35,.85,k)
    c=cam(30,4,True); camrun(c,n,lambda t,u:(lerp(-.55,-.40,u),lerp(-2.35,-2.10,u),1.22),lambda t,u:(.12,1.2,lerp(.98,.95,u)),None,(.0,.0),.3)
    bake(n,ex,[(s,['rotation_euler']),(s.data,['energy','color']),(FL.data,['energy','color']),(w,[f'nodes["{b.name}"].inputs[0].default_value',f'nodes["{b.name}"].inputs[1].default_value'])])
def t1(n):
    init(32,exposure=.25,bloom=.4); world((.02,.03,.05),.05); L=30
    con=tex('concrete_wall_008',.35,.9,(.42,.42,.44),.8); fl=mat('fl',(.018,.018,.02),.12); grime(fl,.07,1.2); tb=grime(mat('tb',(.030,.016,.010),.16),.07,3); dk=mat('dk',(.012,.012,.014),.35,.3)
    cube('f',(0,14,-.05),(9,44,.1),fl); cube('l',(-4.5,14,2),(.2,44,4),con); cube('r',(4.5,14,2),(.2,44,4),con); cube('e',(0,34,2),(9,.2,4),con); cube('c',(0,14,4.05),(9,44,.1),mat('c',(.03,.03,.032),.9))
    b=bmesh.new()
    for i in range(12): 
        for sx in(-1,1): box(b,(sx*4.34,-4+i*3.2,2),(.14,.30,4),0,.02)
    obj('fins',b,[dk]); cube('top',(0,L/2,.73),(1.9,L,.06),tb,bev=.02)
    b=bmesh.new(); [box(b,(0,2+i*5.2,.35),(.9,.5,.70),0,.02) for i in range(6)]; obj('legs',b,[dk])
    e,o=lib('modern_arm_chair_01'); e.location=(0,0,-30); rr=random.Random(3)
    for i in range(19):
        for sx in(-1,1): inst(o,(sx*(1.42+rr.uniform(-.05,.07)),1.1+i*1.52,0),(0,0,sx*math.pi/2+rr.uniform(-.14,.14)),.98)
    pap=mat('pap',(.6,.58,.54),.8); b=bmesh.new(); [box(b,(sx*.62+rr.uniform(-.05,.05),1.1+i*1.52,.764),(.21,.297,.004)) for i in range(19) for sx in(-1,1)]; obj('pads',b,[pap])
    e,o=lib('modern_ceiling_lamp_01'); e.location=(0,0,-30); LL=[]; N_=10
    for i in range(N_):
        y=1.6+i*3.0; inst(o,(0,y,1.95),(0,0,0),1.75); m=emitmat('bulb',(1,.80,.56),20.); g=globe('bulb',.075,m,24,12,(0,y,2.46)); g.visible_shadow=False; l=light('SPOT',(0,y,2.36),420,(1,.80,.56),.07,spot_size=math.radians(128),spot_blend=.6); LL.append((l,m.node_tree,.9+(N_-1-i)*.36+(.10 if i%2 else 0)))
    mono=mat('mono',(.008,.008,.009),.22,.2); cube('mono',(0,31.6,1.45),(1.15,.7,2.9),mono,bev=.015); ml=emitmat('seam',(1,.42,.10),14.); cube('seam',(0,31.24,1.45),(.022,.01,2.3),ml); light('AREA',(0,31.1,1.45),16,(1,.42,.10),1.0,(math.radians(-90),0,0),shape='RECTANGLE',size_y=2.3).data.size=.05
    def ex(t,u):
        for l,nt,t0 in LL:
            k=1. if t<t0 else (.25 if t0+.05<t<t0+.09 else 0.); l.data.energy=420*k; [x for x in nt.nodes if x.type=='EMISSION'][0].inputs[1].default_value=20.*k+.02
    c=cam(32,4,True); camrun(c,n,lambda t,u:(lerp(.0,.0,u),lerp(-3.4,-1.6,u),lerp(1.62,1.50,u)),lambda t,u:(0,20,lerp(1.02,1.12,u)),lambda t,u:lerp(16,32,ease((u-.3)/.5)),(.002,.0008),.4)
    bake(n,ex,[(l.data,['energy']) for l,_,_ in LL]+[(nt,['nodes["Emission"].inputs[1].default_value']) for _,nt,_ in LL])
def t2(n):
    init(28,exposure=.45,bloom=.35); hdri('qwantani_dusk_2_puresky',.20,math.radians(200),(.80,.88,1.05)); rnd=random.Random(12); hz=(.030,.032,.046)
    Z=lambda X,Y: fbm(X,Y,900,7,4,.5)*7*np.clip((np.hypot(X-10,Y-250)-50)/220,.03,1)
    g=tex('rocky_terrain_02',.045,1,(.30,.28,.25),1.0); _t=g.node_tree; _q=M(_t); _p=P(g); _o=nd(_t,'TexCoord').outputs['Object']; _l=_p.inputs['Base Color'].links[0].from_socket; _t.links.new(_q.mix(1.,_l,_q.mix(_q.ss(_q.noise(_o,.012,8,.6),.35,.65),(.35,.33,.30),(1.25,1.2,1.1)),'MULTIPLY'),_p.inputs['Base Color']); hazed(g,hz,2600,.97,1.2); terrain('plain',9000,1100,Z,g,(0,3500,-1)); g2=tex('rocky_terrain_02',.12,1,(.40,.37,.30),1.0)
    mb=hazed(mat('mono',(.010,.010,.012),.34,.3),hz,2600,.97,1.2); ml=hazed(emitmat('seam',(1,.42,.10),13.),hz,3800,.90,1.2); pts=[(x,y,-40,w,d,h+40) for x,y,_,w,d,h in moontower(rnd,430,4600,150,620,.72,0)]; towers(pts,mb,ml,rnd,1.3)
    # the last house
    wd=grime(mat('wood',(.20,.18,.15),.8),.1,2,.5); rf=mat('roof',(.045,.04,.04),.7); wl=emitmat('wl',(1,.62,.28),16.); H=Vector((14,235,.2)); b=bmesh.new(); box(b,(0,0,1.6),(9,6.4,3.2)); box(b,(2.6,1.2,5.6),(.8,.8,2.6)); box(b,(0,-4.0,.18),(9,1.7,.2)); [box(b,(x,-4.7,1.3),(.14,.14,2.3)) for x in(-4.3,-1.5,1.5,4.3)]; box(b,(0,-4.0,2.52),(9.3,2.0,.1)); o=obj('house',b,[wd],H,(0,0,.25))
    v=[(-4.9,-3.7,3.1),(4.9,-3.7,3.1),(4.9,3.7,3.1),(-4.9,3.7,3.1),(-4.9,0,5.9),(4.9,0,5.9)]; me=bpy.data.meshes.new('roof'); me.from_pydata(v,[],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4),(0,3,2,1)]); me.materials.append(rf); q=link(bpy.data.objects.new('roof',me)); q.parent=o
    b=bmesh.new(); box(b,(-2.4,-3.22,1.75),(1.2,.04,1.2)); box(b,(2.5,-3.22,1.75),(1.2,.04,1.2)); w=obj('wins',b,[wl]); w.parent=o; b=bmesh.new()
    for x in(-2.4,2.5): box(b,(x,-3.25,1.75),(.06,.05,1.2)); box(b,(x,-3.25,1.75),(1.2,.05,.06))
    k=obj('mull',b,[wd]); k.parent=o; l=light('POINT',tuple(H+Vector((-1,-6.5,2.0))),260,(1,.60,.28),.3)
    e,po=lib('modular_electricity_poles'); e.location=(0,0,-300)
    c=cam(34,8,False); c.data.clip_end=2e4; camrun(c,n,lambda t,u:(lerp(2,-14,u),lerp(172,-40,ease(u)**.9),lerp(2.6,74,ease(u)**1.3)),lambda t,u:(lerp(12,18,u),440,lerp(44,26,ease(u))),None,(.02,.0008),.4)
from f2_a import moontower
SH=dict(r1=(r1,156),r2=(r2,120),t1=(t1,132),t2=(t2,132))
if __name__=='__main__': main(SH)
