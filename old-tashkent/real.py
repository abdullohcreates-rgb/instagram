"""Photo-scanned look for the scenes: CC0 textures, sky and trees from Poly Haven.
Import after lib; it replaces materials, world, setup and trees. Assets: get_assets.py -> ASSETS."""
import os
import lib
from lib import *
A=os.environ.get('ASSETS',os.path.join(os.path.dirname(os.path.abspath(__file__)),'build','assets'))
lib.HAZE=(.70,.62,.52)
_img={}
def image(f,data=False):
    k=(f,data)
    if k not in _img:
        i=bpy.data.images.load(f'{A}/{f}',check_existing=False)
        if data: i.colorspace_settings.name='Non-Color'
        _img[k]=i
    return _img[k]
def tex(nt,f,vec,data=False,blend=.3): 
    t=nt.n('ShaderNodeTexImage',{'Vector':vec},projection='BOX',projection_blend=blend);t.image=image(f,data);return t.outputs[0]
def maths(nt,op,a,b,c=None):
    d={0:a,1:b}
    if c is not None: d[2]=c
    return nt.n('ShaderNodeMath',d,operation=op).outputs[0]
def mul(nt,f,a,b): return nt.n('ShaderNodeMixRGB',{0:f,1:a,2:b},blend_type='MULTIPLY').outputs[0]
def pbr(name,layers,D=400,bump=.03,rough=None,macro=.45,streak=0.0,foot=0.0,obj_space=False,hsv=(.5,1,1),spec=.25,rand=0.0,trans=0.0,flat=(.42,.31,.2)):
    """layers: 1-3 x (texture, metres per tile, tint). Later layers show through noise masks."""
    m=bpy.data.materials.new(name);nt=NT(m)
    p=nt.n('ShaderNodeTexCoord').outputs['Object'] if obj_space else nt.n('ShaderNodeNewGeometry').outputs['Position']
    col=h=r=None
    for i,(t,sc,tint) in enumerate(layers):
        v=nt.n('ShaderNodeMapping',{'Vector':p,'Location':(i*3.7,i*1.9,i*2.3),'Scale':(1/sc,)*3}).outputs[0]
        c=mul(nt,1.0,tex(nt,f'tex/{t}_Diffuse.jpg',v),(*tint,1));hh=tex(nt,f'tex/{t}_Displacement.jpg',v,True)
        if col is None: col,h=c,hh
        else:
            no=nt.n('ShaderNodeTexNoise',{'Vector':p,'Scale':.55+.5*i,'Detail':6.0,'Roughness':.68,'W':i*5.0},noise_dimensions='4D').outputs[0]
            k=ramp(nt,no,[(.46,(0,0,0)),(.55,(1,1,1))])
            col=nt.n('ShaderNodeMixRGB',{0:k,1:col,2:c}).outputs[0];h=nt.n('ShaderNodeMixRGB',{0:k,1:h,2:hh}).outputs[0]
    if macro:   # large soft stains, so that tiling does not show
        no=nt.n('ShaderNodeTexNoise',{'Vector':p,'Scale':.33,'Detail':5.0,'Roughness':.62}).outputs[0]
        col=mul(nt,macro,col,ramp(nt,no,[(.30,(.50,.44,.38)),(.52,(.95,.93,.9)),(.72,(1.0,1.0,1.0))]))
    if streak:  # rain runs
        mp=nt.n('ShaderNodeMapping',{'Vector':p,'Scale':(2.6,2.6,.16)}).outputs[0];st=nt.n('ShaderNodeTexNoise',{'Vector':mp,'Scale':1.5,'Detail':5.0,'Roughness':.6}).outputs[0]
        col=mul(nt,streak,col,ramp(nt,st,[(.36,(.45,.39,.33)),(.56,(1,1,1))]))
    if foot:    # damp, dirty band along the ground
        z=nt.n('ShaderNodeSeparateXYZ',{0:p}).outputs[2];no=nt.n('ShaderNodeTexNoise',{'Vector':p,'Scale':1.6,'Detail':4.0}).outputs[0]
        zz=maths(nt,'ADD',z,maths(nt,'MULTIPLY',no,-.8));col=mul(nt,foot,col,ramp(nt,nt.n('ShaderNodeMapRange',{0:zz,1:-.45,2:.55}).outputs[0],[(0,(.42,.36,.31)),(1,(1,1,1))]))
    if hsv!=(.5,1,1): col=nt.n('ShaderNodeHueSaturation',{'Hue':hsv[0],'Saturation':hsv[1],'Value':hsv[2],'Color':col}).outputs[0]
    if rand:
        oi=nt.n('ShaderNodeObjectInfo').outputs['Random'];col=nt.n('ShaderNodeHueSaturation',{'Value':maths(nt,'MULTIPLY_ADD',oi,rand,1-rand/2),'Color':col}).outputs[0]
    b=nt.n('ShaderNodeBump',{'Strength':1.0,'Distance':bump,'Height':h}).outputs[0]
    s=nt.n('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':rough or .92,'Normal':b});s.inputs['Specular IOR Level'].default_value=spec;s=s.outputs[0]
    if trans: s=nt.n('ShaderNodeMixShader',{0:trans,1:s,2:nt.n('ShaderNodeBsdfTranslucent',{'Color':col}).outputs[0]}).outputs[0]
    finish(nt,s,D,flat=flat);return m
def majolica(D):
    """glazed tile strapwork, partly fallen off the brick"""
    m=bpy.data.materials.new('majolica');nt=NT(m);p=nt.n('ShaderNodeTexCoord').outputs['Object'];mp=nt.n('ShaderNodeMapping',{'Vector':p,'Rotation':(math.pi/2,0,0)}).outputs[0]
    a=nt.n('ShaderNodeTexBrick',{'Vector':mp,'Color1':(.02,.20,.30,1),'Color2':(.02,.07,.26,1),'Mortar':(.42,.38,.30,1),'Scale':1.0,'Mortar Size':.006,'Brick Width':.13,'Row Height':.065}).outputs[0]
    w1=nt.n('ShaderNodeTexWave',{'Vector':nt.n('ShaderNodeMapping',{'Vector':mp,'Rotation':(0,0,.785)}).outputs[0],'Scale':1.15},wave_profile='TRI').outputs[0];w2=nt.n('ShaderNodeTexWave',{'Vector':nt.n('ShaderNodeMapping',{'Vector':mp,'Rotation':(0,0,-.785)}).outputs[0],'Scale':1.15},wave_profile='TRI').outputs[0]
    k=ramp(nt,maths(nt,'MAXIMUM',w1,w2),[(.80,(0,0,0)),(.84,(1,1,1))]);col=nt.n('ShaderNodeMixRGB',{0:k,1:a,2:(.50,.52,.46,1)}).outputs[0]
    v=nt.n('ShaderNodeMapping',{'Vector':p,'Scale':(1/2.1,)*3}).outputs[0];br=nt.n('ShaderNodeHueSaturation',{'Saturation':.6,'Color':mul(nt,1.0,tex(nt,'tex/medieval_red_brick_Diffuse.jpg',v),(1.5,1.95,1.7,1))}).outputs[0]
    no=nt.n('ShaderNodeTexNoise',{'Vector':p,'Scale':.9,'Detail':7.0,'Roughness':.72}).outputs[0];g=ramp(nt,no,[(.47,(1,1,1)),(.50,(0,0,0))])
    s=nt.n('ShaderNodeBsdfPrincipled',{'Base Color':nt.n('ShaderNodeMixRGB',{0:g,1:br,2:col}).outputs[0],'Roughness':maths(nt,'MULTIPLY_ADD',g,-.62,.92),'Normal':nt.n('ShaderNodeBump',{'Strength':.8,'Distance':.02,'Height':maths(nt,'MULTIPLY_ADD',g,.6,maths(nt,'MULTIPLY',tex(nt,'tex/medieval_red_brick_Displacement.jpg',v,True),.4))}).outputs[0]}).outputs[0]
    finish(nt,s,D,flat=(.3,.3,.28));return m
def materials(D):
    M=lib.materials(D);cl,df,md,mc,br='clay_block_wall','dirt_floor','brown_mud_dry','mud_cracked_dry_03','medieval_red_brick'
    M['mud']=pbr('mud',[(cl,2.6,(1.32,1.25,1.12)),(df,2.2,(.84,.78,.70)),(cl,3.7,(1.15,1.08,.98))],D,.04,streak=.42,foot=.6,hsv=(.518,.66,1.45))
    M['mud2']=pbr('mud2',[(df,2.4,(.74,.68,.60)),(cl,2.2,(1.25,1.15,1.03)),(df,3.3,(.86,.80,.72))],D,.04,streak=.5,foot=.6,hsv=(.518,.60,1.45))
    M['ground']=pbr('ground',[(df,2.6,(.80,.77,.72)),('gravelly_sand',2.2,(1.02,1.0,.95)),(md,1.9,(1.35,1.3,1.2))],D,.04,macro=.5,hsv=(.518,.60,1.08))
    M['roofclay']=pbr('roofclay',[(mc,2.8,(.72,.70,.66)),(df,2.4,(.78,.74,.68)),(md,2.0,(1.3,1.2,1.1))],D,.05,macro=.55,hsv=(.518,.62,1.15))
    M['plaster']=pbr('plaster',[(br,2.1,(1.55,2.0,1.75)),(df,3.0,(.86,.82,.76)),(cl,2.8,(1.45,1.38,1.28))],D,.035,streak=.18,macro=.75,hsv=(.518,.66,1.05));M['tile']=majolica(D)
    M['lime']=pbr('lime',[(df,2.8,(1.05,1.1,1.15)),(cl,2.6,(1.8,1.9,1.95))],D,.03,streak=.5,foot=.7,hsv=(.5,.55,1.0))
    M['brick']=pbr('brick',[(br,2.1,(1.55,2.0,1.75)),(br,2.1,(1.35,1.7,1.45))],D,.03,streak=.2,macro=.7,hsv=(.52,.62,1.0))
    M['wood']=pbr('wood',[('brown_planks_03',1.5,(.72,.50,.34))],D,.012,macro=.3,rough=.75)
    M['wood2']=pbr('wood2',[('rough_wood',1.1,(1.05,.92,.76))],D,.015,macro=.3,rough=.85)
    M['reed']=pbr('reed',[('reed_roof_04',1.2,(1.0,.92,.75))],D,.02,macro=.4,trans=.15)
    M['cloth']=pbr('cloth',[('hessian_230',.6,(1.25,1.2,1.1))],D,.004,macro=.4,trans=.35);M['cloth2']=pbr('cloth2',[('hessian_230',.6,(.85,.55,.38))],D,.004,macro=.4,trans=.3)
    return M
def cloth(name,c,D,tile=.25,stripe=None,trans=0):
    """woven cloth in a plain or striped colour"""
    m=bpy.data.materials.new(name);nt=NT(m);p=nt.n('ShaderNodeTexCoord').outputs['Object'];v=nt.n('ShaderNodeMapping',{'Vector':p,'Scale':(1/tile,)*3}).outputs[0]
    w=nt.n('ShaderNodeHueSaturation',{'Saturation':0.0,'Value':2.1,'Color':tex(nt,'tex/hessian_230_Diffuse.jpg',v)}).outputs[0];base=(*c,1)
    if stripe:
        wv=nt.n('ShaderNodeTexWave',{'Vector':p,'Scale':stripe[1],'Distortion':1.2,'Detail':1.0,'Detail Scale':1.5}).outputs[0];base=ramp(nt,wv,[(.40,c),(.46,stripe[0]),(.60,stripe[0]),(.66,tuple(x*.55 for x in c))])
    no=nt.n('ShaderNodeTexNoise',{'Vector':p,'Scale':3.2,'Detail':5.0}).outputs[0]
    col=mul(nt,.5,mul(nt,.6,base,w),ramp(nt,no,[(.3,(.5,.46,.42)),(.6,(1,1,1))]))
    b=nt.n('ShaderNodeBump',{'Strength':.6,'Distance':.003,'Height':tex(nt,'tex/hessian_230_Displacement.jpg',v,True)}).outputs[0]
    s=nt.n('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':.9,'Normal':b,'Sheen Weight':.25}).outputs[0]
    finish(nt,s,D,flat=c);return m
def world(sun_el=40,sun_az=0,sky_=1.0,sun=4.0,cloud=0,rot=None,cam_sky=1.0):
    """photographed sky for light and background, plus a lamp for the sun"""
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;nt=NT.__new__(NT);nt.t=w.node_tree;nt.t.nodes.clear()
    mp=nt.n('ShaderNodeMapping',{'Vector':nt.n('ShaderNodeTexCoord').outputs['Generated'],'Rotation':(0,0,math.radians(rot if rot is not None else sun_az+90))}).outputs[0]
    e=nt.n('ShaderNodeTexEnvironment',{'Vector':mp});e.image=image('sky.hdr')
    c=nt.n('ShaderNodeVectorMath',{0:e.outputs[0],1:(6,6,6)},operation='MINIMUM').outputs[0]
    lp=nt.n('ShaderNodeLightPath').outputs['Is Camera Ray'];st=nt.n('ShaderNodeMapRange',{0:lp,1:0.0,2:1.0,3:sky_,4:cam_sky}).outputs[0]
    bg=nt.n('ShaderNodeBackground',{'Color':c,'Strength':st});nt.n('ShaderNodeOutputWorld',{0:bg.outputs[0]})
    l=bpy.data.lights.new('sun','SUN');l.energy=sun;l.angle=math.radians(.6);l.color=(1.0,.86,.68);o=link(bpy.data.objects.new('sun',l));o.rotation_euler=(math.radians(90-sun_el),0,math.radians(sun_az));return o
def setup(w,h,spp):
    lib.setup(w,h,spp);s=bpy.context.scene;c=s.cycles;c.use_fast_gi=False;c.max_bounces=5;c.diffuse_bounces=3;c.glossy_bounces=2;c.transmission_bounces=2;c.transparent_max_bounces=16;c.adaptive_threshold=.02
    c.sample_clamp_indirect=4;c.denoising_prefilter='ACCURATE';c.denoising_quality='HIGH';s.render.image_settings.quality=97;s.view_settings.exposure=.45
_lib={}
def asset(n,names):
    """append objects of a Poly Haven model; returns their meshes"""
    names=[names] if isinstance(names,str) else names;need=[x for x in names if x not in _lib]
    if need:
        f=f'{A}/mod/{n}/{n}.blend'
        with bpy.data.libraries.load(f) as (a,b): b.objects=[x for x in need if x in a.objects]
        for o in b.objects: _lib[o.name if o.name in need else need[b.objects.index(o)]]=o.data
        for i in bpy.data.images:
            if i.filepath.startswith('//') and not i.packed_file: 
                q=f'{A}/mod/{n}/'+i.filepath[2:]
                if os.path.exists(q): i.filepath=q
    r=[_lib[x] for x in names];return r[0] if len(r)==1 else r
def merged(name,parts):
    """one mesh from (mesh, matrix) parts"""
    ob=[]
    for m,M_ in parts: o=bpy.data.objects.new('p',m.copy());o.data.transform(M_);link(o);ob.append(o)
    with bpy.context.temp_override(active_object=ob[0],selected_editable_objects=ob,selected_objects=ob,object=ob[0]): bpy.ops.object.join()
    m=ob[0].data;m.name=name;bpy.data.objects.remove(ob[0]);return m
def poplar(seed=0,H=13):
    R=random.Random(seed);bush=asset('searsia_lucida',['searsia_lucida_a_LOD2','searsia_lucida_b_LOD2','searsia_lucida_c_LOD2']);P=[];z=1.0
    v,f=[],[];lathe(v,f,[(.2,-.2),(.15,4),(.05,H-1)],n=9);tr=mesh('tr',v,f,asset('jacaranda_tree','jacaranda_tree_trunk_LOD1').materials[0],True)
    while z<H-1.2:
        q=math.sin(math.pi*min(1,.12+.86*z/H)**.8);r=.40+.62*q
        for k in range(2): a=R.random()*6.28;P.append((R.choice(bush),Matrix.Translation((.22*math.cos(a),.22*math.sin(a),z+R.uniform(-.2,.2)))@Matrix.Rotation(R.random()*6.28,4,'Z')@Matrix.Diagonal((r,r,1.15,1))))
        z+=.95
    P.append((tr,Matrix.Identity(4)));return merged('poplar',P)
def imported(D):
    """distance haze for materials that came with models"""
    for m in bpy.data.materials:
        if 'hz' in m or not m.use_nodes: continue
        nt=NT.__new__(NT);nt.t=m.node_tree;out=[n for n in nt.t.nodes if n.type=='OUTPUT_MATERIAL']
        if any(n.type=='EMISSION' for n in nt.t.nodes) or not out: continue
        o=next((x for x in out if x.is_active_output),out[0])
        if not o.inputs[0].links: continue
        m['hz']=1;sf=o.inputs[0].links[0].from_socket;cd=nt.n('ShaderNodeCameraData').outputs['View Distance']
        e=maths(nt,'EXPONENT',maths(nt,'MULTIPLY',cd,-1/D),0.0);k=maths(nt,'MULTIPLY',maths(nt,'SUBTRACT',1.0,e),maths(nt,'MULTIPLY',nt.n('ShaderNodeLightPath').outputs['Is Camera Ray'],.9))
        # keep holes in leaf cards open: haze only where the surface is
        for d in nt.t.nodes:
            if d.type=='BSDF_PRINCIPLED' and d.inputs['Alpha'].links:
                al=d.inputs['Alpha'].links[0].from_socket;k=maths(nt,'MULTIPLY',k,al);break
        em=nt.n('ShaderNodeEmission',{'Color':(*lib.HAZE,1)});nt.set(o,0,nt.n('ShaderNodeMixShader',{0:k,1:sf,2:em.outputs[0]}).outputs[0])
def scaled(m,s,dz=0,name='tree'): n=m.copy();n.name=name;n.transform(Matrix.Translation((0,0,dz))@Matrix.Diagonal((*s,1)));return n
def trees(D,n=0,big=1):
    """(poplars, mulberries and elms) about 12 and 6-8 m high"""
    isl=asset('island_tree_02','island_tree_02_LOD1');jac=asset('jacaranda_tree','jacaranda_tree_LOD1')
    return [poplar(i,12.5+i) for i in range(2)],[scaled(isl,(1.75,1.75,2.1)),scaled(jac,(.36,.36,.42)),scaled(isl,(-1.6,1.8,2.3))]
def scatter(name,m,pts,smin,smax,seed=0):
    R=random.Random(seed)
    for p in pts: q=R.uniform(smin,smax);o=obj(name,R.choice(m),p,R.random()*6.28,(q,q,q))
def props():
    P={'basket':asset('wicker_basket_01','wicker_basket_01'),'bucket':asset('wooden_bucket_02','wooden_bucket_02'),'vase':asset('antique_ceramic_vase_01','antique_ceramic_vase_01'),'apple':asset('food_apple_01','food_apple_01'),'pom':asset('food_pomegranate_01','food_pomegranate_01'),'chest':asset('treasure_chest','treasure_chest') if 0 else None,'crate':asset('wooden_crate_01','wooden_crate_01'),
       'goblet':asset('brass_goblets','brass_goblet_01'),'grass':asset('grass_medium_01',['grass_medium_01_mid_a_LOD0','grass_medium_01_mid_b_LOD0','grass_medium_01_tall_a_LOD0','grass_medium_01_large_a_LOD1']),'weed':asset('shrub_04',['shrub_04_d_LOD1']),'bush':asset('searsia_lucida',['searsia_lucida_d_LOD1','searsia_lucida_c_LOD1','searsia_lucida_a_LOD1'])}
    m=pbr('jar',[('clay_plaster',.8,(1.5,1.15,.95)),('dirt_floor',.7,(.62,.50,.42))],300,.004,macro=.5,obj_space=True,rough=.8);v=P['vase'].copy();v.materials.clear();v.materials.append(m);P['vase']=v
    return P
def canalwater(D):
    m=bpy.data.materials.new('canalwater');nt=NT(m);p=nt.n('ShaderNodeNewGeometry').outputs['Position'];mp=nt.n('ShaderNodeMapping',{'Vector':p,'Scale':(1.6,.75,1)}).outputs[0]
    a=nt.n('ShaderNodeTexNoise',{'Vector':mp,'Scale':2.2,'Detail':4.0,'Roughness':.55,'Distortion':.6},noise_dimensions='4D');a.name='W4';m['w']='W4'
    b=nt.n('ShaderNodeBump',{'Strength':.35,'Distance':.05,'Height':a.outputs[0]}).outputs[0]
    n2=nt.n('ShaderNodeTexNoise',{'Vector':p,'Scale':.7,'Detail':5.0}).outputs[0]
    s=nt.n('ShaderNodeBsdfPrincipled',{'Base Color':ramp(nt,n2,[(.3,(.070,.075,.045)),(.7,(.13,.115,.065))]),'Roughness':.045,'IOR':1.33,'Normal':b}).outputs[0];finish(nt,s,D,flat=(.12,.11,.07));return m
