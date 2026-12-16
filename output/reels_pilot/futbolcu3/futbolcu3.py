"""Futbolcu hikâyesi v3 — komik açılış, gerçek yer düzlemi, ayrı kumaş kıyafetler, çivinin akıbeti (58 sn).

Değişenler (kullanıcı, 2026-11-28): eller şorttan geçiyor/uzuyor, rakip uçuyor, top çime giriyor, forma boyalı gibi,
titanyuma ne oluyor, başı komik olsun, çok izlenen kanallardan (Zack D. Films) ders al.
Dünya = orijinal BodyParts3D koordinatı / olc (z yukarı, ayak z=0). Tibia kendi hizalı çerçevesinde; vücuttayken
4x4 matrisle dünyaya konur, dışarı çıkarken dönüş slerp ile çözülür.
Kaynaklar (PubMed'den doğrulandı):
  Marsell & Einhorn 2011 Injury (PMID 21489527) — iyileşme evreleri
  Robertson & Wood 2016 Sports Health (PMID 27340245) — IM çivi: dönüş %88, ortalama 41 hafta (tüm sporcular)
  Vos & Verhofstad 2013 Eur J Trauma Emerg Surg (PMID 26815392) — implant yalnız şikâyet varsa çıkarılsın
  Leliveld ve ark. 2021 Eur J Trauma Emerg Surg (PMID 32772136) — çivi sonrası diz önü ağrısı %10-38 (tekniğe göre)
Kullanım: python futbolcu3.py <ffmpeg> <çıktı.mp4> [--kare]
"""
import glob, math, os, subprocess, sys, wave
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from skimage import filters
from scipy.spatial.transform import Rotation, Slerp
import vtk
IMZA = open(os.path.expanduser("~/.reels_imza")).read().strip() if os.path.exists(os.path.expanduser("~/.reels_imza")) else ""  # kanal imzasi depoda tutulmaz

FF, OUT = sys.argv[1], sys.argv[2]
_kaynak = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "futbolcu.py")).read()
_govde = _kaynak.split("FF, OUT = sys.argv[1], sys.argv[2]")[1]
exec(_govde.split("# ---------------- stadyum ----------------")[0])
exec("def odak" + _govde.split("def odak")[1].split("# ---------------- ses")[0])
SURE = 58.0; N = int(SURE * FPS)

# ---------------- dünya çerçevesi ----------------
_ham = pv.read(os.path.join(B, "_deri_temiz.vtp")).triangulate()
ZY = float(_ham.points[:, 2].min())          # ayak tabanı (orijinal); Z0/Z1 tibia kesitine ait, karıştırma
def Wt(p): return (np.asarray(p, float) - np.array([0, 0, ZY])) / olc
T0 = (mo - np.array([0, 0, ZY])) / olc
def hiz_dunya(q): return (np.asarray(q, float) - ma) @ Rr.T + T0          # hizalı tibia -> dünya
def matris(R, t):
    m = np.eye(4); m[:3, :3] = R; m[:3, 3] = t; return m
def vtkmat(m):
    v = vtk.vtkMatrix4x4()
    for i in range(4):
        for j in range(4): v.SetElement(i, j, m[i, j])
    return v
KM_IC = hiz_dunya(KM)                                                     # kırık noktası, bacakta
DISP = np.array([0.0, -560.0, 330.0])                                     # kemiğin kameraya yakın sahne yeri (KM buraya gelir)
_SL = Slerp([0, 1], Rotation.from_matrix([Rr, np.eye(3)]))
def tibia_matris(k):
    """k=0 bacakta, k=1 dışarıda (eksene hizalı)."""
    R = _SL([k]).as_matrix()[0]; pos = KM_IC * (1 - k) + DISP * k + np.array([0, 0, math.sin(k * math.pi) * 60])
    return matris(R, pos - R @ KM)

# ---------------- eklemler, poz ----------------
J = dict(zip(("kalcaR", "kalcaL", "dizR", "dizL", "bilekR", "bilekL", "omuzR", "omuzL", "dirsekR", "dirsekL"), np.load(os.path.join(B, "_eklemler.npy"))))
J["elR"] = np.array([-257.0, -112, 815]); J["elL"] = np.array([257.0, -112, 815])
PELVIS = (J["kalcaR"] + J["kalcaL"]) / 2
def _ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def rot_ax(p, c, eksen, a):
    R = Rotation.from_rotvec(np.asarray(eksen, float) * a).as_matrix()
    return (p - c) @ R.T + c
def _seg_uzaklik(P, a, b):
    ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1), t
class Poz:
    """Doğrusal harmanlı bükme. Kollar kemik eksenine uzaklıkla seçilir (gövde yanları kola karışmasın)."""
    def __init__(self, P):
        self.P = P.copy(); x, z = P[:, 0], P[:, 2]; ax = np.abs(x)
        bacak = (ax < 205) & (z < 900) & ~getattr(self, "_kol", np.zeros(len(P), bool))
        self.B = [(bacak & (x <= 0)), (bacak & (x > 0))]
        self.w_kalca = _ss((860 - z) / 110); self.w_diz = _ss((470 - z) / 80)
        self.K, self.wK = [], []
        for s, (om, el) in enumerate(((J["omuzR"], J["elR"]), (J["omuzL"], J["elL"]))):
            uc = el + (el - om) * 0.22 + np.array([0, 0, -60])                # parmak uçları dahil
            d, tt = _seg_uzaklik(P, om, uc)
            ic_kenar = np.abs(x) > (172 + 30 * _ss((P[:, 2] - 1150) / 200))   # gövde yanını dışarıda bırak
            du, _ = _seg_uzaklik(P, J["kalcaR"] if s == 0 else J["kalcaL"], J["dizR"] if s == 0 else J["dizL"])
            de, _ = _seg_uzaklik(P, el + np.array([0, 0, 40]), el + np.array([0, -20, -190]))   # avuç + parmaklar
            el_bolge = ((np.abs(x) > 168) & (P[:, 2] > 470) & (P[:, 2] < 1100) & (du > 98)) | ((de < 72) & (np.abs(x) > 150))    # el/önkol: uyluk dışında kalan her şey
            m = ((d < 105 + 90 * tt) | el_bolge) & (np.sign(x) == (1 if s else -1)) & ic_kenar & (P[:, 2] < om[2] + 60)
            self.K.append(m); self.wK.append(_ss((tt - 0.03) / 0.22))
    def uygula(self, kalca=(0, 0), diz=(0, 0), omuz=(0, 0), acik=(0.0, 0.0)):
        """açılar radyan, (sağ, sol). kalca/diz/omuz: x-ekseni (negatif = öne). acik: kolu yana açma (y-ekseni)."""
        P = self.P.copy()
        for i, kj, dj in ((0, J["kalcaR"], J["dizR"]), (1, J["kalcaL"], J["dizL"])):
            m = self.B[i]; q = P[m]
            if abs(diz[i]) > 1e-4: q = q + self.w_diz[m][:, None] * (rot_ax(q, dj, (1, 0, 0), diz[i]) - q)
            if abs(kalca[i]) > 1e-4: q = q + self.w_kalca[m][:, None] * (rot_ax(q, kj, (1, 0, 0), kalca[i]) - q)
            P[m] = q
        for i, oj in ((0, J["omuzR"]), (1, J["omuzL"])):
            m = self.K[i]; q = P[m]; w = self.wK[i][m][:, None]
            yan = acik[i] * (-1 if i == 0 else 1)
            if abs(yan) > 1e-4: q = q + w * (rot_ax(q, oj, (0, 1, 0), -yan) - q)
            if abs(omuz[i]) > 1e-4: q = q + w * (rot_ax(q, oj, (1, 0, 0), omuz[i]) - q)
            P[m] = q
        return P

# ---------------- kıyafet: ayrı kumaş katmanları (deri noktalarından ofset + düzleştirme + kıvrım) ----------------
P0 = _ham.points.copy()
N0 = _ham.compute_normals(cell_normals=False, split_vertices=False).point_data["Normals"]
_x, _z = P0[:, 0], P0[:, 2]; _ax = np.abs(_x)
BOLGE = {
    "forma": ((_z >= 900) & (_z < 1405) & (_ax < 198)) | ((_z >= 1135) & (_z < 1405) & (_ax >= 165) & (_ax < 330)),
    "sort": (_z >= 680) & (_z < 960) & (_ax < 210),
    "tozluk": (_z >= 50) & (_z < 410) & (_ax < 200),
    "krampon": (_z < 95) & (_ax < 200),
}
def _ofset(ad):
    z = _z
    if ad == "forma": return 9 + 14 * _ss((995 - z) / 55) + 5 * _ss((1190 - z) / 50) * (_ax >= 165)
    if ad == "sort": return 15 + 16 * _ss((760 - z) / 80)                     # paçaya doğru bollaşır
    if ad == "tozluk": return 4.5 + 2 * _ss((z - 370) / 30)
    return np.full(len(z), 7.0)
_POZ_ON = Poz(P0)
KOL = _POZ_ON.K[0] | _POZ_ON.K[1]
# Modelde eller uyluğa değiyor ve deri ağı orada kaynaşık: kolu açınca el-uyluk arasında "levha" geriliyordu.
# Dirsek altında kol ile gövde/bacak arasında köprü kuran üçgenleri at.
_F = _ham.faces.reshape(-1, 4)[:, 1:]
_kk = KOL[_F]; _kopru = _kk.any(1) & ~_kk.all(1) & (P0[_F][:, :, 2].mean(1) < 1100)
_ham = pv.PolyData(P0, np.hstack([np.full((int((~_kopru).sum()), 1), 3), _F[~_kopru]]).ravel())
print("köprü üçgeni atıldı:", int(_kopru.sum()))
for _ad in ("sort", "tozluk", "krampon"): BOLGE[_ad] = BOLGE[_ad] & ~KOL
BOLGE["forma"] = BOLGE["forma"] & ~(KOL & (_z < 1135))
# deri boyaması: kumaşın altında DÜZ bantlar (kenarlar kumaştan biraz geniş -> tırtıklı kumaş kenarı aynı renk üstünde kaybolur)
_g = ~KOL
BOLGE_GENIS = {
    "krampon": (_z < 95) & _g,
    "tozluk": (_z >= 60) & (_z < 432) & (_ax < 205) & _g,
    "sort": (_z >= 652) & (_z < 950) & (_ax < 215) & _g,
    "forma": (((_z >= 905) & (_z < 1415) & (_ax < 200)) | ((_z >= 1112) & (_z < 1415) & (_ax >= 160))) & ~(KOL & (_z < 1112)),
}
KATMAN = {}
for ad, m in BOLGE.items():
    # yüzleri elle seç ve köşe numaralarını açıkça eşle (extract_* sırayı değiştiriyor)
    F = _ham.faces.reshape(-1, 4)[:, 1:]
    sec = F[m[F].all(axis=1)]
    ids, ters = np.unique(sec, return_inverse=True)
    yeni = np.hstack([np.full((len(sec), 1), 3), ters.reshape(-1, 3)]).ravel()
    yuz = pv.PolyData(P0[ids].copy(), yeni)
    off = _ofset(ad)[ids]
    dinlen = P0[ids] + N0[ids] * off[:, None]
    yuz.points = dinlen
    puruz = yuz.smooth_taubin(n_iter=40, pass_band=0.03).points                 # anatomik ayrıntıyı (kas, göğüs) düzleştir
    p = dinlen
    kivrim = (np.sin(p[:, 2] * 0.09 + p[:, 0] * 0.03) * np.sin(p[:, 0] * 0.05) * (2.2 if ad in ("forma", "sort") else 0.6))
    delta = (puruz - dinlen) + N0[ids] * kivrim[:, None]
    rz = P0[ids, 2]; rx = np.abs(P0[ids, 0])
    h = rz - (210 * _ss((rx - 150) / 40) * _ss((rz - 1080) / 40) if ad == "forma" else 0)
    yuz["h"] = h
    KATMAN[ad] = dict(yuz=yuz, ids=ids, off=off, delta=delta)
ETEK = {"forma": (922.0, 1e9), "sort": (702.0, 952.0), "tozluk": (68.0, 398.0), "krampon": (-1e9, 84.0)}
def kirp(m, ad):
    a, b = ETEK[ad]
    if a > -1e8: m = m.clip_scalar(scalars="h", value=a, invert=False)
    if b < 1e8: m = m.clip_scalar(scalars="h", value=b, invert=True)
    return m.extract_surface(algorithm="dataset_surface")
def katman_noktalari(ad, Pp, Np):
    k = KATMAN[ad]; return Pp[k["ids"]] + Np[k["ids"]] * k["off"][:, None] + k["delta"]
RENK_K = {"forma": "#7C2A2C", "sort": "#20395C", "tozluk": "#7C2A2C", "krampon": "#232327"}
RENK_R = {"forma": "#8C4526", "sort": "#2a2a2e", "tozluk": "#2a2a2e", "krampon": "#e8e8e4"}

# ---------------- oyuncular ----------------
POZ = Poz(P0)
POZ._kol = POZ.K[0] | POZ.K[1]
POZ.B = [POZ.B[0] & ~POZ._kol, POZ.B[1] & ~POZ._kol]
def normaller(P):
    m = pv.PolyData(P, _ham.faces)
    return m.compute_normals(cell_normals=False, split_vertices=False, consistent_normals=False, auto_orient_normals=False).point_data["Normals"]
SR_F = 30.0
def jonglor(t, genlik=1.0):
    """Sol dizle top sektirme: 1.25 Hz; kollar dengede açık."""
    f = 2 * math.pi * 1.25 * t; s = 0.5 - 0.5 * math.cos(f)                  # kafa vuruşu ritmi
    b = math.radians(9) * s * genlik                                          # dizler hafif esner
    kal = (-b * 0.5, -b * 0.5); diz = (b, b)
    om = (-math.radians(4) * s * genlik, math.radians(4) * s * genlik)          # kollar neredeyse sabit: deri gerilmesin
    return dict(kalca=kal, diz=diz, omuz=om, acik=(math.radians(1.5) * s, math.radians(1.5) * s)), s
KAFA_UST = np.array([0.0, -95.0, 1640.0])
def top_jonglor(t, s):
    f = 1.25 * t % 1.0; yuk = 4 * f * (1 - f)                                  # her vuruşta sıçrama
    return KAFA_UST + np.array([0, -20, 115 + 420 * yuk])

DARBE = 9.6
def tau(t):
    if t < 8.0: return t
    if t < DARBE: return 8.0 + (t - 8.0) * 0.3
    return 8.0 + (DARBE - 8.0) * 0.3 + min(t - DARBE, 0.5) * 0.06
TAU_D = tau(DARBE)
# rakip pozu: kalçası yerde kayıyor, öndeki (sol) bacak uzanmış, arkadaki bükük; gövde geriye yaslanmış, kollar dengede
_RP = POZ.uygula(kalca=(math.radians(-25), math.radians(-30)), diz=(math.radians(125), 0.0),
                 omuz=(math.radians(-18), math.radians(-12)), acik=(math.radians(3), math.radians(3)))
_RP = rot_ax(_RP, PELVIS, (1, 0, 0), math.radians(-60))
_RP = rot_ax(_RP, PELVIS, (0, 1, 0), math.radians(-14))                       # hafif yan yatış
_RP[:, 2] -= PELVIS[2] - 115                                                  # kalça zeminde (~11 cm)
_RP[:, 2] = np.maximum(_RP[:, 2], np.minimum(_RP[:, 2], 0) * 0 + _RP[:, 2])   # (yere gömülen nokta yok kontrolü aşağıda)
_RN = normaller(_RP)
_ayak = POZ.B[1] & (P0[:, 2] < 90)
_R_AYAK = _RP[_ayak].mean(0)
HEDEF = J["bilekL"] + np.array([0, 95, 0])
BASLA_Y = 9000.0                                                              # komik: çok uzaktan kaymaya başlıyor
def rakip_ofset(tt):
    if tt < 4.4: return None
    u = min(1.0, (tt - 4.4) / (TAU_D - 4.4))
    kalan = BASLA_Y * (1 - u) ** 1.25
    if tt > TAU_D: kalan = -300 * min(1, (tt - TAU_D) / 0.4)
    o = HEDEF - _R_AYAK + np.array([0, kalan, 0]); o[2] = 0
    return o

# ---------------- sahne ----------------
pl = pv.Plotter(off_screen=True, window_size=(int(W * SS), int(H * SS)))
pl.set_background("#05070c")
pl.enable_depth_peeling(10)
def cim(w=2048, h=2048):
    y = np.arange(h)[:, None]; serit = ((y // 128) % 2).astype(np.float32)
    a = np.array([65, 85, 47]); b = np.array([37, 70, 54])
    g = filters.gaussian(np.random.default_rng(7).standard_normal((h, w)), sigma=1.2) * 0.07
    img = np.clip((a * serit[..., None] + b * (1 - serit[..., None])) * (1 + g[..., None]) * np.ones((1, w, 1)), 0, 255).astype(np.uint8)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    d.line([(0, 1300), (w, 1300)], fill=(225, 225, 215), width=10)
    d.ellipse([w / 2 - 520, 1300 - 520, w / 2 + 520, 1300 + 520], outline=(225, 225, 215), width=10)
    return np.array(im)
SAHA = pv.Plane(center=(0, 4000, 0), direction=(0, 0, 1), i_size=16000, j_size=16000).texture_map_to_plane(inplace=False)
pl.add_mesh(SAHA, texture=pv.Texture(cim()), ambient=0.25, diffuse=0.8, specular=0.05)
def tribun(w=3000, h=700):
    r = np.random.default_rng(9); img = np.zeros((h, w, 3), np.uint8); img[...] = (14, 16, 24)
    ys, xs = r.integers(80, h, 9000), r.integers(0, w, 9000)
    renk = r.choice(np.array([[124, 42, 44], [233, 226, 210], [32, 57, 92], [140, 69, 38], [60, 64, 76]]), 9000)
    for (yy, xx), c in zip(zip(ys, xs), renk): img[yy:yy + 5, xx:xx + 4] = c
    return img
for ang in (-40, 0, 40, 180, 140, -140):
    a = math.radians(ang); merkez = np.array([math.sin(a) * 11000, 4000 + math.cos(a) * 11000, 900])
    tr = pv.Plane(center=tuple(merkez), direction=(-math.sin(a), -math.cos(a), 0.25), i_size=8000, j_size=2800).texture_map_to_plane(inplace=False)
    pl.add_mesh(tr, texture=pv.Texture(tribun()), ambient=0.35, diffuse=0.4)
for sx in (-5200, 5200):
    pl.add_mesh(pv.Box(bounds=(sx - 40, sx + 40, 11500, 11580, 0, 3400)), color="#1a1d26")
    pl.add_mesh(pv.Box(bounds=(sx - 380, sx + 380, 11440, 11500, 3300, 3700)), color="#fffbe8", ambient=1.0, diffuse=0)

TEN = dict(color="#cdb39a", ambient=0.2, diffuse=0.82, specular=0.18, specular_power=16, smooth_shading=True)
KUMAS = dict(ambient=0.22, diffuse=0.85, specular=0.06, specular_power=8, smooth_shading=True)
class Oyuncu:
    def __init__(self, renkler):
        self.deri = pv.PolyData(Wt(P0), _ham.faces); self.a_deri = pl.add_mesh(self.deri, **TEN)
        self.k, self.a_k = {}, {}
        self.g = {}
        for ad in KATMAN:
            m = KATMAN[ad]["yuz"].copy(); m.points = Wt(katman_noktalari(ad, P0, N0))
            self.k[ad] = m; self.g[ad] = kirp(m, ad).compute_normals(split_vertices=False)
            self.a_k[ad] = pl.add_mesh(self.g[ad], color=renkler[ad], **KUMAS)
            self.a_k[ad].backface_prop = pv.Property(color=renkler[ad], ambient=0.15, diffuse=0.5)
    def guncelle(self, P, Np=None):
        Np = normaller(P) if Np is None else Np
        self.deri.points = Wt(P); self.deri.point_data["Normals"] = Np; self.deri.Modified()
        for ad, m in self.k.items():
            m.points = Wt(katman_noktalari(ad, P, Np))
            g = kirp(m, ad).compute_normals(cell_normals=False, split_vertices=False, consistent_normals=False, auto_orient_normals=False)
            self.g[ad].copy_from(g); self.g[ad].Modified()
    def gorunur(self, v, opak=1.0):
        for a in [self.a_deri] + list(self.a_k.values()):
            a.SetVisibility(v and opak > 0.01); a.prop.opacity = opak
KURBAN = Oyuncu(RENK_K); RAKIP = Oyuncu(RENK_R)
TOP = pv.Sphere(radius=110 / olc, theta_resolution=48, phi_resolution=36)
_tp = TOP.points / (110 / olc)
_ic = np.array([[0, 1, 1.618], [0, -1, 1.618], [0, 1, -1.618], [0, -1, -1.618], [1, 1.618, 0], [-1, 1.618, 0], [1, -1.618, 0], [-1, -1.618, 0],
                [1.618, 0, 1], [-1.618, 0, 1], [1.618, 0, -1], [-1.618, 0, -1]]); _ic /= np.linalg.norm(_ic, axis=1)[:, None]
TOP["r"] = np.where((np.max(_tp @ _ic.T, axis=1) > 0.93)[:, None], np.array([[28, 30, 36]]), np.array([[240, 240, 234]])).astype(np.uint8)
A_TOP = pl.add_mesh(TOP, scalars="r", rgb=True, ambient=0.25, diffuse=0.8, specular=0.45, specular_power=40, smooth_shading=True)
CAM = pv.PolyData(Wt(P0), _ham.faces)
A_CAM = pl.add_mesh(CAM, color="#a9c8e8", opacity=0.0, ambient=0.3, diffuse=0.55, specular=0.7, specular_power=35, smooth_shading=True)
ISK_W = pv.read(os.path.join(B, "_iskelet_tf.vtp")).copy(); ISK_W.points = Wt(ISK_W.points)
A_ISK = pl.add_mesh(ISK_W, color="#e7dcc6", ambient=0.18, diffuse=0.8, specular=0.25, specular_power=20, smooth_shading=True)
_fib = pv.read(os.path.join(B, "iskelet", "FMA24481.stl")).clean().smooth_taubin(n_iter=60, pass_band=0.05)
_KZ_ORIG = ((KM - ma) * olc) @ Rr.T + mo
_fib["s"] = _fib.points[:, 2] - (_KZ_ORIG[2] + 35) - 1.5 * np.sin(_fib.points[:, 0] * 0.9)
FU = _fib.clip_scalar(scalars="s", value=0.0, invert=False).extract_surface(algorithm="dataset_surface"); FU.points = Wt(FU.points)
FA = _fib.clip_scalar(scalars="s", value=0.0, invert=True).extract_surface(algorithm="dataset_surface"); FA.points = Wt(FA.points)
A_FU = pl.add_mesh(FU.compute_normals(), color="#f3d9a6", ambient=0.35, diffuse=0.8, smooth_shading=True)
A_FA = pl.add_mesh(FA.compute_normals(), color="#f3d9a6", ambient=0.35, diffuse=0.8, smooth_shading=True)
KEMIK = dict(color="#efe1c3", ambient=0.22, diffuse=0.85, specular=0.35, specular_power=28, smooth_shading=True)
A_TAM = pl.add_mesh(fm, **KEMIK)
PAR = {ad: pl.add_mesh(m, **KEMIK) for ad, m in (("au", ARKA_U), ("aa", ARKA_A), ("ou", ON_U), ("oa", ON_A))}
for a in PAR.values(): a.backface_prop = pv.Property(color="#a38c6c", ambient=0.35, diffuse=0.6)
A_TABAN = pl.add_mesh(quad(X0, X1, Z0, Z1, -0.25), texture=tex(TABAN), ambient=0.55, diffuse=0.55)
A_BOLGE = pl.add_mesh(quad(DX0, DX1, DZ0, DZ1, -0.4), texture=tex(bolge_dokusu(0, 0, 0, 0, 0, 0)), ambient=0.55, diffuse=0.55)
pl.remove_all_lights()
pl.add_light(pv.Light(position=(-5200, 11400, 3500), focal_point=(0, 0, 500), color="#f4f6ff", intensity=0.95))
pl.add_light(pv.Light(position=(5200, 11400, 3500), focal_point=(0, 0, 500), color="#dfe8ff", intensity=0.7))
pl.add_light(pv.Light(position=(-1500, -3000, 1500), focal_point=(0, 0, 500), color="#ffe2bf", intensity=0.65))
pl.add_light(pv.Light(position=(900, -3200, 400), focal_point=(0, -600, 400), color="#ffffff", intensity=0.22))

# ---------------- zaman çizelgesi ----------------
KIRIL = 10.6
CIKIS = (11.8, 13.0); ACILIS = (13.2, 14.4)
CIVI = (14.4, 18.4)
EVRE = [(18.4, 23.8), (23.8, 29.2), (29.2, 34.6), (34.6, 39.6)]
CIVI_SON = (39.6, 46.6)
DONUS = (46.6, 48.6)
def evre_degerleri(t):
    acik = 1.3 * min(1, max(0, (t - KIRIL) / 0.15)) * (1 - ar(t, 32.0, 35.5))
    pihti = ar(t, 18.4, 20.2) * (1 - ar(t, 24.2, 26.8))
    yumusak = ar(t, 24.0, 26.4) * (1 - ar(t, 29.6, 32.2))
    sert = ar(t, 29.6, 32.2) * (1 - ar(t, 37.0, 39.4))
    sekil = ar(t, 35.0, 39.4)
    civi = ar(t, CIVI[0] + 0.4, CIVI[1])
    return acik, pihti, yumusak, sert, sekil, civi
def disari_k(t):
    if t < CIKIS[0]: return 0.0
    if t < DONUS[0]: u = min(1.0, (t - CIKIS[0]) / (CIKIS[1] - CIKIS[0])); return 1 - (1 - u) ** 3
    return 1 - ar(t, *DONUS)
def rontgen(t): return ar(t, 10.0, 11.0) * (1 - ar(t, 47.8, 49.2))

def _el(t, g):
    return np.array([math.sin(t * 1.1) + 0.5 * math.sin(t * 2.3 + 1), math.sin(t * 0.9 + 2) + 0.4 * math.sin(t * 3.1), 0.6 * math.sin(t * 1.5 + 4)]) * g
def kamera(t, rak):
    bel = Wt(PELVIS); bacak = Wt(J["bilekL"] + np.array([0, 0, 260]))
    if t < 4.2:                     # yayın kamerası: jonglör, yavaş yaklaşma
        u = ar(t, 0, 4.2)
        return bel + np.array([lerp(1100, 650, u), lerp(-2300, -1500, u), lerp(-80, 0, u)]), bel + np.array([0, 0, lerp(60, 120, u)])
    if 4.2 <= t < 8.0 and rak is not None:    # "about here": rakibe kesme, kayarken yanında
        r = Wt(np.array([PELVIS[0], PELVIS[1], 115.0]) + rak); u = ar(t, 4.2, 4.6)
        o = r * 0.55 + bel * 0.45 + np.array([0, 0, -120]); p = bel + np.array([-520, -1900, 520])   # önden: bizimki önde, rakip arkasından geliyor
        if t > 6.6:                 # ikisini birden göster
            v = ar(t, 6.6, 8.0); o = o * (1 - v) + (r * 0.25 + bacak * 0.75) * v; p = p * (1 - v) + (bacak + np.array([-1500, -900, 300])) * v
        return p, o
    if t < 10.0:                    # ağır çekim: temas noktasına süzül
        u = ar(t, 8.0, 9.8)
        return (bacak + np.array([lerp(-1500, -760, u), lerp(-900, -620, u), lerp(300, 120, u)])), bacak
    D = DISP
    if t < 11.8:                    # röntgen: bacakta
        u = ar(t, 10.0, 11.8); o = bacak * (1 - u) + KM_IC * u
        return o + np.array([lerp(-760, -300, u), lerp(-620, -900, u), lerp(120, 140, u)]), o
    if t < 14.4:
        u = ar(t, 11.8, 14.4); o = KM_IC * (1 - u) + D * u
        g = math.radians(lerp(18, -22, u)); r = lerp(950, 280, u)
        return o + np.array([math.sin(g) * r, -math.cos(g) * r, lerp(140, 40, u)]), o
    if t < CIVI_SON[0]:
        g = math.radians(lerp(-22, 18, ar(t, 14.4, 39.6)))
        itme = sum(max(0, 1 - abs(t - (a + 1.0)) / 1.3) for a, _ in EVRE) * 16
        r = 280 - itme
        return D + np.array([math.sin(g) * r, -math.cos(g) * r, 40]), D
    if t < DONUS[0]:                # çivinin akıbeti: kemik boyunca yavaş kaydırma (yukarı, dize doğru)
        u = ar(t, CIVI_SON[0], CIVI_SON[1] - 0.5)
        ust = D + np.array([0, 0, (Z1 - KM[2]) * 0.8]); o = D * (1 - u) + ust * u
        g = math.radians(lerp(18, 30, u)); r = lerp(280, 420, u)
        return o + np.array([math.sin(g) * r, -math.cos(g) * r, 40 + 60 * u]), o
    u = ar(t, DONUS[0], 50.5)       # dönüş: oyuncu tekrar sahada (yine şov yapıyor)
    o = D * (1 - u) + bel * u; g = math.radians(lerp(30, 12, u)); r = lerp(420, 2200, u)
    return o + np.array([math.sin(g) * r, -math.cos(g) * r, lerp(100, -60, u)]), o + np.array([0, 0, 60 * u])

def kare(fr):
    t = fr / FPS; tt = tau(t)
    # --- kurban: jonglör (başta ve dönüşte), darbede donar
    if t < DARBE:
        g = 1 - _ss((tt - (TAU_D - 0.35)) / 0.35)
        poz, s = jonglor(tt, g); Pk = POZ.uygula(**poz); top = top_jonglor(tt, s)
    elif t >= DONUS[1]:
        poz, s = jonglor(t - DONUS[1], 1.0); Pk = POZ.uygula(**poz); top = top_jonglor(t - DONUS[1], s)
    else:
        Pk = POZ.P; s = 0
        u = min(1.0, (t - DARBE) / 1.6); top = top_jonglor(tau(DARBE), 0) + np.array([-700 * u, -2200 * u, 300 * 4 * u * (1 - u) - 1650 * u * u])
    if t < 11.0 or t >= DONUS[0]: KURBAN.guncelle(Pk)
    top[2] = max(top[2], 110)
    A_TOP.SetPosition(*Wt(top)); A_TOP.SetOrientation(-t * 260, t * 40, 0)
    A_TOP.SetVisibility(t < 11.5 or t >= DONUS[1] - 0.2)
    # --- rakip
    ro = rakip_ofset(tt)
    vis_r = ro is not None and t < 11.0
    RAKIP.gorunur(vis_r)
    if vis_r: RAKIP.guncelle(_RP + ro, _RN)
    # --- röntgen / iskelet / tibia
    x = rontgen(t); k = disari_k(t)
    KURBAN.gorunur(True, 1 - x)
    A_CAM.prop.opacity = 0.14 * x * (1 - 0.5 * k); A_CAM.SetVisibility(x > 0.01)
    A_ISK.SetVisibility(x > 0.01); A_ISK.prop.opacity = x; A_ISK.prop.diffuse = lerp(0.8, 0.35, k)
    fa = 1.6 * min(1, max(0, (t - KIRIL) / 0.12)) * (1 - ar(t, 32.0, 35.5))
    for a, s_ in ((A_FU, 1), (A_FA, -1)):
        a.SetVisibility(x > 0.01); a.prop.opacity = x; a.SetPosition(0, 0, s_ * fa * 0.5)
    kirik = t >= KIRIL
    acik, pihti, yumusak, sert, sekil, civi = evre_degerleri(t)
    M = tibia_matris(k)
    ay = ar(t, *ACILIS) * (1 - ar(t, DONUS[0] - 0.8, DONUS[0]))
    def mat(ofs):
        return vtkmat(M @ matris(np.eye(3), ofs))
    A_TAM.SetVisibility(not kirik and x > 0.01); A_TAM.SetUserMatrix(mat(np.zeros(3)))
    for ad, s_ in (("au", 1), ("ou", 1), ("aa", -1), ("oa", -1)):
        o = np.array([0, 0, s_ * acik * 0.5])
        if ad in ("ou", "oa"): o = o + np.array([150 * ay, -70 * ay, 10 * ay])
        PAR[ad].SetUserMatrix(mat(o)); PAR[ad].SetVisibility(kirik and x > 0.01)
    for ad in ("ou", "oa"): PAR[ad].prop.opacity = 1 - ay; PAR[ad].SetVisibility(kirik and ay < 0.98 and x > 0.01)
    for a in (A_TAM, *PAR.values()): a.prop.color = "#f6d9a2" if k < 0.5 else "#efe1c3"
    A_TABAN.SetUserMatrix(mat(np.zeros(3))); A_BOLGE.SetUserMatrix(mat(np.zeros(3)))
    A_TABAN.SetVisibility(kirik and ay > 0.02); A_BOLGE.SetVisibility(kirik and ay > 0.02)
    A_BOLGE.texture = tex(bolge_dokusu(acik, pihti, yumusak, sert, sekil, civi)); A_BOLGE.GetMapper().Modified()
    def koy(ad, mesh, **kw):
        if mesh is None or ay < 0.02: pl.remove_actor(ad); return
        a = pl.add_mesh(mesh, name=ad, **kw); a.SetUserMatrix(mat(np.zeros(3)))
    koy("m_pihti", manson_mesh(KR * 0.55 * pihti, KR * 2.0, 0.5) if pihti > 0.03 else None,
        color="#6e141a", opacity=0.9 * min(1, pihti * 1.4), ambient=0.25, diffuse=0.7, specular=0.7, specular_power=45, smooth_shading=True)
    koy("m_yumusak", manson_mesh(KR * 0.9 * yumusak, KR * 4.0, 0.35) if yumusak > 0.03 else None,
        color="#cfe0e8", opacity=min(1, yumusak * 1.3), ambient=0.3, diffuse=0.75, specular=0.5, specular_power=30, smooth_shading=True)
    s_kal = KR * 0.9 * (1 - 0.85 * sekil) * min(1, sert * 1.6 + (sekil > 0))
    koy("m_sert", manson_mesh(s_kal, KR * 4.0 * (1 - 0.35 * sekil), 0.9) if (sert > 0.03 and s_kal > 0.3) else None,
        color="#eedcb8", opacity=min(1, sert * 1.5), ambient=0.25, diffuse=0.85, specular=0.3, specular_power=20, smooth_shading=True)
    parla = 0.5 + 0.5 * math.sin((t - CIVI_SON[0]) * 3.0) if CIVI_SON[0] <= t < CIVI_SON[1] else 0
    koy("civi", civi_mesh(civi) if civi > 0 else None, color="#9aa2ad", ambient=0.25 + 0.35 * parla, diffuse=0.6, specular=0.9, specular_power=60, smooth_shading=True)
    # --- kamera
    kp, ko = kamera(t, ro if ro is not None else None)
    kp = kp + _el(t, 1.4 if t > 10 else 2.4); ko = ko + _el(t + 7, 0.4)
    sars = np.zeros(3)
    if DARBE <= t < DARBE + 0.45: sars = np.array([9, -6, 7]) * (1 if fr % 2 else -1) * (1 - (t - DARBE) / 0.45)
    pl.camera_position = [tuple(kp + sars), tuple(ko + sars), (0, 0, 1)]; pl.camera.view_angle = 36
    pl.renderer.ResetCameraClippingRange(); pl.render()
    ham = pl.screenshot(return_img=True)
    img = Image.fromarray(odak(ham, pl.get_image_depth(fill_value=None), np.linalg.norm(ko - kp)))
    img = ton(img.resize((W, H), Image.LANCZOS), fr, t)
    if 8.0 <= t < DARBE + 0.6:
        gg = ar(t, 8.0, 8.4) * (1 - ar(t, DARBE + 0.2, DARBE + 0.6))
        a = np.asarray(img).astype(np.float32); a[..., 2] *= 1 + 0.06 * gg; a[..., 0] *= 1 - 0.04 * gg
        bant = int(90 * gg); a[:bant] *= 0.25; a[H - bant:] *= 0.25
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if DARBE <= t < DARBE + 0.12: img = Image.blend(img, Image.new("RGB", img.size, (255, 250, 245)), 0.22 * (1 - (t - DARBE) / 0.12))
    return yazi_katmani(img.convert("RGBA"), t)

def yazi_katmani(img, t):
    k = Image.new("RGBA", img.size, (0, 0, 0, 0))
    blok(k, t, 0.4, 4.2, "minute 51", "He decided it was the perfect time to show off.", None, RENK["mac"])
    blok(k, t, 4.3, 7.9, "meanwhile", "The defender started his slide from… about here.", None, RENK["mac"])
    blok(k, t, 8.0, 10.0, "replay", "That was a mistake.", None, RENK["mac"])
    blok(k, t, 10.2, 14.2, "x-ray", "Shin bone and fibula: broken.", None, RENK["mac"])
    blok(k, t, 14.4, 18.4, "surgery", "A titanium rod goes inside the bone.", "Intramedullary nail: the most studied fix for this break.", RENK["civi"])
    blok(k, t, 18.4, 23.8, "stage 1 · blood clot", "Blood fills the gap and clots.", "Inflammation peaks in 24 hours, mostly done by day 7.", RENK["e1"])
    sayac(k, t, 18.4, 23.8, "time", ("%d h" % int(lerp(0, 24, ar(t, 19.0, 21.0)))) if t < 21.2 else "day %d" % int(lerp(2, 7, ar(t, 21.2, 23.2))), RENK["e1"])
    rozet(k, "Paper 1 · Injury 2011", _alfa(t, 18.6, 21.6))
    blok(k, t, 23.8, 29.2, "stage 2 · soft callus", "Soft cartilage bridges the break.", "Peaks around day 7–9 in animal studies.", RENK["e2"])
    sayac(k, t, 23.8, 29.2, "time", "day %d" % int(lerp(7, 9, ar(t, 24.4, 28.0))), RENK["e2"])
    blok(k, t, 29.2, 34.6, "stage 3 · hard callus", "Vessels grow in. It hardens into bone.", None, RENK["e3"])
    sayac(k, t, 29.2, 34.6, "time", "weeks", RENK["e3"])
    blok(k, t, 34.6, 39.6, "stage 4 · remodeling", "Over months, the bone reshapes itself.", None, RENK["e4"])
    sayac(k, t, 34.6, 39.6, "time", "months", RENK["e4"])
    blok(k, t, 39.6, 46.6, "and the rod?", "It usually stays for life.", "Removed only if it causes trouble. Knee pain after tibial nailing: 10–38%, depending on technique.", RENK["civi"])
    rozet(k, "Papers 3 & 4 · Eur J Trauma 2013 · 2021", _alfa(t, 40.0, 46.2))
    blok(k, t, 48.6, 55.0, "back on the pitch", "About 41 weeks on average.", "Athletes with a nail: 88% returned. Range after surgery: 12–54 weeks.", RENK["donus"])
    sayac(k, t, 49.4, 55.0, "week", "%d" % int(lerp(0, 41, ar(t, 49.6, 53.2))), RENK["donus"], y=1380)
    rozet(k, "Paper 2 · Sports Health 2016", _alfa(t, 48.8, 54.6))
    if t >= 55.0:
        u = ar(t, 55.0, 55.8); y0 = int(lerp(H, 0, u))
        kart = Image.new("RGBA", (W, H), (235, 235, 235, 255)); kd = ImageDraw.Draw(kart)
        kd.rectangle([0, 0, W, 14], fill=BORDO)
        def ks(s, f, y, renk): kd.text(((W - kd.textlength(s, font=f)) / 2, y), s, font=f, fill=renk)
        ks("  ".join("A BROKEN LEG"), sans(28, 600), 600, SOLUK)
        ks("heals in stages.", serif(92), 650, MUREKKEP)
        kd.line([(W / 2 - 140, 820), (W / 2 + 140, 820)], fill=CIZGI, width=3)
        ks("Makalelerle Gerçek Bilim", serif(64), 880, BORDO)
        ks("science, made with papers", serif(40, it=True), 966, SOLUK)
        ks("4 papers · sources in caption", sans(30, 500), 1080, SOLUK)
        ks(IMZA, sans(40, 600), 1250, MUREKKEP)
        k.alpha_composite(kart, (0, y0))
    return Image.alpha_composite(img, k).convert("RGB")

# ---------------- ses: sakin müzik + alçak (sesin ~12 dB altında) gerçekçi efektler ----------------
SR = 44100
def nota(m): return 440.0 * 2 ** ((m - 69) / 12)
def ses_yap(yol):
    n = int(SURE * SR); t = np.arange(n) / SR; out = np.zeros(n)
    akorlar = [(0.0, [48, 55, 60, 64]), (4.3, [45, 52, 57, 64]), (8.0, [41, 48, 53, 57]), (18.4, [41, 48, 53, 60]), (29.2, [48, 55, 60, 64]),
               (39.6, [43, 50, 55, 62]), (48.6, [48, 55, 60, 64])]
    for i, (a, nt) in enumerate(akorlar):
        b = akorlar[i + 1][0] if i + 1 < len(akorlar) else SURE
        zarf = np.clip(np.minimum((t - a + 2.0) / 2.5, (b + 2.0 - t) / 2.5), 0, 1)
        ses = np.zeros(n)
        for m in nt:
            for det in (-0.06, 0.0, 0.07): ses += np.sin(2 * np.pi * nota(m + det) * t + m) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.08 * t + m))
        out += ses * zarf / (len(nt) * 3)
    out /= np.abs(out).max()
    rng = np.random.default_rng(3)
    def tok(bas, vol, sure=0.09, f0=140):
        i0 = int(bas * SR); m = int(sure * SR); tt = np.arange(m) / SR
        s = (np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 40) + rng.standard_normal(m) * np.exp(-tt * 90) * 0.5) * vol
        out[i0:i0 + m] += s[:max(0, min(m, n - i0))]
    for k in range(int(4.2 * 1.25)): tok(k / 1.25 + 0.4, 0.22)                          # dizden top sekmesi (yumuşak)
    for k in range(int(4.2 * 1.25) + 2): tok(DONUS[1] + k / 1.25 + 0.4, 0.2) if DONUS[1] + k / 1.25 + 0.4 < 55 else None
    # kayma: çimde sürtünme (filtreli gürültü, alçak)
    g = rng.standard_normal(n); y = np.empty(n); s_ = 0.0
    for i in range(n): s_ += 0.08 * (g[i] - s_); y[i] = s_
    kay = np.clip((t - 4.4) / 0.4, 0, 1) * np.clip((DARBE - t) / 0.3, 0, 1)
    out += y / (np.abs(y).max() + 1e-9) * kay * 0.25
    tok(DARBE, 0.6, 0.35, 70)                                                         # temas: tok, kısa
    u = np.clip((5.0 - t) / 0.6, 0, 1) + np.clip((t - 49.0) / 1.5, 0, 1) * np.clip((55.5 - t) / 1.0, 0, 1)
    out += y / (np.abs(y).max() + 1e-9) * u * 0.18                                    # stadyum uğultusu
    y2 = np.empty(n); s_ = 0.0
    for i in range(n): s_ += 0.15 * (out[i] - s_); y2[i] = s_
    out = y2 * np.clip(t / 1.2, 0, 1) * np.clip((SURE - t) / 1.5, 0, 1)
    out /= np.max(np.abs(out)) / 0.5
    with wave.open(yol, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if "--parca" in sys.argv:
        img = kare(int(1.0 * FPS)); KURBAN.a_deri.SetVisibility(False); pl.render()
        Image.fromarray(pl.screenshot(return_img=True)).resize((540, 960)).save(os.path.join(B, "_p_derisiz.png"))
        KURBAN.a_deri.SetVisibility(True)
        for a in KURBAN.a_k.values(): a.SetVisibility(False)
        pl.render(); Image.fromarray(pl.screenshot(return_img=True)).resize((540, 960)).save(os.path.join(B, "_p_kumassiz.png")); sys.exit()
    if "--kalan" in sys.argv:
        K = POZ.K[0] | POZ.K[1]; x, z = P0[:, 0], P0[:, 2]
        for lo in (150, 170, 190, 210):
            m = ~K & (np.abs(x) > lo) & (z > 550) & (z < 1000)
            print(lo, int(m.sum()), np.round(P0[m][:5]) if m.sum() else "")
        sys.exit()
    if "--rakip" in sys.argv:
        pp = pv.Plotter(off_screen=True, window_size=(800, 600)); mm_ = pv.PolyData(_RP, _ham.faces)
        pp.add_mesh(mm_, color="#cdb39a", smooth_shading=True); pp.add_mesh(pv.Plane(center=(0, 0, 0), i_size=4000, j_size=4000), color="#22cc55")
        pp.camera_position = [(-2600, 0, 400), (0, 0, 300), (0, 0, 1)]; pp.screenshot(os.path.join(B, "_rakip_yan.png")); sys.exit()
    if "--hata" in sys.argv:
        for t in (5.2, 7.2):
            tt = tau(t); ro = rakip_ofset(tt); P = Wt(_RP + ro)
            kp, ko = kamera(t, ro)
            print(t, "rakip min/max", np.round(P.min(0)), np.round(P.max(0)), "kamera", np.round(kp), "odak", np.round(ko), "bel", np.round(Wt(PELVIS)))
        sys.exit()
    if "--kare" in sys.argv:
        for s in [float(v) for v in os.environ.get("KARELER", "1.0,2.6,5.0,7.2,8.8,9.6,11.0,16.0,42.0,51.0").split(",")]:
            kare(int(s * FPS)).save(os.path.join(B, "_g3_%05.1f.png" % s))
        sys.exit()
    wav = os.path.join(B, "_ses_futbol3.wav"); ses_yap(wav)
    p = subprocess.Popen([FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow", "-b:v", "16M",
                          "-maxrate", "20M", "-bufsize", "32M", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for fr in range(N):
        p.stdin.write(kare(fr).tobytes())
        if fr % 150 == 0: print("kare", fr, flush=True)
    p.stdin.close(); err = p.stderr.read().decode()[-400:]
    print("ffmpeg:", p.wait(), "" if p.returncode == 0 else err)
