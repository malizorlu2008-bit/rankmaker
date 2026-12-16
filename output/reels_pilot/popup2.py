"""POP-UP PAPER — 'Makalelerle Gerçek Bilim'in imza formatı.

Her video gerçek bir makalenin açılır kitap gibi açılmasıyla başlar; 3D sahne sayfadan yükselir,
yeni kanıtlar masaya yeni kâğıt olarak düşer. Sayfalar sitenin tasarım dilinde (#EBEBEB kâğıt,
konu rengi bandı, Cormorant başlık, Mulish etiket, kesikli { } rozet).

Kemik: BodyParts3D gerçek femur modeli, orta hattından boyuna kesit (ders kitabı kesiti).
Kanıtlar (özetleri PubMed'den doğrulandı, hepsi menopoz sonrası kadınlar):
  1) Cong & Zhang, BMC Musculoskelet Disord 2025 (PMID 41063100): 11 RCT, 43.869 kişi —
     Ca+D: omurga, femur boynu, toplam kalçada anlamlı değişim yok (pelviste küçük artış).
  2) Bai ve ark., Nutrients 2025 (PMID 41470812): 13 RCT — egzersiz + Ca/D, tek başına Ca/D'ye göre
     bel omurgası ve femur boynunda anlamlı artış.
  3) Zhao ve ark., J Orthop Surg Res 2025 (PMID 40420105): 17 RCT, 690 kişi — direnç antrenmanı
     kemik yoğunluğunu anlamlı artırıyor.
Kullanım: python popup.py <ffmpeg> <çıktı.mp4> [--kare]
"""
import math, os, subprocess, sys, wave
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont
from skimage import filters

FF, OUT = sys.argv[1], sys.argv[2]
B = os.path.dirname(os.path.abspath(__file__))
FD = os.path.expanduser("~/.reels_fontlar/")
W, H, FPS, SURE = 1080, 1920, 30, 25.0
N = int(SURE * FPS)
KAGIT, MUREKKEP, SOLUK, CIZGI = "#EBEBEB", "#181818", "#808080", "#C9C9C9"
BORDO, BORDO_K, BORDO_Y = "#7C2A2C", "#3E1114", "#EADDDD"
YESIL, YESIL_A = "#254636", "#4cb37f"
KIREMIT_A = "#e0773f"
KREM = (243, 230, 204)

def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def geri(t):  # hafif taşmalı yerleşme (pop-up yayı)
    t = max(0.0, min(1.0, t)); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t
def ar(t, a, b): return ease((t - a) / (b - a))
def f_serif(b, ag=700, it=False):
    f = ImageFont.truetype(FD + ("Cormorant-Italic.ttf" if it else "Cormorant.ttf"), b); f.set_variation_by_axes([ag]); return f
def f_sans(b, ag=700):
    f = ImageFont.truetype(FD + "Mulish.ttf", b); f.set_variation_by_axes([ag]); return f
def sar(d, s, f, en):
    out, su = [], ""
    for k in s.split():
        dn = (su + " " + k).strip()
        if d.textlength(dn, font=f) <= en or not su: su = dn
        else: out.append(su); su = k
    return out + [su]

# ---------------- sayfa dokuları (site tasarımı) ----------------
def kesikli_rozet(d, x, y, metin, f, renk):
    w = d.textlength(metin, font=f) + 60; h = f.size + 36
    for xx in range(int(x), int(x + w), 22):
        d.line([(xx, y), (min(xx + 12, x + w), y)], fill=renk, width=4); d.line([(xx, y + h), (min(xx + 12, x + w), y + h)], fill=renk, width=4)
    for yy in range(int(y), int(y + h), 22):
        d.line([(x, yy), (x, min(yy + 12, y + h))], fill=renk, width=4); d.line([(x + w, yy), (x + w, min(yy + 12, y + h))], fill=renk, width=4)
    d.text((x + 30, y + 16), metin, font=f, fill=renk)
    return h

def makale_sayfasi(dergi, baslik, yazar, rozet, pmid, bant=BORDO, tohum=1):
    im = Image.new("RGB", (1200, 1600), KAGIT); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1200, 120], fill=bant)
    d.text((70, 42), "  ".join(dergi.upper()), font=f_sans(26, 800), fill=BORDO_Y)
    d.text((1130 - d.textlength(pmid, font=f_sans(26, 800)), 42), pmid, font=f_sans(26, 800), fill=BORDO_Y)
    y = 190
    for s in sar(d, baslik, f_serif(70, 700), 1060):
        d.text((70, y), s, font=f_serif(70, 700), fill=MUREKKEP); y += 76
    y += 20; d.text((70, y), yazar, font=f_serif(44, 500, True), fill=SOLUK); y += 90
    y += kesikli_rozet(d, 70, y, rozet, f_sans(40, 800), bant) + 50
    d.line([(70, y), (1130, y)], fill=CIZGI, width=3); y += 40
    d.text((70, y), "RESULTS", font=f_sans(30, 800), fill=bant); y += 60
    rr = np.random.default_rng(tohum)
    while y < 1520:                                  # gövde metni yerine soyut satırlar
        d.rounded_rectangle([70, y, 70 + int(rr.uniform(700, 1060)), y + 16], 8, fill=CIZGI); y += 42
    return np.array(im)

SAYFA1 = makale_sayfasi("BMC Musculoskelet Disord · 2025",
    "The effects of combined calcium and vitamin D supplementation on bone mineral density and fracture risk in postmenopausal women with osteoporosis",
    "Cong B, Zhang H.", "{ 11 RCTs  ·  43,869 women }", "PMID 41063100", tohum=1)
SAYFA2 = makale_sayfasi("Nutrients · 2025",
    "Effects of combined exercise and calcium/vitamin D supplementation on bone mineral density in postmenopausal women",
    "Bai J, Huang W, Yan R, Du X.", "{ 13 RCTs }", "PMID 41470812", bant=YESIL, tohum=2)
SAYFA3 = makale_sayfasi("J Orthop Surg Res · 2025",
    "Optimal resistance training parameters for improving bone mineral density in postmenopausal women",
    "Zhao F, Su W, Sun Y, et al.", "{ 17 RCTs  ·  690 women }", "PMID 40420105", bant=YESIL, tohum=3)
def bos_sayfa():
    im = Image.new("RGB", (1200, 1600), KAGIT); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1200, 120], fill=BORDO)
    d.text((70, 1470), "Fig. 1  —  human femur, longitudinal section", font=f_serif(44, 600, True), fill=SOLUK)
    return np.array(im)
SAYFA_SAG = bos_sayfa()

# ---------------- femur: hizala, kes ----------------
fm = pv.read(os.path.join(B, "femur_R.stl")).clean()
fm = fm.smooth_taubin(n_iter=150, pass_band=0.008).subdivide(1, "loop").smooth_taubin(n_iter=60, pass_band=0.02)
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
fm = fm.compute_normals(auto_orient_normals=True)
fm.translate((-np.mean(fm.bounds[:2]), 0, -fm.bounds[4] + 2), inplace=True)
FB = fm.bounds
ARKA = fm.clip(normal=(0, -1, 0), origin=(0, 0, 0))
ON = fm.clip(normal=(0, 1, 0), origin=(0, 0, 0))
X0, X1, Z0, Z1 = FB[0] - 2, FB[1] + 2, FB[4] - 2, FB[5] + 2
TW = 900; TH = int(TW * (Z1 - Z0) / (X1 - X0))
XX, ZZ = np.meshgrid(np.linspace(X0, X1, TW), np.linspace(Z1, Z0, TH))
D = pv.PolyData(np.c_[XX.ravel(), np.zeros(XX.size), ZZ.ravel()]).compute_implicit_distance(fm)["implicit_distance"].reshape(TH, TW)
rr = np.random.default_rng(4)
def _yon_gurultu(sy, sx, tohum):
    g = filters.gaussian(np.random.default_rng(tohum).standard_normal((TH, TW)), sigma=(sy, sx)); return g / g.std()
N1 = _yon_gurultu(9, 4, 4); N2 = _yon_gurultu(4, 9, 5)          # dikey + yatay trabekül çizgileri
ZN = (ZZ - Z0) / (Z1 - Z0)
GOVDE = np.clip(np.minimum(ZN - 0.17, 0.74 - ZN) / 0.08, 0, 1)    # 0 uç, 1 gövde ortası
IC = D < 0; DER = -D
KAB = 1.3 + 3.2 * GOVDE
KORTEKS = IC & (DER < KAB)
_dok = {}
def doku(kal):
    k = round(kal, 3)
    if k not in _dok:
        ucta = 1 - GOVDE
        sunger = IC & ~KORTEKS & ((np.abs(N1) < k * ucta) | (np.abs(N2) < k * 0.6 * ucta))
        img = np.zeros((TH, TW, 4), np.uint8)
        kirmizi = np.array([128, 34, 38]); sari = np.array([222, 176, 96])
        ilik = (kirmizi[None, None, :] * (1 - GOVDE[..., None]) + sari[None, None, :] * GOVDE[..., None]).astype(np.uint8)
        img[..., :3] = ilik; img[..., 3] = 255; img[~IC] = (236, 224, 198, 255)
        img[sunger] = (246, 235, 212, 255); img[KORTEKS] = (236, 224, 198, 255)
        tx = pv.Texture(np.flipud(img)); tx.interpolate = True; tx.mipmap = True
        _dok[k] = tx
    return _dok[k]
# Kapak: yalnızca kemiğin içine düşen hücrelerden oluşan opak yüzey (gölge modu saydam dokuyu çizmiyor)
_nx = 220; _nz = int(_nx * (Z1 - Z0) / (X1 - X0))
_g = pv.ImageData(dimensions=(_nx + 1, 1, _nz + 1), spacing=((X1 - X0) / _nx, 1, (Z1 - Z0) / _nz), origin=(X0, -0.25, Z0)).extract_surface()
_mer = _g.cell_centers().points
_ic = pv.PolyData(_mer).compute_implicit_distance(fm)["implicit_distance"] < 0.15
KAPAK = _g.extract_cells(np.where(_ic)[0]).extract_surface()
_kp = KAPAK.points
KAPAK.active_texture_coordinates = np.c_[(_kp[:, 0] - X0) / (X1 - X0), (_kp[:, 2] - Z0) / (Z1 - Z0)].astype(np.float32)
BAS_Z = FB[5]

# ---------------- sahne ----------------
SS = 1.5                                   # süper örnekleme: 1.5x çiz, küçült
pl = pv.Plotter(off_screen=True, window_size=(int(W * SS), int(H * SS)))
pl.set_background("#0a0e16")
def tex(arr):
    t = pv.Texture(arr); t.interpolate = True; t.mipmap = True; return t
# masa: ceviz doku (kavurma tonları)
def ahsap(w=2048, h=1024, tohum=3):
    r = np.random.default_rng(tohum)
    x = np.linspace(0, 1, w)[None, :]; y = np.linspace(0, 1, h)[:, None]
    lif = np.sin((y * 60 + filters.gaussian(r.standard_normal((h, w)), sigma=(2, 40)) * 6) * np.pi)
    ince = filters.gaussian(r.standard_normal((h, w)), sigma=(0.6, 12))
    v = 0.5 + 0.22 * lif + 0.12 * ince
    a = np.array([62, 36, 22]); b = np.array([126, 74, 40])
    return np.clip(a + (b - a) * v[..., None], 0, 255).astype(np.uint8)
MASA = pv.Box(bounds=(-900, 900, -560, 640, -44, -14)).texture_map_to_plane(origin=(-900, -560, -14), point_u=(900, -560, -14), point_v=(-900, 640, -14))
pl.add_mesh(MASA, texture=tex(ahsap()), ambient=0.18, diffuse=0.8, specular=0.35, specular_power=40)
# duvar + kitaplık (kitaplar sitenin 8 rengi + krem)
pl.add_mesh(pv.Plane(center=(0, 760, 500), direction=(0, -1, 0), i_size=2600, j_size=1400), color="#152033", ambient=0.12, diffuse=0.7)
RENK8 = ["#254636", "#7C2A2C", "#8C4526", "#7E4A28", "#41552F", "#20395C", "#4A3059", "#3A3A3A", "#E9E2D9", "#DFE5E1"]
_r = np.random.default_rng(11); kitaplar = []; raflar = []
for raf in (60, 300, 540):
    raflar.append(pv.Box(bounds=(-820, 820, 600, 740, raf - 14, raf)))
    xx = -800
    while xx < 800:
        w = _r.uniform(16, 34); h = _r.uniform(130, 205); egik = _r.uniform() < 0.06
        kb = pv.Box(bounds=(xx, xx + w, 620, 720, raf, raf + h))
        if egik: kb = kb.rotate_y(_r.uniform(8, 16), point=(xx + w, 670, raf), inplace=False)
        pl.add_mesh(kb, color=_r.choice(RENK8), ambient=0.12, diffuse=0.75, specular=0.15)
        xx += w + _r.uniform(0, 3) + (40 if _r.uniform() < 0.04 else 0)
pl.add_mesh(raflar[0].append_polydata(*raflar[1:]), color="#3b2416", ambient=0.12, diffuse=0.8)
# masa lambası (gece rengi), sıcak spot
LAMBA_P = np.array([-500.0, 300.0, 0.0])
pl.add_mesh(pv.Cylinder(center=LAMBA_P + (0, 0, -8), direction=(0, 0, 1), radius=60, height=14, resolution=60), color="#2b2b2b", specular=0.7, specular_power=50)
kol1 = pv.Line(LAMBA_P, LAMBA_P + (40, -10, 300)).tube(radius=5); kol2 = pv.Line(LAMBA_P + (40, -10, 300), LAMBA_P + (170, -120, 380)).tube(radius=5)
pl.add_mesh(kol1.append_polydata(kol2), color="#2b2b2b", specular=0.8, specular_power=60)
SAPKA_MERKEZ = LAMBA_P + np.array([230, -170, 360])
yon = np.array([0.0, 0.0, 0.0]) - SAPKA_MERKEZ + np.array([0, -20, 120]); yon /= np.linalg.norm(yon)
pl.add_mesh(pv.Cone(center=SAPKA_MERKEZ, direction=-yon, height=80, radius=58, resolution=60, capping=False), color="#7C2A2C", specular=0.6, specular_power=40)
pl.add_mesh(pv.Sphere(center=SAPKA_MERKEZ + yon * 22, radius=16), color="#fff4d6", ambient=1.0, diffuse=0.0)
# arşiv yığını (arkada sağda) — makaleler buradan çıkıyor
ARSIV = np.array([300.0, 300.0, -14.0]); yig = []
for k in range(14):
    yig.append(pv.Box(bounds=(-120, 120, -160, 160, k * 3.2, k * 3.2 + 2.4)).rotate_z(_r.uniform(-6, 6), inplace=False).translate(ARSIV, inplace=False))
pl.add_mesh(yig[0].append_polydata(*yig[1:]), color="#e6e2d8", ambient=0.25, diffuse=0.8)
pl.add_mesh(pv.Cylinder(center=(-260, -260, -9), direction=(1, 0.35, 0), radius=4.5, height=170, resolution=6), color="#8C4526", specular=0.4)   # kurşun kalem
pl.remove_all_lights()
pl.add_light(pv.Light(position=tuple(SAPKA_MERKEZ + yon * 30), focal_point=(0, -20, 120), color="#ffd59a", intensity=1.25,
                      positional=True, cone_angle=48, exponent=6, attenuation_values=(1, 0, 0)))
pl.add_light(pv.Light(position=(900, -500, 700), focal_point=(0, 0, 80), color="#a9c1ff", intensity=0.5))
pl.add_light(pv.Light(position=(-200, -900, 200), focal_point=(0, 0, 150), color="#fff0e0", intensity=0.22))
pl.add_light(pv.Light(position=(0, 600, 900), focal_point=(0, 0, 100), color="#cfd9ff", intensity=0.18))
pl.enable_shadows()
GEN, BOY, ACI = 230, 300, 9
def sayfa_poly(sol, aci, z=0.0):
    p = pv.PolyData(np.array([(0, -BOY / 2 - 40, z), (GEN, -BOY / 2 - 40, z), (GEN, BOY / 2 - 40, z), (0, BOY / 2 - 40, z)], float), faces=[4, 0, 1, 2, 3])
    p.active_texture_coordinates = np.array([(1, 0), (0, 0), (0, 1), (1, 1)] if sol else [(0, 0), (1, 0), (1, 1), (0, 1)], np.float32)
    if sol: p.points[:, 0] *= -1
    return p.rotate_y(aci if sol else -aci, point=(0, 0, 0), inplace=False)
for sol in (True, False):
    yig = pv.Box(bounds=(-GEN if sol else 0, 0 if sol else GEN, -BOY / 2 - 40, BOY / 2 - 40, -12, -1)).rotate_y(ACI if sol else -ACI, point=(0, 0, 0), inplace=False)
    pl.add_mesh(yig, color="#d4d0c8", ambient=0.3)
pl.add_mesh(pv.Cylinder(center=(0, -40, -6), direction=(0, 1, 0), radius=6, height=BOY, resolution=24), color=BORDO_K, specular=0.3)
SAG = pl.add_mesh(sayfa_poly(False, ACI), texture=tex(SAYFA_SAG), ambient=0.22, diffuse=0.78, specular=0.05)
SOL_AKTOR = pl.add_mesh(sayfa_poly(True, ACI), texture=tex(SAYFA1), ambient=0.22, diffuse=0.78, specular=0.05)
A_ARKA = pl.add_mesh(ARKA, color="#efe3c8", ambient=0.25, diffuse=0.85, specular=0.25, specular_power=20, smooth_shading=True)
A_ON = pl.add_mesh(ON, color="#efe3c8", ambient=0.25, diffuse=0.85, specular=0.25, specular_power=20, smooth_shading=True)
A_KAP = pl.add_mesh(KAPAK, texture=doku(0.11), ambient=0.45, diffuse=0.6)
PIVOT = (0.0, 0.0, 0.0)
for a in (A_ARKA, A_ON, A_KAP): a.SetOrigin(*PIVOT)

def yogunluk(t):
    if t < 11.2: return 0.11
    if t < 21: return lerp(0.11, 0.42, min(1, (t - 11.2) / 9.0)) + 0.012 * (vurus(t) > 0.5)
    return 0.42
VURUSLAR = [11.6 + k * 0.9 for k in range(6)] + [17.8 + k * 0.7 for k in range(5)]
def vurus(t):
    gec = [t - x for x in VURUSLAR if 0 <= t - x < 0.3]
    return max(0, 1 - min(gec) / 0.3) if gec else 0

# hap yağmuru
HR = np.random.default_rng(9); HAP_N = 40
HX = HR.uniform(-160, 160, HAP_N); HY = HR.uniform(-60, 40, HAP_N); HT = np.sort(HR.uniform(5.8, 8.8, HAP_N)); HROT = HR.uniform(0, 180, HAP_N)
def hap_mesh(t):
    parca1, parca2 = [], []
    for x, y, t0, r in zip(HX, HY, HT, HROT):
        if t < t0 - 0.8: continue
        u = min(1, (t - (t0 - 0.8)) / 0.8); z = lerp(520, 5, u * u)
        if u >= 1:  # sayfaya düşünce minik zıplama
            z = 5 + 10 * abs(math.sin((t - t0) * 9)) * math.exp(-(t - t0) * 6)
        c1 = pv.Capsule(center=(0, 0, 0), direction=(1, 0, 0), radius=7.5, cylinder_length=18) if hasattr(pv, "Capsule") else pv.Cylinder(radius=5, height=22, direction=(1, 0, 0))
        m = c1.rotate_z(r, inplace=False).translate((x, y, z), inplace=False)
        yarim = m.clip(normal=(math.cos(math.radians(r)), math.sin(math.radians(r)), 0), origin=(x, y, z))
        diger = m.clip(normal=(-math.cos(math.radians(r)), -math.sin(math.radians(r)), 0), origin=(x, y, z))
        parca1.append(yarim); parca2.append(diger)
    return parca1, parca2

# yük okları (kâğıttan, kiremit)
def ok_mesh(t):
    v = vurus(t)
    if not (11.2 <= t < 21.0): return None
    son = [x for x in VURUSLAR if x <= t]
    faz = (t - son[-1]) if son else 1
    z = BAS_Z + 4 + 26 * min(1, faz / 0.5)
    o = pv.Arrow(start=(0, 0, 0), direction=(0, 0, -1), tip_length=0.45, tip_radius=0.24, shaft_radius=0.09, scale=44)
    return o.translate((-8, -6, z + 44), inplace=False)

# masaya düşen yeni kâğıtlar
def kagit_dus(t, t0, sol):
    """Kâğıt arkadaki arşiv yığınından kalkar, kavis çizip sayfaya iner."""
    if t < t0: return None
    u = ar(t, t0, t0 + 1.3)
    p = sayfa_poly(sol, ACI, z=0.9)
    hedef = np.zeros(3); bas = ARSIV + np.array([-(GEN / 2 if not sol else -GEN / 2), 40, 50])
    yer = bas + (hedef - bas) * u + np.array([0, 0, math.sin(u * math.pi) * 220])
    rz = lerp(-35 if sol else 35, 0, u); rx = math.sin(u * math.pi) * (18 if sol else -18)
    return p.rotate_x(rx, point=(0, 0, 0), inplace=False).rotate_z(rz, point=(0, 0, 0), inplace=False).translate(yer, inplace=False)

def _el(t, genlik):
    return np.array([math.sin(t * 1.3) + 0.5 * math.sin(t * 2.9 + 1), math.sin(t * 1.1 + 2) + 0.4 * math.sin(t * 3.7), 0.6 * math.sin(t * 1.7 + 4)]) * genlik
def kamera(t):
    poz, odak = _kamera_ham(t)
    return poz + _el(t, 2.2), odak + _el(t + 7, 0.8)
def _yorunge(t, a, b, aci0, aci1, r, z, odak_z):
    u = ar(t, a, b); ang = math.radians(lerp(aci0, aci1, u))
    return np.array([math.sin(ang) * r, -math.cos(ang) * r, z]), np.array([0, 0, odak_z])
def _kamera_ham(t):
    if t < 3.6:
        u = ar(t, 0, 3.6); poz = np.array([lerp(260, -60, u), lerp(-980, -680, u), lerp(640, 370, u)]); odak = np.array([0, 40, lerp(120, 165, u)])
        v = vurus(t); s = np.zeros(3); return poz, odak
    if t < 10.0:
        return _yorunge(t, 3.6, 10.0, -8, 14, lerp(690, 560, ar(t, 3.6, 5.2)), lerp(370, 300, ar(t, 3.6, 5.2)), lerp(165, 205, ar(t, 3.6, 5.2)))
    if t < 11.2:      # arkaya dön: kâğıt arşivden kalkıyor
        u = ar(t, 10.0, 10.9); return np.array([lerp(130, 40, u), lerp(-540, -760, u), lerp(300, 430, u)]), np.array([lerp(0, 120, u), lerp(0, 120, u), lerp(205, 120, u)])
    if t < 16.6:
        p, o = _yorunge(t, 11.2, 16.6, 10, -10, 570, 300, 205); u = ar(t, 11.2, 12.3)
        return np.array([40, -760, 430]) * (1 - u) + p * u, np.array([120, 120, 120]) * (1 - u) + o * u
    if t < 17.8:
        u = ar(t, 16.6, 17.5); return np.array([lerp(-60, -40, u), lerp(-560, -770, u), lerp(300, 430, u)]), np.array([lerp(0, 80, u), lerp(0, 140, u), lerp(205, 120, u)])
    p, o = _yorunge(t, 17.8, 21.5, -12, 6, 560, 300, 205); u = ar(t, 17.8, 18.8)
    return np.array([-40, -770, 430]) * (1 - u) + p * u, np.array([80, 140, 120]) * (1 - u) + o * u
def _kamera_eski(t):
    if t < 3.6:
        u = ar(t, 0, 3.6); poz = np.array([lerp(80, -40, u), lerp(-760, -660, u), lerp(520, 360, u)]); odak = np.array([0, -20, 165])
    elif t < 10.0:
        u = ar(t, 3.6, 5.2); poz = np.array([lerp(-40, -70, u), lerp(-640, -560, u), lerp(330, 300, u)]); odak = np.array([0, 0, lerp(120, 205, u)])
    elif t < 11.2:
        u = ar(t, 10.0, 11.0); poz = np.array([lerp(-60, 60, u), lerp(-430, -600, u), lerp(230, 330, u)]); odak = np.array([0, -20, 125])
    elif t < 16.6:
        u = ar(t, 11.2, 12.4); poz = np.array([lerp(60, 60, u), lerp(-600, -560, u), lerp(330, 300, u)]); odak = np.array([0, 0, 205])
    elif t < 17.8:
        u = ar(t, 16.6, 17.5); poz = np.array([lerp(50, -80, u), lerp(-440, -600, u), lerp(240, 340, u)]); odak = np.array([0, -20, 125])
    else:
        u = ar(t, 17.8, 19.0); poz = np.array([lerp(-80, -50, u), lerp(-600, -560, u), lerp(340, 300, u)]); odak = np.array([0, 0, 205])
    v = vurus(t); s = np.array([3, -3, 2]) * v * (1 if int(t * 30) % 2 else -1)
    return poz + s, odak + s

def kare(fr):
    t = fr / FPS
    # kitap açılışı + pop-up
    ac = geri(ar(t, 0.15, 1.5)) if t < 1.6 else 1.0
    SOL_AKTOR.SetOrigin(0, 0, 0); SOL_AKTOR.SetOrientation(0, lerp(-(180 - 2 * ACI), 0, min(1, ac)), 0)
    dik = geri((t - 0.7) / 1.1) if t < 1.8 else 1.0
    for a in (A_ARKA, A_ON, A_KAP): a.SetOrientation(lerp(-88, 0, dik), 0, 0)
    # ön yarı kayarak açılır
    ay = ar(t, 3.6, 5.0)
    A_ON.SetPosition(0, -lerp(0, 260, ay), lerp(0, 60, ay)); A_ON.GetProperty().SetOpacity(1 - ay)
    A_ON.SetVisibility(ay < 0.99)
    A_KAP.SetVisibility(t >= 3.6)
    A_KAP.texture = doku(yogunluk(t))
    # sıkışma
    s = 1 - 0.03 * vurus(t)
    for a in (A_ARKA, A_ON, A_KAP): a.SetScale(1, 1, s)
    # haplar
    p1, p2 = hap_mesh(t)
    if p1:
        pl.add_mesh(p1[0].append_polydata(*p1[1:]) if len(p1) > 1 else p1[0], name="hap1", color="#b8403f", ambient=0.3, specular=0.6, specular_power=30, smooth_shading=True)
        pl.add_mesh(p2[0].append_polydata(*p2[1:]) if len(p2) > 1 else p2[0], name="hap2", color="#f4ead6", ambient=0.3, specular=0.6, specular_power=30, smooth_shading=True)
    else:
        pl.remove_actor("hap1"); pl.remove_actor("hap2")
    if t > 10.0 and p1:
        pl.remove_actor("hap1"); pl.remove_actor("hap2")
    om = ok_mesh(t)
    if om is not None: pl.add_mesh(om, name="ok", color=KIREMIT_A, ambient=0.35, specular=0.4, smooth_shading=True)
    else: pl.remove_actor("ok")
    for ad, t0, sol, tex in (("k2", 10.0, False, SAYFA2), ("k3", 16.6, True, SAYFA3)):
        m = kagit_dus(t, t0, sol)
        if m is not None: pl.add_mesh(m, name=ad, texture=_tex_ob[ad], ambient=0.22, diffuse=0.78)
    poz, odak = kamera(t)
    v = vurus(t); sars = np.array([2.5, -2.5, 1.5]) * v * (1 if fr % 2 else -1)
    pl.camera_position = [tuple(poz + sars), tuple(odak + sars), (0, 0, 1)]; pl.camera.view_angle = 40
    pl.renderer.ResetCameraClippingRange(); pl.render()
    ham = pl.screenshot(return_img=True)
    img = Image.fromarray(odak_bulanikligi(ham, pl.get_image_depth(fill_value=None), np.linalg.norm(odak - poz)))
    img = renk_tonu(img.resize((W, H), Image.LANCZOS), fr)
    return yazilar(img.convert("RGBA"), t)

from PIL import ImageFilter
IMZA = open(os.path.expanduser("~/.reels_imza")).read().strip() if os.path.exists(os.path.expanduser("~/.reels_imza")) else ""  # kanal imzasi depoda tutulmaz
def odak_bulanikligi(rgb, derinlik, odak_mesafe):
    """Derinlik haritasıyla alan derinliği: odak düzleminden uzaklaştıkça bulanıklaşır."""
    d = np.abs(np.nan_to_num(derinlik, nan=1e5))
    if d.shape != rgb.shape[:2]: d = np.array(Image.fromarray(d.astype(np.float32)).resize((rgb.shape[1], rgb.shape[0])))
    fark = np.clip((d - odak_mesafe) / (odak_mesafe * 0.9), 0, 1) ** 1.2 + np.clip((odak_mesafe - d) / (odak_mesafe * 0.5), 0, 1) * 0.6
    im = Image.fromarray(rgb)
    b1 = np.asarray(im.filter(ImageFilter.GaussianBlur(4 * SS))).astype(np.float32)
    b2 = np.asarray(im.filter(ImageFilter.GaussianBlur(10 * SS))).astype(np.float32)
    a = np.clip(fark, 0, 1)[..., None]; o = rgb.astype(np.float32)
    out = np.where(a < 0.5, o * (1 - a * 2) + b1 * (a * 2), b1 * (1 - (a - 0.5) * 2) + b2 * ((a - 0.5) * 2))
    return np.clip(out, 0, 255).astype(np.uint8)
_YX = np.linspace(-1, 1, W)[None, :]; _YY = np.linspace(-1, 1, H)[:, None]
VINYET = (1 - 0.42 * np.clip((_YX ** 2 * 0.9 + _YY ** 2 * 0.55) - 0.15, 0, 1))[..., None]
def renk_tonu(img, fr):
    a = np.asarray(img).astype(np.float32) / 255.0
    a = a * VINYET
    a = a ** 0.95                                              # hafif kaldırılmış gölgeler
    a[..., 0] *= 1.025; a[..., 2] *= 0.975                     # sıcak ton (lamba)
    gren = np.random.default_rng(fr).normal(0, 0.012, a.shape[:2])[..., None]
    return Image.fromarray(np.clip((a + gren) * 255, 0, 255).astype(np.uint8))
_tex_ob = {"k2": tex(SAYFA2), "k3": tex(SAYFA3)}

def ekrana(p):
    r = pl.renderer; r.SetWorldPoint(p[0], p[1], p[2], 1.0); r.WorldToDisplay()
    x, y, _ = r.GetDisplayPoint(); return x / SS, H - y / SS

# ---------------- yazı katmanı (site tipografisi) ----------------
BEYAZ = (255, 255, 255)
def yaz(d, xy, s, f, renk, alfa=255, kont=4):
    d.text((xy[0] - d.textlength(s, font=f) / 2, xy[1]), s, font=f, fill=tuple(renk[:3]) + (alfa,), stroke_width=kont, stroke_fill=(8, 10, 18, alfa))
def blok(d, satirlar, t, a, b, y=210):
    fi = (t - a) * FPS; alfa = int(255 * min(1, fi / 6, (b - t) * FPS / 5))
    for s, f, renk in satirlar:
        while d.textlength(s, font=f) > W - 100: f = ImageFont.truetype(f.path, f.size - 3); f.set_variation_by_axes([700])
        yaz(d, (W / 2, y + (1 - min(1, fi / 6)) * 18), s, f, renk, alfa, max(3, f.size // 16)); y += int(f.size * 1.12)
def rozet(d, x, y, s, renk, alfa):
    f = f_sans(34, 800); w = d.textlength(s, font=f) + 44; h = 66; x -= w / 2
    d.rounded_rectangle([x, y, x + w, y + h], 33, fill=(11, 18, 32, int(alfa * 0.85)))
    for xx in range(int(x + 20), int(x + w - 20), 18):
        d.line([(xx, y), (xx + 9, y)], fill=tuple(renk) + (alfa,), width=3); d.line([(xx, y + h), (xx + 9, y + h)], fill=tuple(renk) + (alfa,), width=3)
    d.text((x + 22, y + 14), s, font=f, fill=tuple(renk) + (alfa,))
def etiket(d, p3, s, dx, dy, alfa):
    x, y = ekrana(p3); x2, y2 = x + dx, y + dy
    d.line([(x, y), (x2, y2)], fill=(255, 255, 255, alfa), width=3); d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 255, 255, alfa))
    f = f_serif(46, 600, True); tx = x2 + (10 if dx > 0 else -d.textlength(s, font=f) - 10)
    d.text((tx, y2 - 30), s, font=f, fill=(255, 255, 255, alfa), stroke_width=3, stroke_fill=(8, 10, 18, alfa))

def yazilar(img, t):
    k = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(k)
    kr = tuple(KREM); bor = (232, 120, 120); yes = (120, 222, 160)
    if 0.3 <= t < 3.6: blok(d, [("Does calcium alone", f_sans(68, 900), BEYAZ), ("protect your bones?", f_serif(104, 700), kr)], t, 0.3, 3.6)
    if 1.8 <= t < 3.6: rozet(d, W / 2, 1520, "PAPER 1  ·  BMC 2025", (232, 200, 200), int(255 * min(1, (t - 1.8) * 4)))
    if 4.6 <= t < 6.0:
        a = int(255 * min(1, (t - 4.6) * 4, (6.0 - t) * 4))
        blok(d, [("inside your thigh bone", f_serif(84, 600, True), kr)], t, 4.6, 6.0)
        etiket(d, (12, -1, BAS_Z - 35), "spongy bone", 190, 70, a)
        etiket(d, (2, -1, (Z0 + Z1) * 0.45), "marrow", 190, 40, a)
        etiket(d, (X0 + 6, -1, (Z0 + Z1) * 0.55), "hard shell", -150, 60, a)
    if 6.0 <= t < 10.0: blok(d, [("Calcium + vitamin D pills", f_sans(58, 900), BEYAZ), ("11 RCTs · 43,869 women", f_serif(76, 700), kr),
                                  ("spine & hip: no significant gain", f_sans(46, 800), bor)], t, 6.0, 10.0)
    if 10.0 <= t < 11.4: rozet(d, W / 2, 1520, "PAPER 2  ·  NUTRIENTS 2025", (200, 232, 210), int(255 * min(1, (t - 10.0) * 4, (11.4 - t) * 4)))
    if 11.2 <= t < 16.6: blok(d, [("Add exercise", f_sans(70, 900), BEYAZ), ("13 RCTs", f_serif(96, 700), kr),
                                   ("spine & femoral neck: significant gain", f_sans(44, 800), yes)], t, 11.2, 16.6)
    if 16.6 <= t < 18.0: rozet(d, W / 2, 1520, "PAPER 3  ·  J ORTHOP SURG RES 2025", (200, 232, 210), int(255 * min(1, (t - 16.6) * 4, (18.0 - t) * 4)))
    if 17.8 <= t < 21.0: blok(d, [("Resistance training", f_sans(70, 900), BEYAZ), ("17 RCTs · 690 women", f_serif(84, 700), kr),
                                   ("bone density: significant gain", f_sans(46, 800), yes)], t, 17.8, 21.0)
    if 6.0 <= t < 21.0 and not (10.0 <= t < 11.4 or 16.6 <= t < 18.0):   # yoğunluk göstergesi (site tarzı ince çubuk)
        y = 590; x0, x1 = 220, W - 220; oran = (yogunluk(t) - 0.11) / 0.31
        d.text((x0, y - 46), "SPONGY BONE  (illustration)", font=f_sans(26, 800), fill=(200, 205, 222, 220))
        d.rounded_rectangle([x0, y, x1, y + 14], 7, fill=(60, 66, 90, 220))
        d.rounded_rectangle([x0, y, x0 + max(14, (x1 - x0) * (0.12 + 0.88 * oran)), y + 14], 7, fill=(bor if oran < 0.3 else yes) + (240,))
    if t >= 21.0:         # imza kapanış kartı
        u = ar(t, 21.0, 21.6); y0 = int(lerp(H, 0, u))
        kart = Image.new("RGBA", (W, H), (235, 235, 235, 255)); kd = ImageDraw.Draw(kart)
        kd.rectangle([0, 0, W, 16], fill=BORDO)
        def ks(s, f, y, renk):
            kd.text(((W - kd.textlength(s, font=f)) / 2, y), s, font=f, fill=renk)
        ks("C A L C I U M   I S   T H E   B R I C K .", f_sans(34, 800), 560, SOLUK)
        ks("Load is the order.", f_serif(116, 700), 620, MUREKKEP)
        kd.line([(W / 2 - 160, 820), (W / 2 + 160, 820)], fill=CIZGI, width=3)
        ks("Makalelerle Gerçek Bilim", f_serif(78, 700), 900, BORDO)
        ks("science, made with papers", f_serif(52, 500, True), 990, SOLUK)
        kesikli_rozet(kd, W / 2 - 230, 1110, "{ 3 papers · sources in caption }", f_sans(32, 800), BORDO)
        ks(IMZA, f_sans(46, 800), 1290, MUREKKEP)
        k.alpha_composite(kart, (0, y0))
    return Image.alpha_composite(img, k).convert("RGB")

# ---------------- ses: celesta/piyano + kâğıt ----------------
SR = 44100
def nota(m): return 440.0 * 2 ** ((m - 69) / 12)
def ekle(out, bas, s):
    i0 = int(bas * SR); j = min(len(out), i0 + len(s)); out[i0:j] += s[:j - i0]
def piyano(m, vol=0.2, sure=1.6):
    n = int(sure * SR); t = np.arange(n) / SR; f = nota(m)
    s = sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (2.2 + h * 1.3)) / h for h in (1, 2, 3, 4))
    return s * np.minimum(1, t * 400) * vol
def kagit_ses(vol=0.3, sure=0.5):
    n = int(sure * SR); g = np.random.RandomState(7).uniform(-1, 1, n); y = np.empty(n); s = 0.0
    for i in range(n): s += 0.25 * (g[i] - s); y[i] = g[i] - s
    return y * np.sin(np.linspace(0, np.pi, n)) ** 2 * vol
def bum(vol, sure, f0):
    n = int(sure * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (f0 - 18 * t) * t) * np.exp(-t * 4) + np.random.RandomState(4).uniform(-1, 1, n) * np.exp(-t * 45) * 0.3) * vol
def tik(f, vol): n = int(0.08 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * f * t) * np.exp(-t * 50) * vol
def ses_yap(yol):
    out = np.zeros(int(SURE * SR))
    # sakin, zarif arpej (A minör -> C majör aydınlanma)
    ilerleme = [(0, [57, 64, 69, 72]), (5.6, [53, 60, 65, 69]), (11.2, [60, 64, 67, 72]), (16.6, [55, 62, 67, 71]), (21.0, [60, 64, 67, 72, 76])]
    for i, (bas, akor) in enumerate(ilerleme):
        son = ilerleme[i + 1][0] if i + 1 < len(ilerleme) else SURE
        k = 0; tt = bas
        while tt < son - 0.1:
            ekle(out, tt, piyano(akor[k % len(akor)] + (12 if (k % 8) == 7 else 0), 0.10 if bas < 11 else 0.12)); k += 1; tt += 0.28
        ekle(out, bas, piyano(akor[0] - 24, 0.18, 3.0))
    ekle(out, 0.1, kagit_ses(0.5, 0.8)); ekle(out, 1.3, bum(0.4, 0.5, 90))          # kitap açılır, kemik pop
    ekle(out, 3.6, kagit_ses(0.25, 1.2))                                              # ön yarı kayar
    for t0 in HT: ekle(out, t0, tik(1900 + (hash(round(t0, 3)) % 5) * 180, 0.12))  # hap tıkırtısı
    ekle(out, 8.0, piyano(52, 0.18, 1.5))
    for t0 in (10.0, 16.6): ekle(out, t0, kagit_ses(0.45, 0.9)); ekle(out, t0 + 0.85, bum(0.25, 0.4, 120))
    for x in VURUSLAR: ekle(out, x, bum(0.55, 0.6, 55))
    ekle(out, 13.0, piyano(76, 0.18)); ekle(out, 13.15, piyano(81, 0.18)); ekle(out, 19.0, piyano(79, 0.18)); ekle(out, 19.15, piyano(84, 0.18))
    ekle(out, 21.0, kagit_ses(0.4, 0.7))
    out /= np.max(np.abs(out)) / 0.9
    with wave.open(yol, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if "--kare" in sys.argv:
        for s in (0.9, 2.6, 4.2, 5.2, 7.5, 10.5, 13.0, 17.2, 19.5, 22.5):
            kare(int(s * FPS)).save(os.path.join(B, "_w%04.1f.png" % s))
        sys.exit()
    wav = os.path.join(B, "_ses_popup.wav"); ses_yap(wav)
    p = subprocess.Popen([FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "15", "-preset", "slow", "-tune", "film",
                          "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                          "-shortest", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for fr in range(N):
        p.stdin.write(kare(fr).tobytes())
        if fr % 150 == 0: print("kare", fr, flush=True)
    p.stdin.close(); err = p.stderr.read().decode()[-400:]
    print("ffmpeg:", p.wait(), "" if p.returncode == 0 else err)
