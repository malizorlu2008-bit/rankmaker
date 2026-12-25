import json,urllib.request as U,os,concurrent.futures as F
def j(a): return json.load(U.urlopen(U.Request(f'https://api.polyhaven.com/files/{a}',headers={'User-Agent':'asset-fetch'}),timeout=60))
def g(u,p):
    if os.path.exists(p) and os.path.getsize(p)>0: return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    d=U.urlopen(U.Request(u,headers={'User-Agent':'asset-fetch'}),timeout=180).read();open(p,'wb').write(d)
T="plastered_wall_04 medieval_blocks_02 castle_wall_varriation old_stone_wall stone_wall_04 rustic_stone_wall_02 white_sandstone_blocks_02 large_sandstone_blocks_01 square_brick_floor terracotta_floor_tiles medieval_red_brick wood_planks oak_wood_planks medieval_wood patterned_cobblestone_02 rectangular_paving stone_pavers brown_mud_dry grass_path_2 aerial_grass_rock rocky_terrain_02 leafy_grass sparse_grass coast_sand_rocks_02 clay_plaster white_plaster_rough_01 quatrefoil_jacquard_fabric plaster_stone_wall_01 withered_grass".split()
M="island_tree_01 island_tree_02 jacaranda_tree tree_small_02 shrub_01 shrub_02 shrub_03 shrub_04 grass_medium_01 grass_medium_02 coast_rocks_01 coast_land_rocks_02 boulder_01 brass_vase_01 brass_diya_lantern brass_goblets brass_candleholders antique_ceramic_vase_01 throw_pillows_01 lantern_chandelier_01 metal_jug flower_heliophila namaqualand_boulder_02 coast_rocks_05".split()
H="kloofendal_48d_partly_cloudy_puresky qwantani_late_afternoon_puresky qwantani_dusk_1_puresky belfast_sunset_puresky kloofendal_43d_clear_puresky qwantani_dusk_2_puresky".split()
def tex(a):
    try:
        d=j(a)
        for k,n in(('Diffuse','d'),('nor_gl','n'),('Rough','r')):
            if k in d: g(d[k]['2k']['jpg']['url'],f'tex/{a}_{n}.jpg')
        return a,'ok'
    except Exception as e:return a,repr(e)[:80]
def mod(a):
    try:
        d=j(a);r='1k';b=d['blend'][r]['blend'];g(b['url'],f'mod/{a}/{a}.blend');s=b['size']
        for p,i in b['include'].items(): g(i['url'],f'mod/{a}/{p}');s+=i['size']
        return a,s//1000000
    except Exception as e:return a,repr(e)[:80]
def hdr(a):
    try:
        d=j(a);g(d['hdri']['4k']['hdr']['url'],f'hdri/{a}.hdr');return a,'ok'
    except Exception as e:return a,repr(e)[:80]
with F.ThreadPoolExecutor(12) as x:
    for r in list(x.map(tex,T))+list(x.map(mod,M))+list(x.map(hdr,H)): print(*r,end=' | ')
