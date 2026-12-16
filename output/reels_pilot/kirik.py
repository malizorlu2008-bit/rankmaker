"""Kırık kemik nasıl iyileşir? — saydam vücut + tam iskelet; femur dışarı çıkar, kırılır, 4 evrede iyileşir.

Model: BodyParts3D (DBCLS; CC BY-SA 2.1 JP) — deri + 238 kemik parçası, femur aynı veri setinden.
Yazı tipi: IBM Plex Serif / Sans (TDC 2018 Judge's Choice; SIL OFL).
Kaynaklar (PubMed'den doğrulandı):
  Marsell R, Einhorn TA. The biology of fracture healing. Injury 2011;42(6):551-5. PMID 21489527
    - inflamasyon ilk 24 saatte zirve, 7 günde tamam; yumuşak kallus zirvesi 7-9. gün (hayvan modelleri);
      yeniden şekillenme 3-4. haftada başlar, yıllar sürebilir; kıkırdak kallus -> damarlanma + kireçlenme -> yeniden şekillenme
  Einhorn TA, Gerstenfeld LC. Fracture healing: mechanisms and interventions. Nat Rev Rheumatol 2015;11:45-54. PMID 25266456
    - kırıkların ~%10'u normal iyileşmez
Kullanım: python kirik.py <ffmpeg> <çıktı.mp4> [--kare]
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
W, H, FPS, SURE = 1080, 1920, 30, 30.0
N = int(SURE * FPS)
SS = 1.5

def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def ar(t, a, b): return ease((t - a) / (b - a))

def serif(b, it=False, kalin=True):
    return ImageFont.truetype(os.path.join(FD, "IBMPlexSerif-MediumItalic.ttf" if it else ("IBMPlexSerif-SemiBold.ttf" if kalin else "IBMPlexSerif-Medium.ttf")), b)
def sans(b, ag=600):
    f = ImageFont.truetype(os.path.join(FD, "IBMPlexSans-VF.ttf"), b); f.set_variation_by_axes([ag, 100]); return f

KAGIT, MUREKKEP, SOLUK, CIZGI = "#EBEBEB", "#181818", "#808080", "#C9C9C9"
BORDO, BORDO_Y = "#7C2A2C", "#EADDDD"

# ---------------- femur: hizalama (popup serisiyle aynı) ----------------
fm = pv.read(os.path.join(B, "iskelet", "FMA24474.stl")).clean()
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
A = fm.points.copy()
ma, mo = A.mean(0), ORIG.mean(0); Ac, Oc = A - ma, ORIG - mo
U, S_, Vt = np.linalg.svd(Oc.T @ Ac / len(A)); Dm = np.eye(3); Dm[2, 2] = np.sign(np.linalg.det(U @ Vt))
Rr = U @ Dm @ Vt; olc = np.trace(np.diag(S_) @ Dm) / (Ac ** 2).sum(1).mean()
def hizala(m):
    m = m.copy(); m.points = ((m.points - mo) @ Rr) / olc + ma; return m

# ---------------- kırık: gövde ortasından tırtıklı ayrılma ----------------
KZ = 128.0                                                    # kırık yüksekliği (hizalı femur)
sh = fm.points[np.abs(fm.points[:, 2] - KZ) < 3]
KM = np.array([(sh[:, 0].min() + sh[:, 0].max()) / 2, (sh[:, 1].min() + sh[:, 1].max()) / 2, KZ])   # kırık merkezi (kesitin ortası)
KR = float(max(sh[:, 0].max() - sh[:, 0].min(), sh[:, 1].max() - sh[:, 1].min()) / 2)               # gövde yarıçapı
p = fm.points
fm["s"] = p[:, 2] - KZ - (4.0 * np.sin(p[:, 0] * 0.55) + 3.0 * np.cos(p[:, 1] * 0.7) + 2.0 * np.sin((p[:, 0] + p[:, 1]) * 1.3))
UST = fm.clip_scalar(scalars="s", value=0.0, invert=False).extract_surface(algorithm="dataset_surface").compute_normals(auto_orient_normals=True)
ALT = fm.clip_scalar(scalars="s", value=0.0, invert=True).extract_surface(algorithm="dataset_surface").compute_normals(auto_orient_normals=True)
FEMUR_TAM = fm.compute_normals(auto_orient_normals=True)

# ---------------- gövde + iskelet (hizalı çerçeve, kameraya dönük) ----------------
def yukle(ad, uret):
    yol = os.path.join(B, ad)
    if os.path.exists(yol): return pv.read(yol)
    m = uret(); m.save(yol); return m
DERI = yukle("_k_deri.vtp", lambda: hizala(pv.read(os.path.join(B, "_deri_temiz.vtp"))).compute_normals())
ISK = yukle("_k_iskelet.vtp", lambda: hizala(pv.read(os.path.join(B, "_iskelet.vtp"))).compute_normals())
_ileri = np.array([0, -1.0, 0]) @ Rr; _ileri /= np.linalg.norm(_ileri[:2])
TETA0 = math.degrees(math.atan2(-1, 0) - math.atan2(_ileri[1], _ileri[0]))
GB = DERI.bounds
C = np.array([(GB[0] + GB[1]) / 2, (GB[2] + GB[3]) / 2, 0.0])
DERI = DERI.rotate_z(TETA0, point=tuple(C), inplace=False); ISK = ISK.rotate_z(TETA0, point=tuple(C), inplace=False)
GB = DERI.bounds; ZEMIN = GB[4]
DISARI = np.array([0.0, -700.0, 10.0])

# ---------------- duvardaki makaleler (soluk) ----------------
def sar(d, s, f, en):
    out, su = [], ""
    for k in s.split():
        dn = (su + " " + k).strip()
        if d.textlength(dn, font=f) <= en or not su: su = dn
        else: out.append(su); su = k
    return out + [su]
def makale(dergi, baslik, yazar, pmid, tohum):
    im = Image.new("RGB", (1200, 1600), KAGIT); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1200, 120], fill=BORDO)
    d.text((70, 44), dergi.upper(), font=sans(28, 600), fill=BORDO_Y)
    d.text((1130 - d.textlength(pmid, font=sans(28, 600)), 44), pmid, font=sans(28, 600), fill=BORDO_Y)
    y = 200
    for s in sar(d, baslik, serif(76), 1060): d.text((70, y), s, font=serif(76), fill=MUREKKEP); y += 92
    d.text((70, y + 20), yazar, font=serif(42, it=True), fill=SOLUK)
    rr = np.random.default_rng(tohum); y += 140
    while y < 1520: d.rounded_rectangle([70, y, 70 + int(rr.uniform(700, 1060)), y + 16], 8, fill=CIZGI); y += 42
    return np.array(im)
SAYFALAR = [makale("Injury · 2011", "The biology of fracture healing", "Marsell R, Einhorn TA.", "PMID 21489527", 1),
            makale("Nat Rev Rheumatol · 2015", "Fracture healing: mechanisms and interventions", "Einhorn TA, Gerstenfeld LC.", "PMID 25266456", 2)]

# ---------------- sahne ----------------
pl = pv.Plotter(off_screen=True, window_size=(int(W * SS), int(H * SS)))
pl.set_background("#070a10")
pl.enable_depth_peeling(10)
def tex(arr):
    t = pv.Texture(arr); t.interpolate = True; t.mipmap = True; return t
pl.add_mesh(pv.Disc(center=(C[0], C[1], ZEMIN), inner=0, outer=2400, c_res=80), color="#10141c", ambient=0.2, diffuse=0.7, specular=0.2)
DUVAR_Y = GB[3] + 600
pl.add_mesh(pv.Plane(center=(0, DUVAR_Y, ZEMIN + 1200), direction=(0, -1, 0), i_size=6000, j_size=2600), color="#111a28", ambient=0.12, diffuse=0.7)
CERCEVE = []
for i, (sx, sayfa) in enumerate(((-430, SAYFALAR[0]), (430, SAYFALAR[1]))):
    z0 = ZEMIN + 900; w, h = 300, 400
    q = pv.PolyData(np.array([(sx - w / 2, DUVAR_Y - 6, z0), (sx + w / 2, DUVAR_Y - 6, z0), (sx + w / 2, DUVAR_Y - 6, z0 + h), (sx - w / 2, DUVAR_Y - 6, z0 + h)], float), faces=[4, 0, 1, 2, 3])
    q.active_texture_coordinates = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], np.float32)
    pl.add_mesh(pv.Box(bounds=(sx - w / 2 - 14, sx + w / 2 + 14, DUVAR_Y - 5, DUVAR_Y, z0 - 14, z0 + h + 14)), color="#24170f", ambient=0.15)
    CERCEVE.append(pl.add_mesh(q, texture=tex(sayfa), ambient=0.07, diffuse=0.3))
A_ISK = pl.add_mesh(ISK, color="#e7dcc6", ambient=0.18, diffuse=0.8, specular=0.25, specular_power=20, smooth_shading=True)
A_DERI = pl.add_mesh(DERI, color="#a9c8e8", opacity=0.14, ambient=0.3, diffuse=0.55, specular=0.7, specular_power=35, smooth_shading=True)
KEMIK = dict(color="#f0e2c4", ambient=0.3, diffuse=0.85, specular=0.35, specular_power=25, smooth_shading=True)
A_TAM = pl.add_mesh(FEMUR_TAM, **KEMIK)
A_UST = pl.add_mesh(UST, **KEMIK); A_ALT = pl.add_mesh(ALT, **KEMIK)
for a in (A_UST, A_ALT):
    a.backface_prop = pv.Property(color="#6e1a1c", ambient=0.4, diffuse=0.6)      # kırık ucundaki ilik
for a in (A_TAM, A_UST, A_ALT): a.SetOrigin(*C)
pl.remove_all_lights()
pl.add_light(pv.Light(position=(-800, -1400, ZEMIN + 2000), focal_point=(0, -300, ZEMIN + 700), color="#ffe2b8", intensity=1.0,
                      positional=True, cone_angle=40, exponent=3, attenuation_values=(1, 0, 0)))
pl.add_light(pv.Light(position=(1000, DUVAR_Y - 200, ZEMIN + 1500), focal_point=(0, 0, ZEMIN + 800), color="#8fb2ff", intensity=0.6))
pl.add_light(pv.Light(position=(500, -1600, 300), focal_point=(0, -500, 150), color="#fff1e2", intensity=0.35))

# ---------------- zaman çizelgesi ----------------
CIKIS = (2.8, 3.6)
KIRILMA = 4.6
EVRE = [(6.0, 11.0), (11.0, 16.0), (16.0, 21.0), (21.0, 26.0)]     # pıhtı, yumuşak kallus, sert kallus, yeniden şekillenme
def femur_poz(t):
    u = (t - CIKIS[0]) / (CIKIS[1] - CIKIS[0])
    if u <= 0: return TETA0, np.zeros(3)
    u = min(1.0, u); k = 1 - (1 - u) ** 3
    return lerp(TETA0, 0, k), DISARI * k + np.array([0, 0, math.sin(u * math.pi) * 70])
def kirik_acilma(t):
    """Parçaların ayrılması: kırılınca açılır, sert kallusla kapanır."""
    if t < KIRILMA: return 0.0
    ac = 1 - (1 - min(1, (t - KIRILMA) / 0.25)) ** 2
    kapan = ar(t, 15.0, 19.0)
    return ac * (1 - kapan)

def kamera(t):
    D = DISARI
    if t < 2.8:
        u = ar(t, 0, 2.8)
        return np.array([lerp(500, 160, u), lerp(-3100, -1650, u), lerp(ZEMIN + 1300, 300, u)]), np.array([lerp(0, -40, u), 0, lerp(ZEMIN + 850, 160, u)])
    if t < 4.2:
        u = ar(t, 2.8, 4.0)
        return np.array([lerp(160, -40, u), lerp(-1650, D[1] - 640, u), lerp(300, 260 + D[2], u)]), np.array([lerp(-40, 0, u), lerp(0, D[1], u), lerp(160, 150 + D[2], u)])
    if t < 6.0:   # kırılma: hafif yaklaşma
        u = ar(t, 4.2, 6.0); r = lerp(640, 540, u)
        return D + np.array([lerp(-40, 30, u), -r, lerp(260, 200, u)]), D + np.array([0, 0, lerp(150, KZ, u)])
    # iyileşme: kırık bölgesi etrafında yavaş yörünge, evre başlarında küçük itme
    g = math.radians(lerp(5, 40, ar(t, 6.0, 26.0)))
    itme = sum(max(0, 1 - abs(t - (a + 0.6)) / 0.8) for a, _ in EVRE) * 25
    r = lerp(540, 480, ar(t, 6, 10)) - itme
    if t > 26.0: r = lerp(480, 680, ar(t, 26.0, 28.0))
    return D + np.array([math.sin(g) * r, -math.cos(g) * r, 180 - 30 * ar(t, 6, 26)]), D + np.array([0, 0, KZ + (30 if t > 26 else 0) * ar(t, 26, 28)])
def _el(t, g):
    return np.array([math.sin(t * 1.3) + 0.5 * math.sin(t * 2.9 + 1), math.sin(t * 1.1 + 2) + 0.4 * math.sin(t * 3.7), 0.6 * math.sin(t * 1.7 + 4)]) * g

# kallus ve pıhtı geometrisi (kırık merkezinde)
def _gurultulu_elipsoid(rx, ry, rz, tohum, guc):
    e = pv.ParametricEllipsoid(rx, ry, rz, u_res=60, v_res=40, w_res=40).clean().triangulate()
    r = np.random.default_rng(tohum); p = e.points
    n = (np.sin(p[:, 0] * 0.35 + r.uniform(0, 6)) + np.sin(p[:, 1] * 0.41 + r.uniform(0, 6)) + np.sin(p[:, 2] * 0.23 + r.uniform(0, 6))) / 3
    n2 = np.sin(p[:, 0] * 1.3 + p[:, 2] * 0.9) * np.sin(p[:, 1] * 1.1)
    nr = p / (np.linalg.norm(p, axis=1)[:, None] + 1e-9)
    e.points = p + nr * (n * guc + n2 * guc * 0.4)[:, None]
    return e.compute_normals(auto_orient_normals=True)
PIHTI = _gurultulu_elipsoid(KR * 2.1, KR * 2.1, KR * 2.8, 1, 2.6)
YUMUSAK = _gurultulu_elipsoid(KR * 1.85, KR * 1.85, KR * 3.8, 2, 0.9)
SERT = _gurultulu_elipsoid(KR * 1.75, KR * 1.75, KR * 3.6, 3, 1.8)

def kallus(t, D):
    cik = []
    m = KM + D
    def koy(mesh, olcek, ad, **kw):
        if olcek <= 0.02: pl.remove_actor(ad); return
        mm_ = mesh.scale(olcek, inplace=False).translate(m, inplace=False)
        pl.add_mesh(mm_, name=ad, **kw)
    a0, b0 = EVRE[0]
    p_ol = ar(t, a0, a0 + 1.5) * (1 - ar(t, EVRE[1][0], EVRE[1][0] + 2.5)) * (1 + 0.03 * math.sin(t * 6))
    koy(PIHTI, p_ol, "pihti", color="#7d1519", opacity=0.72, ambient=0.25, diffuse=0.7, specular=0.6, specular_power=40, smooth_shading=True)
    y_ol = ar(t, EVRE[1][0], EVRE[1][0] + 2.5) * (1 - ar(t, EVRE[2][0], EVRE[2][0] + 2.0))
    koy(YUMUSAK, max(0.0, y_ol), "yumusak", color="#cfe2ea", opacity=0.85, ambient=0.45, diffuse=0.7, specular=0.5, specular_power=30, smooth_shading=True)
    # sert kallus: kemik rengine yakın; yeniden şekillenmede kemik yüzeyine kadar küçülür ve kaybolur
    s_ol = ar(t, EVRE[2][0], EVRE[2][0] + 2.0) * lerp(1.0, 0.56, ar(t, EVRE[3][0] + 0.5, EVRE[3][1] - 1.0))
    if t >= EVRE[3][1] - 0.9: s_ol = 0
    koy(SERT, s_ol, "sert", color="#f1e2c2", ambient=0.5, diffuse=0.85, specular=0.3, specular_power=22, smooth_shading=True)

# kırılma kırıntıları
KR_RNG = np.random.default_rng(5); KIRINTI = KR_RNG.normal(0, 1, (26, 3)); KIRINTI_H = KR_RNG.uniform(0.6, 1.6, 26)
def kirinti(t, D):
    if not (KIRILMA <= t < KIRILMA + 1.2): pl.remove_actor("kirinti"); return
    u = t - KIRILMA
    p = KM + D + KIRINTI * np.array([1, 1, 0.5]) * 40 * KIRINTI_H[:, None] * u + np.array([0, 0, -160 * u * u])
    pl.add_mesh(pv.PolyData(p).glyph(geom=pv.Sphere(radius=1.6, theta_resolution=6, phi_resolution=5), scale=False, orient=False),
                name="kirinti", color="#efe3c8", ambient=0.4)

def ekrana(q):
    r = pl.renderer; r.SetWorldPoint(q[0], q[1], q[2], 1.0); r.WorldToDisplay()
    x, y, _ = r.GetDisplayPoint(); return x / SS, H - y / SS

def kare(fr):
    t = fr / FPS
    aci, poz = femur_poz(t)
    kirik = t >= KIRILMA
    A_TAM.SetVisibility(not kirik); A_UST.SetVisibility(kirik); A_ALT.SetVisibility(kirik)
    ac = kirik_acilma(t)
    for a in (A_TAM, A_UST, A_ALT): a.SetOrientation(0, 0, aci)
    A_TAM.SetPosition(*poz)
    # üst parça yukarı ve hafif yana kayar, açılır; alt parça biraz aşağı
    A_UST.SetOrigin(*(KM)); A_UST.SetPosition(*(poz + np.array([9 * ac, 0, 20 * ac]))); A_UST.SetOrientation(0, 9 * ac, aci)
    A_ALT.SetOrigin(*(KM)); A_ALT.SetPosition(*(poz + np.array([-5 * ac, 0, -8 * ac]))); A_ALT.SetOrientation(0, -3 * ac, aci)
    # beden: çıkıştan sonra söner
    sonuk = ar(t, 3.4, 5.0)
    A_DERI.prop.opacity = lerp(0.14, 0.07, sonuk); A_ISK.prop.diffuse = lerp(0.8, 0.38, sonuk); A_ISK.prop.ambient = lerp(0.18, 0.07, sonuk)
    for i, (a, b) in enumerate(((0.3, 15.5), (15.5, 30.0))):
        parla = min(1, max(0, (t - a) * 2), max(0, (b - t) * 2)) if a <= t < b else 0
        CERCEVE[i].prop.diffuse = 0.3 + 0.38 * parla; CERCEVE[i].prop.ambient = 0.07 + 0.1 * parla
    kallus(t, DISARI if t >= CIKIS[1] else poz); kirinti(t, DISARI)
    kp, ko = kamera(t); kp = kp + _el(t, 1.8); ko = ko + _el(t + 7, 0.6)
    sars = np.zeros(3)
    if KIRILMA <= t < KIRILMA + 0.45: sars = np.array([6, -4, 5]) * (1 if fr % 2 else -1) * (1 - (t - KIRILMA) / 0.45)
    pl.camera_position = [tuple(kp + sars), tuple(ko + sars), (0, 0, 1)]; pl.camera.view_angle = 38
    pl.renderer.ResetCameraClippingRange(); pl.render()
    ham = pl.screenshot(return_img=True)
    img = Image.fromarray(odak(ham, pl.get_image_depth(fill_value=None), np.linalg.norm(ko - kp)))
    img = ton(img.resize((W, H), Image.LANCZOS), fr)
    if KIRILMA <= t < KIRILMA + 0.1: img = Image.blend(img, Image.new("RGB", img.size, (255, 250, 240)), 0.35 * (1 - (t - KIRILMA) / 0.1))
    return yazi_katmani(img.convert("RGBA"), t)

def odak(rgb, derinlik, f):
    d = np.abs(np.nan_to_num(derinlik, nan=1e5))
    if d.shape != rgb.shape[:2]: d = np.array(Image.fromarray(d.astype(np.float32)).resize((rgb.shape[1], rgb.shape[0])))
    fark = np.clip((d - f) / (f * 0.8), 0, 1) ** 1.1 + np.clip((f - d) / (f * 0.5), 0, 1) * 0.6
    im = Image.fromarray(rgb)
    b1 = np.asarray(im.filter(ImageFilter.GaussianBlur(5 * SS))).astype(np.float32)
    b2 = np.asarray(im.filter(ImageFilter.GaussianBlur(13 * SS))).astype(np.float32)
    a = np.clip(fark, 0, 1)[..., None]; o = rgb.astype(np.float32)
    out = np.where(a < 0.5, o * (1 - a * 2) + b1 * (a * 2), b1 * (1 - (a - 0.5) * 2) + b2 * ((a - 0.5) * 2))
    return np.clip(out, 0, 255).astype(np.uint8)
_X = np.linspace(-1, 1, W)[None, :]; _Y = np.linspace(-1, 1, H)[:, None]
VINYET = (1 - 0.4 * np.clip((_X ** 2 * 0.9 + _Y ** 2 * 0.55) - 0.15, 0, 1))[..., None]
def ton(img, fr):
    a = np.asarray(img).astype(np.float32) / 255.0
    a = (a * VINYET) ** 0.95; a[..., 0] *= 1.015; a[..., 2] *= 0.99
    a = a + np.random.default_rng(fr).normal(0, 0.007, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))

# ---------------- yazı: sitenin editoryal düzeni, IBM Plex ----------------
KREM = (243, 232, 210); GRI = (190, 196, 210)
EVRE_RENK = [(214, 92, 92), (160, 200, 220), (232, 208, 160), (150, 210, 170)]
def golgeli(k, xy, s, f, renk, alfa):
    g = Image.new("RGBA", k.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text((xy[0] + 2, xy[1] + 3), s, font=f, fill=(0, 0, 0, int(alfa * 0.75)))
    k.alpha_composite(g.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(k).text(xy, s, font=f, fill=tuple(renk[:3]) + (alfa,))
def blok(k, t, a, b, ust, baslik, alt=None, renk=(214, 92, 92), y=210):
    """Kicker (harf aralıklı, ince çizgi) + serif başlık + sans alt satır. Sola yaslı, sitedeki gibi."""
    fi = (t - a) * FPS; alfa = int(255 * min(1, fi / 7, (b - t) * FPS / 6)); kay = (1 - min(1, fi / 9)) * 14
    x = 84; d = ImageDraw.Draw(k)
    ust_s = "  ".join(ust.upper())
    golgeli(k, (x, y + kay), ust_s, sans(30, 600), renk, alfa)
    d.line([(x, y + 44 + kay), (x + 64, y + 44 + kay)], fill=tuple(renk) + (alfa,), width=3)
    yy = y + 66 + kay
    for satir in sar(d, baslik, serif(84), W - 2 * x):
        golgeli(k, (x, yy), satir, serif(84), KREM, alfa); yy += 100
    if alt:
        for satir in sar(d, alt, sans(40, 500), W - 2 * x):
            golgeli(k, (x, yy + 10), satir, sans(40, 500), GRI, alfa); yy += 54
def rozet(k, s, alfa):
    d = ImageDraw.Draw(k); f = sans(26, 600); s = "  ".join(s.upper()).replace("     ", "   ")
    w = d.textlength(s, font=f) + 48; x = (W - w) / 2; y = 1600; h = 58
    d.rounded_rectangle([x, y, x + w, y + h], 29, fill=(8, 12, 20, int(alfa * 0.8)))
    for xx in range(int(x + 22), int(x + w - 22), 16):
        d.line([(xx, y), (xx + 8, y)], fill=(232, 200, 200, alfa), width=2); d.line([(xx, y + h), (xx + 8, y + h)], fill=(232, 200, 200, alfa), width=2)
    d.text((x + 24, y + 14), s, font=f, fill=(232, 210, 210, alfa))
def sayac(k, t, ust, deger, renk):
    alfa = 235
    golgeli(k, (84, 1440), "  ".join(ust.upper()), sans(24, 600), GRI, alfa)
    golgeli(k, (84, 1474), deger, serif(76), renk, alfa)

def yazi_katmani(img, t):
    k = Image.new("RGBA", img.size, (0, 0, 0, 0))
    if 0.3 <= t < 4.5: blok(k, t, 0.3, 4.5, "2 papers · fracture healing", "What happens when a bone breaks?", None, (232, 160, 150))
    if 0.8 <= t < 4.5: rozet(k, "Paper 1 · Injury 2011", int(255 * min(1, (t - 0.8) * 3, (4.5 - t) * 3)))
    if 4.6 <= t < 6.0: blok(k, t, 4.6, 6.0, "0 seconds", "Snap. Repair starts right away.", None, (232, 160, 150))
    if 6.0 <= t < 11.0:
        blok(k, t, 6.0, 11.0, "stage 1 · blood clot", "A clot fills the gap. Inflammation calls in repair cells.", "Peaks in the first 24 hours, done by about day 7.", EVRE_RENK[0])
        sayac(k, t, "time", ("%d h" % int(lerp(0, 24, ar(t, 6.5, 8.5)))) if t < 8.8 else "day %d" % int(lerp(2, 7, ar(t, 8.8, 10.5))), EVRE_RENK[0])
    if 11.0 <= t < 16.0:
        blok(k, t, 11.0, 16.0, "stage 2 · soft callus", "Cartilage bridges the break.", "Peaks around day 7–9 in animal studies.", EVRE_RENK[1])
        sayac(k, t, "time", "day %d" % int(lerp(7, 9, ar(t, 11.5, 14.5))), EVRE_RENK[1])
    if 16.0 <= t < 21.0:
        blok(k, t, 16.0, 21.0, "stage 3 · hard callus", "Blood vessels grow in. The cartilage turns to bone.", None, EVRE_RENK[2])
        sayac(k, t, "time", "weeks", EVRE_RENK[2])
    if 15.5 <= t < 17.0: rozet(k, "Paper 2 · Nat Rev Rheumatol 2015", int(255 * min(1, (t - 15.5) * 3, (17.0 - t) * 3)))
    if 21.0 <= t < 26.0:
        blok(k, t, 21.0, 26.0, "stage 4 · remodeling", "The extra bone is carved away.", "Starts around week 3–4. Can take years to finish.", EVRE_RENK[3])
        sayac(k, t, "time", "months → years", EVRE_RENK[3])
    if 26.0 <= t < 28.4: blok(k, t, 26.0, 28.4, "but", "About 1 in 10 fractures don't heal normally.", "Einhorn & Gerstenfeld, 2015", (232, 160, 150))
    if t >= 28.2:
        u = ar(t, 28.2, 28.8); y0 = int(lerp(H, 0, u))
        kart = Image.new("RGBA", (W, H), (235, 235, 235, 255)); kd = ImageDraw.Draw(kart)
        kd.rectangle([0, 0, W, 14], fill=BORDO)
        def ks(s, f, y, renk): kd.text(((W - kd.textlength(s, font=f)) / 2, y), s, font=f, fill=renk)
        ks("  ".join("A BROKEN BONE"), sans(28, 600), 600, SOLUK)
        ks("rebuilds itself.", serif(96), 650, MUREKKEP)
        kd.line([(W / 2 - 140, 820), (W / 2 + 140, 820)], fill=CIZGI, width=3)
        ks("Makalelerle Gerçek Bilim", serif(64), 880, BORDO)
        ks("science, made with papers", serif(40, it=True), 966, SOLUK)
        ks("2 papers · sources in caption", sans(30, 500), 1080, SOLUK)
        ks(IMZA, sans(40, 600), 1250, MUREKKEP)
        k.alpha_composite(kart, (0, y0))
    return Image.alpha_composite(img, k).convert("RGB")

# ---------------- ses ----------------
SR = 44100
def nota(m): return 440.0 * 2 ** ((m - 69) / 12)
def ekle(out, bas, s):
    i0 = int(bas * SR); j = min(len(out), i0 + len(s)); out[i0:j] += s[:j - i0]
def piyano(m, vol=0.2, sure=1.8):
    n = int(sure * SR); t = np.arange(n) / SR; f = nota(m)
    return sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (2.0 + h * 1.2)) / h for h in (1, 2, 3, 4)) * np.minimum(1, t * 400) * vol
def vuus(sure, vol, yukari=True):
    n = int(sure * SR); g = np.random.RandomState(8).uniform(-1, 1, n); y = np.empty(n); s = 0.0
    a = np.linspace(0.02, 0.45, n) if yukari else np.linspace(0.45, 0.02, n)
    for i in range(n): s += a[i] * (g[i] - s); y[i] = s
    return y * np.sin(np.linspace(0, np.pi, n)) ** 2 * vol * 3
def bum(vol, sure, f0):
    n = int(sure * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (f0 - 18 * t) * t) * np.exp(-t * 4) + np.random.RandomState(4).uniform(-1, 1, n) * np.exp(-t * 45) * 0.3) * vol
def catirti(vol=0.9):
    n = int(0.35 * SR); t = np.arange(n) / SR; r = np.random.RandomState(12)
    s = r.uniform(-1, 1, n) * np.exp(-t * 28)
    for k in range(7):
        i0 = int(r.uniform(0, 0.05) * SR); m = int(0.012 * SR); s[i0:i0 + m] += r.uniform(-1, 1, m) * 1.5
    return s * vol
def kalp(vol=0.25):
    n = int(0.5 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 52 * t) * np.exp(-t * 18) + 0.7 * np.sin(2 * np.pi * 48 * np.clip(t - 0.18, 0, None)) * np.exp(-np.clip(t - 0.18, 0, None) * 18) * (t > 0.18)) * vol
def ses_yap(yol):
    out = np.zeros(int(SURE * SR))
    akor = [(0, [57, 64, 69, 72]), (6, [53, 60, 65, 69]), (11, [55, 62, 67, 71]), (16, [60, 64, 67, 72]), (21, [57, 64, 69, 76]), (26, [53, 60, 65, 69]), (28.2, [60, 64, 67, 72, 76])]
    for i, (a, nt) in enumerate(akor):
        son = akor[i + 1][0] if i + 1 < len(akor) else SURE
        k, tt = 0, a
        while tt < son - 0.1:
            if not (KIRILMA - 0.2 <= tt < KIRILMA + 1.0):
                ekle(out, tt, piyano(nt[k % len(nt)] + (12 if k % 8 == 7 else 0), 0.09)); k += 1
            tt += 0.3
        ekle(out, a, piyano(nt[0] - 24, 0.16, 3.2))
    ekle(out, CIKIS[0] - 0.3, vuus(0.9, 0.4)); ekle(out, CIKIS[0] + 0.5, bum(0.4, 0.6, 70))
    ekle(out, KIRILMA, catirti(1.0)); ekle(out, KIRILMA + 0.02, bum(0.8, 0.9, 50))
    for k in range(8): ekle(out, 6.2 + k * 0.6, kalp(0.22))
    for a, _ in EVRE: ekle(out, a, piyano(76, 0.12, 1.4)); ekle(out, a + 0.12, piyano(81, 0.1, 1.4))
    ekle(out, 26.0, piyano(52, 0.18, 2.0))
    out /= np.max(np.abs(out)) / 0.9
    with wave.open(yol, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if "--kare" in sys.argv:
        for s in (5.2, 8.0, 13.0, 18.0, 23.5, 25.6):
            kare(int(s * FPS)).save(os.path.join(B, "_k%04.1f.png" % s))
        sys.exit()
    wav = os.path.join(B, "_ses_kirik.wav"); ses_yap(wav)
    p = subprocess.Popen([FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow", "-b:v", "16M",
                          "-maxrate", "20M", "-bufsize", "32M", "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                          "-shortest", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for fr in range(N):
        p.stdin.write(kare(fr).tobytes())
        if fr % 150 == 0: print("kare", fr, flush=True)
    p.stdin.close(); err = p.stderr.read().decode()[-400:]
    print("ffmpeg:", p.wait(), "" if p.returncode == 0 else err)
