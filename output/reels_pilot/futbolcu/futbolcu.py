"""Hikâye: 51. dakika, arkadan müdahale, kaval + baldır kemiği kırılır. Çivi, iyileşme, sahaya dönüş.

Kurgusal oyuncu (isim yok). Model: BodyParts3D (DBCLS; CC BY-SA 2.1 JP), sol tibia FMA24478, sol fibula FMA24481.
Kaynaklar (PubMed'den doğrulandı):
  Robertson GA, Wood AM. Return to Sport After Tibial Shaft Fractures: A Systematic Review. Sports Health 2016;8(4):324-30.
    PMID 27340245 — tam metin: IM çivileme ile dönüş oranı %88, ortalama dönüş 41 hafta; cerrahi sonrası dönüş 12-54 hafta.
    (Tüm sporcular; yalnız futbolcu değil.)
  Marsell R, Einhorn TA. The biology of fracture healing. Injury 2011. PMID 21489527 — iyileşme evreleri.
Kesit dokusu temsilidir. Font: IBM Plex (TDC 2018, OFL).
Kullanım: python futbolcu.py <ffmpeg> <çıktı.mp4> [--kare]
"""
import glob, math, os, subprocess, sys, wave
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from skimage import filters
IMZA = open(os.path.expanduser("~/.reels_imza")).read().strip() if os.path.exists(os.path.expanduser("~/.reels_imza")) else ""  # kanal imzasi depoda tutulmaz

FF, OUT = sys.argv[1], sys.argv[2]
B = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(B, "fontlar")
W, H, FPS, SURE = 1080, 1920, 30, 35.0
N = int(SURE * FPS)
SS = 1.5
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def ar(t, a, b): return ease((t - a) / (b - a))
def serif(b, it=False):
    return ImageFont.truetype(os.path.join(FD, "IBMPlexSerif-MediumItalic.ttf" if it else "IBMPlexSerif-SemiBold.ttf"), b)
def sans(b, ag=600):
    f = ImageFont.truetype(os.path.join(FD, "IBMPlexSans-VF.ttf"), b); f.set_variation_by_axes([ag, 100]); return f
KAGIT, MUREKKEP, SOLUK, CIZGI = "#EBEBEB", "#181818", "#808080", "#C9C9C9"
BORDO = "#7C2A2C"

# ---------------- tibia: hizalama (kesit düzlemi y=0 kameraya bakar) ----------------
fm = pv.read(os.path.join(B, "iskelet", "FMA24478.stl")).clean()
fm = fm.smooth_taubin(n_iter=150, pass_band=0.008).subdivide(1, "loop").smooth_taubin(n_iter=60, pass_band=0.02)
ORIG = fm.points.copy()
Pm = fm.points - fm.points.mean(0)
_, v = np.linalg.eigh(np.cov(Pm.T)); ez = v[:, 2] * np.sign(v[2, 2]); ex = v[:, 1]; ey = np.cross(ez, ex)
fm.points = (Pm @ np.vstack([ex, ey, ez]).T) * 0.62
fm.translate((0, 0, -fm.bounds[4]), inplace=True)
merk = []
for zz in np.linspace(fm.bounds[4] + 8, fm.bounds[5] - 4, 40):
    m = fm.points[np.abs(fm.points[:, 2] - zz) < 2.5]
    if len(m): merk.append(m.mean(0))
merk = np.array(merk); mm = merk.mean(0)
_, vv = np.linalg.eigh(np.cov((merk - mm).T)); nrm = vv[:, 0]
if nrm[1] < 0: nrm = -nrm
eks = np.array([0, 0, 1.0]) - nrm * nrm[2]; eks /= np.linalg.norm(eks); exx = np.cross(nrm, eks)
fm.points = (fm.points - mm) @ np.vstack([exx, nrm, eks]).T
fm.translate((-np.mean(fm.bounds[:2]), 0, -fm.bounds[4] + 2), inplace=True)
fm = fm.compute_normals(auto_orient_normals=True)
A = fm.points.copy()
ma, mo = A.mean(0), ORIG.mean(0); Ac, Oc = A - ma, ORIG - mo
U, S_, Vt = np.linalg.svd(Oc.T @ Ac / len(A)); Dm = np.eye(3); Dm[2, 2] = np.sign(np.linalg.det(U @ Vt))
Rr = U @ Dm @ Vt; olc = np.trace(np.diag(S_) @ Dm) / (Ac ** 2).sum(1).mean()
def hizala(m):
    m = m.copy(); m.points = ((m.points - mo) @ Rr) / olc + ma; return m

# kırık: gövdenin alt-orta kısmı (futbolda tipik), tırtıklı hat
FB = fm.bounds
KZ = FB[4] + (FB[5] - FB[4]) * 0.42
sh = fm.points[np.abs(fm.points[:, 2] - KZ) < 3]
KM = np.array([(sh[:, 0].min() + sh[:, 0].max()) / 2, (sh[:, 1].min() + sh[:, 1].max()) / 2, KZ])
KR = float(max(sh[:, 0].max() - sh[:, 0].min(), sh[:, 1].max() - sh[:, 1].min()) / 2)
def jag(x, y=0.0):
    return 2.6 * np.sin(x * 0.6) + 1.5 * np.sin(x * 1.4 + 1.0) + 2.0 * (np.cos(y * 0.7) - 1.0) + (x - KM[0]) * 0.35   # hafif oblik
def bol(m, z0, j):
    m = m.copy(); p = m.points; m["s"] = p[:, 2] - z0 - j(p[:, 0], p[:, 1])
    u = m.clip_scalar(scalars="s", value=0.0, invert=False).extract_surface(algorithm="dataset_surface").compute_normals()
    a = m.clip_scalar(scalars="s", value=0.0, invert=True).extract_surface(algorithm="dataset_surface").compute_normals()
    return u, a
ARKA = fm.clip(normal=(0, -1, 0), origin=(0, 0, 0)).extract_surface(algorithm="dataset_surface")
ON = fm.clip(normal=(0, 1, 0), origin=(0, 0, 0)).extract_surface(algorithm="dataset_surface")
ARKA_U, ARKA_A = bol(ARKA, KZ, jag); ON_U, ON_A = bol(ON, KZ, jag)
X0, X1, Z0, Z1 = FB[0] - 2, FB[1] + 2, FB[4] - 2, FB[5] + 2

# fibula (vücut içinde, hizalı çerçevede), kırık tibiadan biraz yukarıda
FIB = hizala(pv.read(os.path.join(B, "iskelet", "FMA24481.stl")).clean().smooth_taubin(n_iter=60, pass_band=0.05)).compute_normals()
FZ = KZ + 22
FIB_U, FIB_A = bol(FIB, FZ, lambda x, y: 1.5 * np.sin(x * 0.9) + 1.0 * np.cos(y * 0.8))

# ---------------- beden: forma boyalı (opak) + cam (saydam), iskelet ----------------
def yukle(ad, uret):
    yol = os.path.join(B, ad)
    if os.path.exists(yol): return pv.read(yol)
    m = uret(); m.save(yol); return m
def forma_renkleri(m):
    p = m.points; x, z = p[:, 0], p[:, 2]; ax = np.abs(x)
    renk = np.tile(np.array([205, 182, 158], np.uint8), (len(p), 1))          # ten (mat, sıcak heykel tonu)
    bordo = (124, 42, 44); krem = (233, 226, 210); koyu = (34, 34, 38)
    renk[(z < 72)] = koyu                                                     # krampon
    renk[(z >= 72) & (z < 400) & (ax < 200)] = bordo                          # tozluk
    renk[(z >= 380) & (z < 400) & (ax < 200)] = krem                          # tozluk bandı
    renk[(z >= 690) & (z < 930) & (ax < 205)] = (32, 57, 92)                  # şort: sitenin laciverti
    govde = (z >= 930) & (z < 1405) & (ax < 195)
    kol = (z >= 1150) & (z < 1405) & (ax >= 170)
    renk[govde | kol] = bordo                                                 # forma + kısa kol
    renk[(z >= 1385) & (z < 1405) & (ax < 70)] = krem                         # yaka
    renk[(z >= 1150) & (z < 1170) & (ax >= 170)] = krem                       # kol bandı
    m = m.copy(); m["forma"] = renk; return m
DERI = yukle("_f_deri3.vtp", lambda: hizala(forma_renkleri(pv.read(os.path.join(B, "_deri_temiz.vtp")))).compute_normals())   # boyama ORİJİNAL koordinatta
ISK = yukle("_f_iskelet.vtp", lambda: hizala(pv.read(os.path.join(B, "_iskelet_tf.vtp"))).compute_normals())
_ileri = np.array([0, -1.0, 0]) @ Rr; _ileri /= np.linalg.norm(_ileri[:2])
TETA0 = math.degrees(math.atan2(-1, 0) - math.atan2(_ileri[1], _ileri[0]))
GB = DERI.bounds
C = np.array([(GB[0] + GB[1]) / 2, (GB[2] + GB[3]) / 2, 0.0])
DERI = DERI.rotate_z(TETA0, point=tuple(C), inplace=False); ISK = ISK.rotate_z(TETA0, point=tuple(C), inplace=False)
FIB_U = FIB_U.rotate_z(TETA0, point=tuple(C), inplace=False); FIB_A = FIB_A.rotate_z(TETA0, point=tuple(C), inplace=False)
GB = DERI.bounds; ZEMIN = GB[4]
KAFA = np.array([(GB[0] + GB[1]) / 2, (GB[2] + GB[3]) / 2, GB[5]])
def tibia_dunya(p):   # hizalı tibia noktasının sahnedeki (beden içi) yeri
    q = np.array(p, float) - C; a = math.radians(TETA0)
    return C + np.array([q[0] * math.cos(a) - q[1] * math.sin(a), q[0] * math.sin(a) + q[1] * math.cos(a), q[2]])
KIRIK_DUNYA = tibia_dunya(KM)
DISARI = np.array([0.0, -760.0, 160.0]) + np.array([KIRIK_DUNYA[0], 0, 0]) * 0
DISARI = np.array([C[0] - KM[0], -760.0, 140.0])

# ---------------- kesit dokuları ----------------
def _alan(x0, x1, z0, z1, tw):
    th = int(tw * (z1 - z0) / (x1 - x0))
    XX, ZZ = np.meshgrid(np.linspace(x0, x1, tw), np.linspace(z1, z0, th))
    D = pv.PolyData(np.c_[XX.ravel(), np.zeros(XX.size), ZZ.ravel()]).compute_implicit_distance(fm)["implicit_distance"].reshape(th, tw)
    return XX, ZZ, D
def _gur(shape, sy, sx, tohum):
    g = filters.gaussian(np.random.default_rng(tohum).standard_normal(shape), sigma=(sy, sx)); return g / g.std()
def _taban_renk(XX, ZZ, D, n1, n2, kal=0.30):
    zn = (ZZ - Z0) / (Z1 - Z0)
    govde = np.clip(np.minimum(zn - 0.16, 0.80 - zn) / 0.08, 0, 1)
    ic = D < 0; der = -D; kab = 1.4 + 3.6 * govde
    kor = ic & (der < kab); ucta = 1 - govde
    sun = ic & ~kor & ((np.abs(n1) < kal * ucta) | (np.abs(n2) < kal * 0.6 * ucta))
    kirmizi = np.array([128, 34, 38]); sari = np.array([222, 176, 96])
    img = np.zeros(D.shape + (4,), np.uint8)
    img[..., :3] = (kirmizi * (1 - govde[..., None]) + sari * govde[..., None]).astype(np.uint8)
    img[..., 3] = np.where(ic, 255, 0)
    img[sun] = (246, 235, 212, 255); img[kor] = (236, 224, 198, 255)
    return img, kor, ic, govde
def quad(x0, x1, z0, z1, y):
    q = pv.PolyData(np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], float), faces=[4, 0, 1, 2, 3])
    q.active_texture_coordinates = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], np.float32); return q
def tex(arr):
    t = pv.Texture(np.flipud(arr)); t.interpolate = True; t.mipmap = True; return t
TX, TZ, TD = _alan(X0, X1, Z0, Z1, 560)
TABAN, _, _, _ = _taban_renk(TX, TZ, TD, _gur(TD.shape, 9, 4, 4), _gur(TD.shape, 4, 9, 5))
# çivi (intramedüller): kanal ekseninde, proksimalden distale
CIVI_R = KR * 0.32
CIVI_Z0, CIVI_Z1 = Z0 + (Z1 - Z0) * 0.07, Z1 - (Z1 - Z0) * 0.05
_kan = []
for zz in np.linspace(CIVI_Z0, CIVI_Z1, 30):
    s_ = fm.points[np.abs(fm.points[:, 2] - zz) < 2.5]
    _kan.append([(s_[:, 0].min() + s_[:, 0].max()) / 2, zz])
_kan = np.array(_kan)
def civi_x(z): return np.interp(z, _kan[:, 1], _kan[:, 0])

DX0, DX1 = KM[0] - KR * 3.2, KM[0] + KR * 3.2
DZ0, DZ1 = KZ - KR * 4.4, KZ + KR * 4.4
DXX, DZZ, DD = _alan(DX0, DX1, DZ0, DZ1, 1100)
D_TABAN, D_KOR, D_IC, D_GOV = _taban_renk(DXX, DZZ, DD, _gur(DD.shape, 14, 6, 14), _gur(DD.shape, 6, 14, 15))
D_DZ = DZZ - (KZ + jag(DXX))
_lek = _gur(DD.shape, 2.5, 2.5, 21); _hucre = _gur(DD.shape, 1.2, 1.2, 22)
_orgu1, _orgu2 = _gur(DD.shape, 5, 2.2, 23), _gur(DD.shape, 2.2, 5, 24)
D_CIVI = np.abs(DXX - civi_x(DZZ)) < CIVI_R
def _manson(kal, boy):
    prof = np.clip(1 - (D_DZ / max(boy, 1e-3)) ** 2, 0, None) * kal
    return (~D_IC) & (DD < prof)
_dok_ob = {}
def bolge_dokusu(acik, pihti, yumusak, sert, sekil, civi):
    key = tuple(round(v, 2) for v in (acik, pihti, yumusak, sert, sekil, civi))
    if key in _dok_ob: return _dok_ob[key]
    img = D_TABAN.copy().astype(np.float32)
    def boya(maske, renk, a=1.0):
        if a <= 0 or not maske.any(): return
        r = np.asarray(renk, np.float32)
        img[maske, :3] = img[maske, :3] * (1 - a) + (r[:3] if r.ndim == 1 else r[maske][:, :3]) * a
        img[maske, 3] = np.maximum(img[maske, 3], 255 * a)
    catlak = D_IC & (np.abs(D_DZ) < acik)
    p_ic = D_IC & ~D_KOR & (np.abs(D_DZ) < KR * 1.6); p_dis = _manson(KR * 0.55, KR * 2.0)
    pr = np.zeros(DD.shape + (3,), np.float32); pr[...] = (118, 22, 28); pr[_lek > 0.9] = (78, 12, 18); pr[_lek < -1.1] = (150, 40, 44)
    y_bolge = _manson(KR * 0.9 * yumusak, KR * 4.0) | (catlak if yumusak > 0.3 else np.zeros_like(catlak)) | (D_IC & ~D_KOR & (np.abs(D_DZ) < KR * 1.3 * yumusak))
    kik = np.zeros(DD.shape + (3,), np.float32); kik[...] = (206, 222, 228); kik[_hucre > 1.35] = (150, 178, 196)
    s_bolge = _manson(KR * 0.9 * (1 - 0.85 * sekil), KR * 4.0 * (1 - 0.35 * sekil)) | (D_IC & ~D_KOR & (np.abs(D_DZ) < KR * 1.3 * (1 - sekil)))
    og = np.zeros(DD.shape + (3,), np.float32); og[...] = (150, 52, 52); og[(np.abs(_orgu1) < 0.32) | (np.abs(_orgu2) < 0.24)] = (238, 224, 196)
    boya(catlak & (pihti < 0.05) & (yumusak < 0.05) & (sert < 0.05), (40, 10, 12), 1.0)
    if pihti > 0: boya(catlak | p_ic | p_dis, pr, pihti)
    if yumusak > 0: boya(y_bolge, kik, yumusak)
    if sert > 0: boya(s_bolge | (catlak & (sert > 0.3)), og, sert)
    if sekil > 0:
        boya(catlak & D_KOR | (D_IC & (np.abs(D_DZ) < acik + 1) & (-DD < 1.4 + 3.6 * D_GOV)), (236, 224, 198), sekil)
        boya(D_IC & ~D_KOR & (np.abs(D_DZ) < KR * 1.3), D_TABAN.astype(np.float32), ar(sekil, 0.4, 1.0))
    if civi > 0:   # çivi kesitte: titanyum grisi şerit (yukarıdan aşağı ilerler)
        uc = lerp(DZ1 + 40, DZ0 - 10, civi)
        boya(D_CIVI & (DZZ > uc), (150, 156, 166), 1.0)
        boya(D_CIVI & (DZZ > uc) & (np.abs(DXX - civi_x(DZZ)) < CIVI_R * 0.35), (196, 202, 210), 1.0)
    out = np.clip(img, 0, 255).astype(np.uint8); _dok_ob[key] = out; return out

# 3D manşon
_KN = ARKA.compute_normals(auto_orient_normals=True)
_yak = np.abs(_KN.points[:, 2] - KZ) < KR * 4.4
MT = _KN.extract_points(_yak, adjacent_cells=False).extract_surface(algorithm="dataset_surface").clean().compute_normals(auto_orient_normals=True, split_vertices=False)
_MP, _MN = MT.points.copy(), np.asarray(MT.point_data["Normals"]).copy()
_MGUR = np.sin(_MP[:, 0] * 0.9 + 1) * np.sin(_MP[:, 2] * 0.6) + 0.5 * np.sin(_MP[:, 1] * 1.7 + _MP[:, 2] * 1.1)
def manson_mesh(kal, boy, puruz):
    if kal < 0.2: return None
    dz = _MP[:, 2] - (KZ + jag(_MP[:, 0], _MP[:, 1]))
    prof = np.clip(1 - (dz / boy) ** 2, 0, None) * kal
    m = MT.copy(); m.points = _MP + _MN * (prof + puruz * _MGUR * (prof > 0.05) + 0.05)[:, None]
    keep = prof > 0.15
    if keep.sum() < 50: return None
    return m.extract_points(keep, adjacent_cells=False).extract_surface(algorithm="dataset_surface").compute_normals(auto_orient_normals=True)
def civi_mesh(ilerleme):
    """Yarım silindir çivi (arka yarıda, kesitten görünür) — yukarıdan aşağı kayar."""
    if ilerleme <= 0: return None
    uz = CIVI_Z1 - CIVI_Z0; ust = CIVI_Z1 + 60 * (1 - ilerleme); alt = ust - uz
    zs = np.linspace(alt, ust, 40); halka = []
    for zz in zs:
        cx = civi_x(np.clip(zz, CIVI_Z0, CIVI_Z1))
        for a in np.linspace(0, math.pi, 16): halka.append((cx + CIVI_R * math.cos(a), CIVI_R * math.sin(a) + 0.2, zz))
    g = pv.StructuredGrid(); arr = np.array(halka).reshape(40, 16, 3)
    g.points = arr.reshape(-1, 3, order="C"); g.dimensions = (16, 40, 1)
    return g.extract_surface(algorithm="dataset_surface").compute_normals()

# ---------------- stadyum ----------------
pl = pv.Plotter(off_screen=True, window_size=(int(W * SS), int(H * SS)))
pl.set_background("#05070c")
pl.enable_depth_peeling(10)
def cim(w=2048, h=2048):
    y = np.arange(h)[:, None]; serit = ((y // 128) % 2).astype(np.float32)
    a = np.array([65, 85, 47]); b = np.array([37, 70, 54])                    # sitenin zeytin + yeşili
    g = filters.gaussian(np.random.default_rng(7).standard_normal((h, w)), sigma=1.2) * 0.06
    img = (a * serit[..., None] + b * (1 - serit[..., None])) * (1 + g[..., None]) * np.ones((1, w, 1))
    img = np.clip(img, 0, 255).astype(np.uint8)
    d = ImageDraw.Draw(im := Image.fromarray(img)); d.line([(0, 1300), (w, 1300)], fill=(225, 225, 215), width=10)
    d.ellipse([w / 2 - 520, 1300 - 520, w / 2 + 520, 1300 + 520], outline=(225, 225, 215), width=10)
    return np.array(im)
SAHA = pv.Plane(center=(C[0], C[1] + 600, ZEMIN - 1), direction=(0, 0, 1), i_size=9000, j_size=9000).texture_map_to_plane(inplace=False)
pl.add_mesh(SAHA, texture=pv.Texture(cim()), ambient=0.25, diffuse=0.8, specular=0.05)
def tribun(w=3000, h=700):
    r = np.random.default_rng(9); img = np.zeros((h, w, 3), np.uint8); img[...] = (14, 16, 24)
    ys, xs = r.integers(80, h, 9000), r.integers(0, w, 9000)
    renk = r.choice(np.array([[124, 42, 44], [233, 226, 210], [32, 57, 92], [140, 69, 38], [60, 64, 76]]), 9000)
    for (yy, xx), c in zip(zip(ys, xs), renk): img[yy:yy + 5, xx:xx + 4] = c
    return img
for ang in (-35, 0, 35):
    a = math.radians(ang); merkez = C + np.array([math.sin(a) * 4200, math.cos(a) * 4200, ZEMIN + 600])
    tr = pv.Plane(center=tuple(merkez), direction=(-math.sin(a), -math.cos(a), 0.25), i_size=3000, j_size=1300).texture_map_to_plane(inplace=False)
    pl.add_mesh(tr, texture=pv.Texture(tribun()), ambient=0.35, diffuse=0.4)
for sx in (-2600, 2600):     # projektör kuleleri (parlak paneller)
    pl.add_mesh(pv.Box(bounds=(C[0] + sx - 30, C[0] + sx + 30, C[1] + 3600, C[1] + 3660, ZEMIN, ZEMIN + 2400)), color="#1a1d26")
    pl.add_mesh(pv.Box(bounds=(C[0] + sx - 260, C[0] + sx + 260, C[1] + 3560, C[1] + 3600, ZEMIN + 2350, ZEMIN + 2650)), color="#fffbe8", ambient=1.0, diffuse=0)
A_DERI = pl.add_mesh(DERI, scalars="forma", rgb=True, ambient=0.2, diffuse=0.82, specular=0.2, specular_power=18, smooth_shading=True)
A_CAM = pl.add_mesh(DERI.copy(), color="#a9c8e8", opacity=0.0, ambient=0.3, diffuse=0.55, specular=0.7, specular_power=35, smooth_shading=True)
A_ISK = pl.add_mesh(ISK, color="#e7dcc6", ambient=0.18, diffuse=0.8, specular=0.25, specular_power=20, smooth_shading=True)
A_FU = pl.add_mesh(FIB_U, color="#f3d9a6", ambient=0.35, diffuse=0.8, smooth_shading=True)
A_FA = pl.add_mesh(FIB_A, color="#f3d9a6", ambient=0.35, diffuse=0.8, smooth_shading=True)
KEMIK = dict(color="#efe1c3", ambient=0.22, diffuse=0.85, specular=0.35, specular_power=28, smooth_shading=True)
A_TAM = pl.add_mesh(fm, **KEMIK)
PAR = {ad: pl.add_mesh(m, **KEMIK) for ad, m in (("au", ARKA_U), ("aa", ARKA_A), ("ou", ON_U), ("oa", ON_A))}
for a in PAR.values(): a.backface_prop = pv.Property(color="#a38c6c", ambient=0.35, diffuse=0.6)
A_TABAN = pl.add_mesh(quad(X0, X1, Z0, Z1, -0.25), texture=tex(TABAN), ambient=0.55, diffuse=0.55)
A_BOLGE = pl.add_mesh(quad(DX0, DX1, DZ0, DZ1, -0.4), texture=tex(bolge_dokusu(0, 0, 0, 0, 0, 0)), ambient=0.55, diffuse=0.55)
TIBIA = [A_TAM, A_TABAN, A_BOLGE] + list(PAR.values())
for a in TIBIA: a.SetOrigin(*C)
pl.remove_all_lights()
pl.add_light(pv.Light(position=(C[0] - 2600, C[1] + 3500, ZEMIN + 2600), focal_point=(C[0], C[1], ZEMIN + 800), color="#f4f6ff", intensity=0.95))   # projektör (arka-sol)
pl.add_light(pv.Light(position=(C[0] + 2600, C[1] + 3500, ZEMIN + 2600), focal_point=(C[0], C[1], ZEMIN + 800), color="#dfe8ff", intensity=0.7))    # projektör (arka-sağ): kontur
pl.add_light(pv.Light(position=(C[0] - 900, C[1] - 1800, ZEMIN + 900), focal_point=(C[0], C[1] - 300, ZEMIN + 500), color="#ffe2bf", intensity=0.65))  # sıcak ön-yan
pl.add_light(pv.Light(position=(C[0] + 600, C[1] - 2000, ZEMIN + 300), focal_point=(C[0], C[1] - 500, ZEMIN + 300), color="#ffffff", intensity=0.22))

# ---------------- zaman çizelgesi ----------------
DARBE = 3.0; KIRIL = 3.55
CIKIS = (4.7, 5.6); ACILIS = (5.9, 7.0)
CIVI = (7.0, 9.4)
EVRE = [(9.6, 13.5), (13.5, 17.5), (17.5, 21.5), (21.5, 25.0)]
DONUS = (25.0, 27.0)            # kemik bacağa geri döner
def evre_degerleri(t):
    acik = 1.3 * min(1, max(0, (t - KIRIL) / 0.15)) * (1 - ar(t, 19.0, 22.0))
    pihti = ar(t, 9.6, 11.0) * (1 - ar(t, 14.0, 16.0))
    yumusak = ar(t, 13.6, 15.6) * (1 - ar(t, 18.0, 20.0))
    sert = ar(t, 18.0, 20.0) * (1 - ar(t, 23.0, 24.8))
    sekil = ar(t, 21.7, 24.8)
    civi = ar(t, CIVI[0], CIVI[1])
    return acik, pihti, yumusak, sert, sekil, civi
def tibia_poz(t):
    if t < CIKIS[0]: return TETA0, np.zeros(3), 0.0
    if t < DONUS[0]:
        u = min(1.0, (t - CIKIS[0]) / (CIKIS[1] - CIKIS[0])); k = 1 - (1 - u) ** 3
        return lerp(TETA0, 0, k), DISARI * k + np.array([0, 0, math.sin(u * math.pi) * 60]), k
    u = ar(t, *DONUS); return lerp(0, TETA0, u), DISARI * (1 - u), 1 - u
def rontgen(t):   # 0 = formalı beden, 1 = cam beden + iskelet
    return ar(t, 3.3, 4.3) * (1 - ar(t, 26.3, 27.6))

def kamera(t):
    bel = np.array([C[0], C[1], ZEMIN + 900]); bacak = tibia_dunya(KM) + np.array([0, 0, 0])
    if t < DARBE:          # yayın kamerası: alçak açı, yavaş yaklaşma
        u = ar(t, 0, DARBE)
        return np.array([C[0] + lerp(900, 420, u), C[1] - lerp(3200, 2100, u), ZEMIN + lerp(700, 520, u)]), bel * (1 - u * 0.3) + bacak * u * 0.3
    if t < 4.6:            # darbe: hızlı yaklaşma sol bacağa
        u = 1 - (1 - min(1, (t - DARBE) / 0.35)) ** 3
        hedef = bacak + np.array([0, 0, 60])
        o = (bel * 0.7 + bacak * 0.3) * (1 - u) + hedef * u
        p = np.array([C[0] + 420, C[1] - 2100, ZEMIN + 520]) * (1 - u) + (hedef + np.array([260, -820, 120])) * u
        return p, o
    D = DISARI; odak_k = D + KM
    if t < 7.0:
        u = ar(t, 4.6, 7.0); hedef = bacak + np.array([0, 0, 60])
        o = hedef * (1 - u) + odak_k * u
        g = math.radians(lerp(20, -22, u)); r = lerp(860, 280, u)
        return o + np.array([math.sin(g) * r, -math.cos(g) * r, lerp(120, 40, u)]), o
    if t < DONUS[0]:
        g = math.radians(lerp(-22, 18, ar(t, 7.0, 25.0)))
        itme = sum(max(0, 1 - abs(t - (a + 0.9)) / 1.1) for a, _ in EVRE) * 16
        r = 280 - itme
        return odak_k + np.array([math.sin(g) * r, -math.cos(g) * r, 40]), odak_k
    # dönüş: geri çekil, oyuncu tekrar sahada
    u = ar(t, DONUS[0], 29.0)
    o = odak_k * (1 - u) + bel * u
    g = math.radians(lerp(18, -10, u)); r = lerp(280, 2300, u)
    return o + np.array([math.sin(g) * r, -math.cos(g) * r, lerp(40, -300, u)]), o
def _el(t, g):
    return np.array([math.sin(t * 1.1) + 0.5 * math.sin(t * 2.3 + 1), math.sin(t * 0.9 + 2) + 0.4 * math.sin(t * 3.1), 0.6 * math.sin(t * 1.5 + 4)]) * g

def kare(fr):
    t = fr / FPS
    aci, poz, disari = tibia_poz(t)
    kirik = t >= KIRIL
    acik, pihti, yumusak, sert, sekil, civi = evre_degerleri(t)
    x = rontgen(t)
    A_DERI.prop.opacity = 1 - x; A_DERI.SetVisibility(x < 0.99)
    A_CAM.prop.opacity = 0.14 * x * (1 - 0.5 * disari); A_CAM.SetVisibility(x > 0.01)
    for a in (A_ISK,): a.SetVisibility(x > 0.01); a.prop.opacity = x; a.prop.diffuse = lerp(0.8, 0.35, disari)
    # fibula: kırılınca parçalar hafif ayrılır; röntgende sıcak renkle vurgulu
    fa = 1.6 * min(1, max(0, (t - KIRIL) / 0.12)) * (1 - ar(t, 19.0, 22.0))
    for a, s in ((A_FU, 1), (A_FA, -1)):
        a.SetVisibility(x > 0.01); a.prop.opacity = x; a.SetPosition(0, 0, s * fa * 0.5)
    A_TAM.SetVisibility(not kirik)
    for a in PAR.values(): a.SetVisibility(kirik)
    for a in TIBIA: a.SetOrientation(0, 0, aci); a.SetPosition(*poz)
    A_TAM.prop.opacity = 1.0
    for a in (A_TAM, *PAR.values()):    # beden içindeyken röntgende sıcak vurgu, formalıyken gizli (deri örter)
        a.prop.color = "#f6d9a2" if disari < 0.5 else "#efe1c3"
    for ad, s in (("au", 1), ("ou", 1), ("aa", -1), ("oa", -1)):
        PAR[ad].SetPosition(*(poz + np.array([0, 0, s * acik * 0.5])))
    ay = ar(t, *ACILIS) * (1 - ar(t, DONUS[0] - 0.8, DONUS[0]))
    for ad in ("ou", "oa"):
        PAR[ad].SetPosition(*(np.array(PAR[ad].GetPosition()) + np.array([150 * ay, -70 * ay, 10 * ay])))
        PAR[ad].prop.opacity = 1 - ay; PAR[ad].SetVisibility(kirik and ay < 0.98)
    A_TABAN.SetVisibility(kirik and ay > 0.02); A_BOLGE.SetVisibility(kirik and ay > 0.02)
    A_BOLGE.texture = tex(bolge_dokusu(acik, pihti, yumusak, sert, sekil, civi)); A_BOLGE.GetMapper().Modified()
    def koy(ad, mesh, **kw):
        if mesh is None or ay < 0.02: pl.remove_actor(ad); return
        a = pl.add_mesh(mesh, name=ad, **kw); a.SetPosition(*poz)
    koy("m_pihti", manson_mesh(KR * 0.55 * pihti, KR * 2.0, 0.5) if pihti > 0.03 else None,
        color="#6e141a", opacity=0.9 * min(1, pihti * 1.4), ambient=0.25, diffuse=0.7, specular=0.7, specular_power=45, smooth_shading=True)
    koy("m_yumusak", manson_mesh(KR * 0.9 * yumusak, KR * 4.0, 0.35) if yumusak > 0.03 else None,
        color="#cfe0e8", opacity=min(1, yumusak * 1.3), ambient=0.3, diffuse=0.75, specular=0.5, specular_power=30, smooth_shading=True)
    s_kal = KR * 0.9 * (1 - 0.85 * sekil) * min(1, sert * 1.6 + (sekil > 0))
    koy("m_sert", manson_mesh(s_kal, KR * 4.0 * (1 - 0.35 * sekil), 0.9) if (sert > 0.03 and s_kal > 0.3) else None,
        color="#eedcb8", opacity=min(1, sert * 1.5), ambient=0.25, diffuse=0.85, specular=0.3, specular_power=20, smooth_shading=True)
    koy("civi", civi_mesh(civi) if civi > 0 else None, color="#9aa2ad", ambient=0.25, diffuse=0.6, specular=0.9, specular_power=60, smooth_shading=True)
    kp, ko = kamera(t); kp = kp + _el(t, 1.4 if t > 5 else 3.0); ko = ko + _el(t + 7, 0.4)
    sars = np.zeros(3)
    if DARBE <= t < DARBE + 0.5: sars = np.array([10, -6, 8]) * (1 if fr % 2 else -1) * (1 - (t - DARBE) / 0.5)
    pl.camera_position = [tuple(kp + sars), tuple(ko + sars), (0, 0, 1)]; pl.camera.view_angle = 36
    pl.renderer.ResetCameraClippingRange(); pl.render()
    ham = pl.screenshot(return_img=True)
    img = Image.fromarray(odak(ham, pl.get_image_depth(fill_value=None), np.linalg.norm(ko - kp)))
    img = ton(img.resize((W, H), Image.LANCZOS), fr, t)
    if DARBE <= t < DARBE + 0.18: img = Image.blend(img, Image.new("RGB", img.size, (255, 250, 245)), 0.3 * (1 - (t - DARBE) / 0.18))
    return yazi_katmani(img.convert("RGBA"), t)

def odak(rgb, derinlik, f):
    d = np.abs(np.nan_to_num(derinlik, nan=1e5))
    if d.shape != rgb.shape[:2]: d = np.array(Image.fromarray(d.astype(np.float32)).resize((rgb.shape[1], rgb.shape[0])))
    fark = np.clip((d - f) / (f * 0.7), 0, 1) ** 1.1 + np.clip((f - d) / (f * 0.45), 0, 1) * 0.6
    im = Image.fromarray(rgb)
    b1 = np.asarray(im.filter(ImageFilter.GaussianBlur(5 * SS))).astype(np.float32)
    b2 = np.asarray(im.filter(ImageFilter.GaussianBlur(13 * SS))).astype(np.float32)
    a = np.clip(fark, 0, 1)[..., None]; o = rgb.astype(np.float32)
    out = np.where(a < 0.5, o * (1 - a * 2) + b1 * (a * 2), b1 * (1 - (a - 0.5) * 2) + b2 * ((a - 0.5) * 2))
    return np.clip(out, 0, 255).astype(np.uint8)
_X = np.linspace(-1, 1, W)[None, :]; _Y = np.linspace(-1, 1, H)[:, None]
VINYET = (1 - 0.42 * np.clip((_X ** 2 * 0.9 + _Y ** 2 * 0.55) - 0.15, 0, 1))[..., None]
_ISIK = np.clip(1 - np.abs((_X * 0.8 + _Y * 0.55) + 0.55) / 0.35, 0, 1)[..., None] * np.array([1.0, 0.88, 0.7])[None, None, :]
def ton(img, fr, t):
    a = np.asarray(img).astype(np.float32) / 255.0
    a = (a * VINYET) ** 0.95
    a = 1 - (1 - a) * (1 - _ISIK * 0.05)
    a = a + np.random.default_rng(fr).normal(0, 0.006, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))

# ---------------- yazı ----------------
def sar(d, s, f, en):
    out, su = [], ""
    for k in s.split():
        dn = (su + " " + k).strip()
        if d.textlength(dn, font=f) <= en or not su: su = dn
        else: out.append(su); su = k
    return out + [su]
KREM = (243, 232, 210); GRI = (190, 196, 210)
RENK = dict(mac=(232, 160, 150), civi=(176, 186, 200), e1=(220, 110, 110), e2=(170, 205, 222), e3=(232, 208, 160), e4=(150, 210, 170), donus=(150, 210, 170))
GECIS = 0.5
def _alfa(t, a, b): return int(255 * ease(min((t - a) / GECIS, (b - t) / GECIS, 1)))
def golgeli(k, xy, s, f, renk, alfa):
    g = Image.new("RGBA", k.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text((xy[0] + 2, xy[1] + 3), s, font=f, fill=(0, 0, 0, int(alfa * 0.7)))
    k.alpha_composite(g.filter(ImageFilter.GaussianBlur(7))); ImageDraw.Draw(k).text(xy, s, font=f, fill=tuple(renk[:3]) + (alfa,))
def blok(k, t, a, b, ust, baslik, alt=None, renk=(232, 160, 150), y=200):
    alfa = _alfa(t, a, b)
    if alfa <= 0: return
    kay = (1 - ease(min(1, (t - a) / 0.7))) * 10; x = 84; d = ImageDraw.Draw(k)
    golgeli(k, (x, y + kay), "  ".join(ust.upper()), sans(28, 600), renk, alfa)
    d.line([(x, y + 44 + kay), (x + 64, y + 44 + kay)], fill=tuple(renk) + (alfa,), width=3)
    yy = y + 66 + kay
    for satir in sar(d, baslik, serif(80), W - 2 * x): golgeli(k, (x, yy), satir, serif(80), KREM, alfa); yy += 96
    if alt:
        for satir in sar(d, alt, sans(38, 500), W - 2 * x): golgeli(k, (x, yy + 10), satir, sans(38, 500), GRI, alfa); yy += 52
def rozet(k, s, alfa):
    if alfa <= 0: return
    d = ImageDraw.Draw(k); f = sans(26, 600); s = "  ".join(s.upper()).replace("     ", "   ")
    w = d.textlength(s, font=f) + 48; x = (W - w) / 2; y = 1600; h = 58
    d.rounded_rectangle([x, y, x + w, y + h], 29, fill=(8, 12, 20, int(alfa * 0.8)))
    for xx in range(int(x + 22), int(x + w - 22), 16):
        d.line([(xx, y), (xx + 8, y)], fill=(232, 200, 200, alfa), width=2); d.line([(xx, y + h), (xx + 8, y + h)], fill=(232, 200, 200, alfa), width=2)
    d.text((x + 24, y + 14), s, font=f, fill=(232, 210, 210, alfa))
def sayac(k, t, a, b, ust, deger, renk, y=1430):
    alfa = int(_alfa(t, a, b) * 0.92)
    if alfa <= 0: return
    golgeli(k, (84, y), "  ".join(ust.upper()), sans(24, 600), GRI, alfa)
    golgeli(k, (84, y + 34), deger, serif(72), renk, alfa)
def yazi_katmani(img, t):
    k = Image.new("RGBA", img.size, (0, 0, 0, 0))
    blok(k, t, 0.3, 3.2, "minute 51", "A tackle from behind.", None, RENK["mac"])
    blok(k, t, 3.4, 6.8, "x-ray", "Shin bone and fibula: broken.", None, RENK["mac"])
    blok(k, t, 7.0, 9.6, "surgery", "A titanium rod goes inside the bone.", "Intramedullary nail: the most studied fix for this break.", RENK["civi"])
    blok(k, t, 9.6, 13.5, "stage 1 · blood clot", "Blood fills the gap and clots.", "Inflammation peaks in 24 hours, mostly done by day 7.", RENK["e1"])
    sayac(k, t, 9.6, 13.5, "time", ("%d h" % int(lerp(0, 24, ar(t, 10.0, 11.6)))) if t < 11.8 else "day %d" % int(lerp(2, 7, ar(t, 11.8, 13.1))), RENK["e1"])
    blok(k, t, 13.5, 17.5, "stage 2 · soft callus", "Soft cartilage bridges the break.", "Peaks around day 7–9 in animal studies.", RENK["e2"])
    sayac(k, t, 13.5, 17.5, "time", "day %d" % int(lerp(7, 9, ar(t, 13.9, 16.5))), RENK["e2"])
    rozet(k, "Paper 1 · Injury 2011", _alfa(t, 9.8, 12.0))
    blok(k, t, 17.5, 21.5, "stage 3 · hard callus", "Vessels grow in. It hardens into bone.", None, RENK["e3"])
    sayac(k, t, 17.5, 21.5, "time", "weeks", RENK["e3"])
    blok(k, t, 21.5, 25.0, "stage 4 · remodeling", "Over months, the bone reshapes itself.", None, RENK["e4"])
    sayac(k, t, 21.5, 25.0, "time", "months", RENK["e4"])
    blok(k, t, 25.0, 32.6, "back on the pitch?", "About 41 weeks on average.", "Athletes with a nail: 88% returned. Range after surgery: 12–54 weeks.", RENK["donus"])
    sayac(k, t, 26.0, 32.6, "week", "%d" % int(lerp(0, 41, ar(t, 26.2, 30.0))), RENK["donus"], y=1380)
    rozet(k, "Paper 2 · Sports Health 2016", _alfa(t, 25.4, 31.8))
    if t >= 32.6:
        u = ar(t, 32.6, 33.3); y0 = int(lerp(H, 0, u))
        kart = Image.new("RGBA", (W, H), (235, 235, 235, 255)); kd = ImageDraw.Draw(kart)
        kd.rectangle([0, 0, W, 14], fill=BORDO)
        def ks(s, f, y, renk): kd.text(((W - kd.textlength(s, font=f)) / 2, y), s, font=f, fill=renk)
        ks("  ".join("A BROKEN LEG"), sans(28, 600), 600, SOLUK)
        ks("heals in stages.", serif(92), 650, MUREKKEP)
        kd.line([(W / 2 - 140, 820), (W / 2 + 140, 820)], fill=CIZGI, width=3)
        ks("Makalelerle Gerçek Bilim", serif(64), 880, BORDO)
        ks("science, made with papers", serif(40, it=True), 966, SOLUK)
        ks("2 papers · sources in caption", sans(30, 500), 1080, SOLUK)
        ks(IMZA, sans(40, 600), 1250, MUREKKEP)
        k.alpha_composite(kart, (0, y0))
    return Image.alpha_composite(img, k).convert("RGB")

# ---------------- ses: sakin ambiyans + uzak stadyum uğultusu (efekt yok) ----------------
SR = 44100
def nota(m): return 440.0 * 2 ** ((m - 69) / 12)
def ses_yap(yol):
    n = int(SURE * SR); t = np.arange(n) / SR; out = np.zeros(n)
    akorlar = [(0.0, [45, 52, 57, 64]), (9.6, [41, 48, 53, 60]), (17.5, [48, 55, 60, 64]), (25.0, [43, 50, 55, 62]), (31.0, [45, 52, 57, 64])]
    for i, (a, nt) in enumerate(akorlar):
        b = akorlar[i + 1][0] if i + 1 < len(akorlar) else SURE
        zarf = np.clip(np.minimum((t - a + 2.0) / 2.5, (b + 2.0 - t) / 2.5), 0, 1)
        ses = np.zeros(n)
        for m in nt:
            for det in (-0.06, 0.0, 0.07): ses += np.sin(2 * np.pi * nota(m + det) * t + m) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.08 * t + m))
        out += ses * zarf / (len(nt) * 3)
    # stadyum uğultusu: yalnız başta ve sonda, çok alçak, filtreli gürültü
    g = np.random.default_rng(3).standard_normal(n); y = np.empty(n); s = 0.0
    for i in range(n): s += 0.02 * (g[i] - s); y[i] = s
    ugultu = y / (np.abs(y).max() + 1e-9) * (np.clip(1 - (t - 3.0) / 1.0, 0, 1) + np.clip((t - 27.0) / 2.0, 0, 1) * np.clip((32.5 - t) / 1.5, 0, 1))
    out = out / (np.abs(out).max() + 1e-9) + ugultu * 0.35
    y = np.empty(n); s = 0.0
    for i in range(n): s += 0.12 * (out[i] - s); y[i] = s
    out = y * np.clip(t / 1.5, 0, 1) * np.clip((SURE - t) / 1.5, 0, 1)
    out /= np.max(np.abs(out)) / 0.5
    with wave.open(yol, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if "--kare" in sys.argv:
        for s in [float(x) for x in os.environ.get("KARELER", "0.5,2.8,3.1,3.8,4.5,6.0,8.2,11.5,15.5,19.5,23.5,26.0,28.5,30.5").split(",")]:
            kare(int(s * FPS)).save(os.path.join(B, "_f%04.1f.png" % s))
        sys.exit()
    wav = os.path.join(B, "_ses_futbol.wav"); ses_yap(wav)
    p = subprocess.Popen([FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow", "-b:v", "16M",
                          "-maxrate", "20M", "-bufsize", "32M", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for fr in range(N):
        p.stdin.write(kare(fr).tobytes())
        if fr % 150 == 0: print("kare", fr, flush=True)
    p.stdin.close(); err = p.stderr.read().decode()[-400:]
    print("ffmpeg:", p.wait(), "" if p.returncode == 0 else err)
