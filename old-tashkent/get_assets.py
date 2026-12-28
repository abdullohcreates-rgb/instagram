"""Downloads the free (CC0) textures, sky, models and body mesh into build/assets: about 420 MB."""
import json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
A=os.environ.get('ASSETS',os.path.join(os.path.dirname(os.path.abspath(__file__)),'build','assets'))
UA='archviz-research/0.1';API='https://api.polyhaven.com/files/';MH='https://raw.githubusercontent.com/makehumancommunity/mpfb2/master/src/mpfb/data/'
TEX=['clay_block_wall','clay_plaster','dirt_floor','brown_mud_dry','mud_cracked_dry_03','medieval_red_brick','brown_planks_03','rough_wood','reed_roof_04','gravelly_sand']
MODELS=['jacaranda_tree','island_tree_02','searsia_lucida','shrub_04','grass_medium_01','wicker_basket_01','wooden_bucket_02','antique_ceramic_vase_01','brass_goblets','food_apple_01','food_pomegranate_01','wooden_crate_01']
BODY=['3dobjs/base.obj','rigs/standard/rig.default.json','rigs/standard/weights.default.json']+[f'targets/macrodetails/{a}.target.gz' for a in('asian-male-young','asian-male-old','universal-male-young-averagemuscle-averageweight','universal-male-old-averagemuscle-averageweight')]
def info(n): return json.loads(subprocess.run(['curl','-sS','-f','-m','30','-A',UA,API+n],capture_output=True,text=True,check=True).stdout)
def tex(n):
    j=info(n);r='1k' if n=='hessian_230' else '2k';return [(j[k][r]['jpg']['url'],f'tex/{n}_{k}.jpg') for k in('Diffuse','Displacement') if k in j]
def model(n):
    b=info(n)['blend']['1k']['blend'];o=[(b['url'],f'mod/{n}/{n}.blend')]
    for p,q in b.get('include',{}).items():
        if '..' in p or p.startswith('/'): raise ValueError(p)
        o.append((q['url'],f'mod/{n}/{p}'))
    return o
def get(a):
    u,p=a;p=os.path.join(A,p)
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True);subprocess.run(['curl','-sS','-f','-m','300','-A',UA,'-o',p+'.part',u],check=True);os.rename(p+'.part',p)
with ThreadPoolExecutor(8) as x:
    jobs=[q for l in x.map(tex,TEX+['hessian_230']) for q in l]+[q for l in x.map(model,MODELS) for q in l]
    jobs+=[(info('kloofendal_48d_partly_cloudy_puresky')['hdri']['4k']['hdr']['url'],'sky.hdr')]+[(MH+p,'makehuman/'+p) for p in BODY]
    list(x.map(get,jobs))
print(len(jobs),'files in',A)
