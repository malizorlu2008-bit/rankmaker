"""BONE CITY — kemiğin içi bir şantiye. 3D diorama, sitenin paletinden renkler.

Metafor (basitleştirilmiş ama doğru yönde):
  kalsiyum = tuğla (yapı malzemesi) · osteoblast = yeşil inşaatçı · osteoklast = bordo yıkımcı
  osteosit = kiremit renkli sensör (mekanik yükü algılar, inşa sinyali yollar) · yük = halter
Rakamlar kemik gönderisinden: 11 RCT / 43.869 kadın (hap tek başına anlamlı artış yok),
13 çalışma (+egzersiz anlamlı artış, kadınlar), bırakınca kazanç geriler.
Kullanım: python kemiksehri.py <ffmpeg> <çıktı.mp4> [--kare]
"""
import math, os, subprocess, sys, wave
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont
IMZA = open(os.path.expanduser("~/.reels_imza")).read().strip() if os.path.exists(os.path.expanduser("~/.reels_imza")) else ""  # kanal imzasi depoda tutulmaz

FF, OUT = sys.argv[1], sys.argv[2]
BURASI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, SURE = 1080, 1920, 30, 26.0
N = int(SURE * FPS)
FONT = os.path.expanduser("~/.reels_fontlar/Mulish.ttf")
SERIF = os.path.expanduser("~/.reels_fontlar/Cormorant.ttf")

# ---- site paleti (build.py RENKLER) + okunurluk için açık tonları ----
YESIL, YESIL_A = "#254636", "#4cb37f"
BORDO, BORDO_A = "#7C2A2C", "#cf4d4a"
KIREMIT, KIREMIT_A = "#8C4526", "#e0773f"
KAVURMA = "#7E4A28"
ZEYTIN_A = "#a7b87a"
LACIVERT, LACIVERT_K = "#20395C", "#101F33"
ERIK = "#4A3059"
GECE = "#3A3A3A"
KREM, KREM_A = "#F3E8D0", "#FFF7E4"

def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def ar(t, a, b): return ease((t - a) / (b - a))
def hex2rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def font(boy, ag=900):
    f = ImageFont.truetype(FONT, boy)
    try: f.set_variation_by_axes([ag])
    except Exception: pass
    return f

rng = np.random.default_rng(21)

# ---------------- şehir iskeleti: trabekül kirişleri ----------------
DUGUM = []
for z in (18, 70, 122, 168):
    for _ in range(9 if z < 160 else 7):
        a = rng.uniform(0, 2 * np.pi); r = 160 * math.sqrt(rng.uniform(0.04, 1))
        if r < 55: r = 55 + rng.uniform(0, 30)          # merkez meydan boş (tuğla yığını)
        DUGUM.append((r * math.cos(a), r * math.sin(a), z + rng.uniform(-10, 10)))
DUGUM = np.array(DUGUM)
KENAR = []
for i in range(len(DUGUM)):
    d = np.linalg.norm(DUGUM - DUGUM[i], axis=1)
    for j in np.argsort(d)[1:4]:
        if i < j and d[j] < 120: KENAR.append((i, j))
    if DUGUM[i][2] < 40: KENAR.append((i, -1))           # yere bağlı ayak
KENAR = list(dict.fromkeys(KENAR))
ESIK = rng.uniform(0.0, 0.62, len(KENAR))                 # yüksek eşikli kirişler sonradan doğar
SENSOR_KENAR = rng.choice(len(KENAR), 7, replace=False)

def kiris_ucu(i, j):
    a = DUGUM[i]
    b = DUGUM[j] if j >= 0 else np.array([a[0] * 1.05, a[1] * 1.05, 0.0])
    return a, b

_kiris_ob = {}
def kirisler(d):
    k = round(d, 2)
    if k not in _kiris_ob:
        parca = []
        for n, (i, j) in enumerate(KENAR):
            g = max(0.0, min(1.0, (k - ESIK[n]) / 0.22))
            if g <= 0: continue
            a, b = kiris_ucu(i, j); v = b - a; L = np.linalg.norm(v)
            r = (2.2 + 8.5 * k) * g
            parca.append(pv.Cylinder(center=(a + b) / 2, direction=v, radius=r, height=L, resolution=18))
            for p in (a, b): parca.append(pv.Sphere(radius=r * 1.25, center=p, theta_resolution=14, phi_resolution=10))
        _kiris_ob[k] = parca[0].append_polydata(*parca[1:]).compute_normals() if parca else pv.PolyData()
    return _kiris_ob[k]

ZEMIN = pv.Cylinder(center=(0, 0, -8), direction=(0, 0, 1), radius=235, height=16, resolution=90)
HALKA = pv.Disc(inner=205, outer=232, c_res=90, r_res=1).extrude((0, 0, 58), capping=True).triangulate().compute_normals()

# tuğla yığını yerleri
YIGIN = []
for kat in range(4):
    for a in range(8 - kat * 2):
        ang = a / max(1, 8 - kat * 2) * 2 * np.pi + kat * 0.4
        YIGIN.append((math.cos(ang) * (22 - kat * 5), math.sin(ang) * (22 - kat * 5), 6 + kat * 11))
YAGMUR_T = np.sort(rng.uniform(3.0, 5.4, len(YIGIN)))

# karakterler
INSAATCI = 8; YIKIMCI = 3
I_HEDEF = [((DUGUM[i] + kiris_ucu(i, j)[1]) / 2) for (i, j) in [KENAR[k] for k in rng.choice(len(KENAR), INSAATCI, replace=False)]]
I_UYKU = [(math.cos(a) * 62, math.sin(a) * 62, 0) for a in np.linspace(0, 2 * np.pi, INSAATCI, endpoint=False)]
I_FAZ = rng.uniform(0, 1, INSAATCI)

def yogunluk(t):
    if t < 8.5: return 0.44 + 0.01 * ar(t, 3, 8.5)
    if t < 11.0: return 0.45
    if t < 18.0: return lerp(0.45, 0.86, (t - 11.0) / 7.0)
    if t < 22.0: return lerp(0.86, 0.66, ar(t, 18.6, 22.0))
    return lerp(0.66, 0.70, ar(t, 22.3, 23.5))

TEKRAR = [9.2] + [11.0 + k * 0.875 for k in range(8)] + [22.3]
def halter_z(t):
    """Halter yüksekliği ve çarpma şiddeti."""
    ust, alt = 560.0, 226.0
    if t < 8.5 or (18.6 <= t < 21.6) or t >= 23.4: return ust, 0
    if 8.5 <= t < 9.2: u = (t - 8.5) / 0.7; return lerp(ust, alt, u * u), 0
    if 18.0 <= t < 18.6: return lerp(alt, ust, ar(t, 18.0, 18.6)), 0
    if 21.6 <= t < 22.3: u = (t - 21.6) / 0.7; return lerp(ust, alt, u * u), 0
    if 22.3 <= t < 23.4: return lerp(alt, ust, ar(t, 22.9, 23.4)) if t > 22.9 else alt, max(0, 1 - (t - 22.3) / 0.25)
    # 9.2-18.0 ritmik
    son = max(x for x in TEKRAR if x <= t)
    f = t - son
    vur = max(0, 1 - f / 0.22)
    sonraki = min([x for x in TEKRAR if x > t] + [99])
    if sonraki < 99 and sonraki - t < 0.35:
        u = 1 - (sonraki - t) / 0.35; return lerp(alt + 70, alt, u * u), vur
    if f < 0.4: return lerp(alt, alt + 70, ease(f / 0.4)), vur
    return alt + 70, vur

def ezilme(t):
    _, v = halter_z(t); return 1 - 0.08 * v

def uyku(t): return 3.8 <= t < 10.2
def aktif(t): return 10.2 <= t < 18.4

def blob(merkez, renk_govde, yuz_yon, olc=1.0, ezil=1.0, goz_acik=True, r=13.0):
    c = np.array(merkez, float) + np.array([0, 0, r * ezil])
    govde = pv.Sphere(radius=r, center=(0, 0, 0), theta_resolution=26, phi_resolution=20)
    govde.points[:, 2] *= ezil; govde.points *= olc; govde.translate(c, inplace=True)
    yon = np.array([yuz_yon[0], yuz_yon[1], 0.0]); yon /= (np.linalg.norm(yon) + 1e-9)
    dik = np.array([-yon[1], yon[0], 0])
    beyaz, siyah = [], []
    for s in (-1, 1):
        g = c + (yon * r * 0.82 + dik * s * r * 0.38 + np.array([0, 0, r * 0.25 * ezil])) * olc
        if goz_acik:
            beyaz.append(pv.Sphere(radius=r * 0.3 * olc, center=g, theta_resolution=14, phi_resolution=10))
            siyah.append(pv.Sphere(radius=r * 0.15 * olc, center=g + yon * r * 0.2 * olc, theta_resolution=10, phi_resolution=8))
        else:
            k = pv.Sphere(radius=r * 0.28 * olc, center=g, theta_resolution=12, phi_resolution=8)
            k.points[:, 2] = (k.points[:, 2] - g[2]) * 0.18 + g[2]; siyah.append(k)
    return govde, beyaz, siyah

# ---------------- sahne kurulumu ----------------
pl = pv.Plotter(off_screen=True, window_size=(W, H))
pl.set_background(LACIVERT_K, top=ERIK)
pl.remove_all_lights()
pl.add_light(pv.Light(position=(500, -500, 700), color="#fff4e2", intensity=1.15))
pl.add_light(pv.Light(position=(-600, 200, 300), color="#9db8ff", intensity=0.55))
pl.add_light(pv.Light(position=(0, 700, 200), color=KIREMIT_A, intensity=0.35))
pl.enable_ssao(radius=10)
pl.add_mesh(pv.Disc(center=(0, 0, -17), inner=0, outer=900, c_res=60), color=LACIVERT_K, ambient=0.2, name="taban")

MOTE = rng.uniform([-300, -300, 0], [300, 300, 380], (70, 3)); MOTE_F = rng.uniform(0, 6.28, 70)

def kamera(t):
    az = math.radians(35 + 5.5 * t); el = math.radians(lerp(72, 36, ar(t, 0, 2.6)))
    d = lerp(1900, 960, ar(t, 0, 2.6))
    if 11.0 <= t < 18.0: d = lerp(960, 800, ar(t, 11.0, 12.5))
    if t >= 18.0: d = lerp(800, 960, ar(t, 18.0, 19.0))
    if t >= 23.4: d = lerp(960, 1150, ar(t, 23.4, 26.0))
    odak = np.array([0, 0, 160.0])
    _, v = halter_z(t); sars = np.array([1, -1, 0.6]) * 7 * v * (1 if int(t * 30) % 2 else -1)
    poz = odak + np.array([math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)]) * d
    return poz + sars, odak + sars

def ekrana(p):
    r = pl.renderer; r.SetWorldPoint(p[0], p[1], p[2], 1.0); r.WorldToDisplay()
    x, y, _ = r.GetDisplayPoint(); return x, H - y

def ekle_mesh(ad, parcalar, **kw):
    parcalar = [p for p in parcalar if p is not None and p.n_points]
    if not parcalar: pl.remove_actor(ad); return
    m = parcalar[0].append_polydata(*parcalar[1:]) if len(parcalar) > 1 else parcalar[0]
    pl.add_mesh(m, name=ad, **kw)

def zezil(m, s):
    m = m.copy(); m.points[:, 2] *= s; return m

def kare(fr):
    t = fr / FPS
    poz, odak = kamera(t)
    s = ezilme(t)
    d = yogunluk(t)
    pl.add_mesh(zezil(ZEMIN, 1), name="zemin", color="#8f3236", ambient=0.3, diffuse=0.8, specular=0.1)
    pl.add_mesh(zezil(HALKA, s), name="halka", color=KREM, ambient=0.28, diffuse=0.85, specular=0.25, specular_power=18, smooth_shading=True)
    pl.add_mesh(zezil(kirisler(d), s), name="kiris", color=KREM, ambient=0.28, diffuse=0.85, specular=0.3, specular_power=20, smooth_shading=True)

    # sensörler (osteosit): yükte parlar
    _, vur = halter_z(t)
    parla = vur if t >= 9.2 else 0
    sens = []
    for n in SENSOR_KENAR:
        i, j = KENAR[n]
        if ESIK[n] > d: continue
        a, b = kiris_ucu(i, j); p = (a + b) / 2; p[2] *= s
        sens.append(pv.Sphere(radius=6 + 5 * parla, center=p, theta_resolution=14, phi_resolution=10))
    ekle_mesh("sensor", sens, color=KIREMIT_A, ambient=0.35 + 0.65 * parla, diffuse=0.7, smooth_shading=True)

    # sinyal çizgileri: sensör -> inşaatçılar (9.2-10.4)
    sinyal = []
    if 9.2 <= t < 10.6:
        u = ar(t, 9.2, 10.0)
        for k, n in enumerate(SENSOR_KENAR[:INSAATCI]):
            i, j = KENAR[n]; a, b = kiris_ucu(i, j); p0 = (a + b) / 2
            p1 = np.array(I_UYKU[k % INSAATCI]) + np.array([0, 0, 20])
            yol = np.array([lerp(p0[q], p1[q], np.linspace(0, u, 12)) for q in range(3)]).T
            yol[:, 2] += np.sin(np.linspace(0, np.pi, 12)) * 40 * u
            sinyal.append(pv.Spline(yol, 40).tube(radius=2.2))
    ekle_mesh("sinyal", sinyal, color=KIREMIT_A, ambient=1.0, diffuse=0.0, specular=0.0)

    # tuğlalar: yağmur + yığın
    tug = []
    for k, (p, t0) in enumerate(zip(YIGIN, YAGMUR_T)):
        if t < t0 - 0.6: continue
        z = p[2] if t >= t0 else lerp(420, p[2], ((t - (t0 - 0.6)) / 0.6) ** 2)
        b = pv.Box(bounds=(-7, 7, -4.5, 4.5, -4, 4)).rotate_z(k * 37, inplace=False).translate((p[0], p[1], z * s), inplace=False)
        tug.append(b)
    # inşaatçıların taşıdığı tuğlalar + karakterler
    cam_yon = poz[:2]
    govdeler, beyazlar, siyahlar, uyku_yaz, unlem = [], [], [], [], []
    for k in range(INSAATCI):
        if uyku(t):
            p = np.array(I_UYKU[k]); oturma = 0.72 + 0.04 * math.sin(t * 2 + k)
            g, bz, sy = blob(p, YESIL_A, cam_yon - p[:2], ezil=oturma, goz_acik=False)
            uyku_yaz.append(p + np.array([0, 0, 34]))
        elif aktif(t):
            f = ((t - 10.2) / 1.7 + I_FAZ[k]) % 1.0
            hedef = np.array(I_HEDEF[k]); hedef_z = hedef[2] * s
            git = f < 0.5; u = ease(f / 0.5) if git else ease((f - 0.5) / 0.5)
            a, b = (np.array([0, 0, 0.0]), np.array([hedef[0], hedef[1], hedef_z - 13])) if git else \
                   (np.array([hedef[0], hedef[1], hedef_z - 13]), np.array([0, 0, 0.0]))
            p = a + (b - a) * u; p[2] += math.sin(u * math.pi) * 45 + abs(math.sin(t * 14 + k)) * 4
            yon = (b - a)[:2] if np.linalg.norm((b - a)[:2]) > 1 else cam_yon
            yon = 0.5 * yon / (np.linalg.norm(yon) + 1e-9) + 0.5 * (cam_yon - p[:2]) / (np.linalg.norm(cam_yon - p[:2]) + 1e-9)
            g, bz, sy = blob(p, YESIL_A, yon, ezil=1 + 0.06 * math.sin(t * 20 + k))
            if git: tug.append(pv.Box(bounds=(-7, 7, -4.5, 4.5, -4, 4)).translate(p + np.array([0, 0, 33]), inplace=False))
            if t < 10.9: unlem.append(p + np.array([0, 0, 40]))
        else:
            aci = t * 0.6 + k * 2 * np.pi / INSAATCI
            r = 95 if t < 3.8 else 70
            p = np.array([math.cos(aci) * r, math.sin(aci) * r, abs(math.sin(t * 6 + k)) * 6])
            if t >= 23.4: p[2] = abs(math.sin(t * 9 + k)) * 28        # sevinç zıplaması
            g, bz, sy = blob(p, YESIL_A, cam_yon - p[:2])
        govdeler.append(g); beyazlar += bz; siyahlar += sy
    ekle_mesh("tugla", tug, color=KREM_A, ambient=0.35, diffuse=0.8, specular=0.2)
    ekle_mesh("insaatci", govdeler, color=YESIL_A, ambient=0.25, diffuse=0.85, specular=0.6, specular_power=30, smooth_shading=True)

    # yıkımcılar (osteoklast): 18-22 arası iştahlı
    yk = []
    for k in range(YIKIMCI):
        aci = -t * (0.9 if 18.4 <= t < 22 else 0.35) + k * 2.1
        r = 120 + 20 * math.sin(t + k)
        p = np.array([math.cos(aci) * r, math.sin(aci) * r, 0])
        cig = 1 + (0.12 * abs(math.sin(t * 16 + k)) if 18.4 <= t < 22 else 0)
        g, bz, sy = blob(p, BORDO_A, cam_yon - p[:2], olc=1.15 * cig, r=12)
        yk.append(g); beyazlar += bz; siyahlar += sy
    ekle_mesh("yikimci", yk, color=BORDO_A, ambient=0.25, diffuse=0.85, specular=0.6, specular_power=30, smooth_shading=True)
    ekle_mesh("gozb", beyazlar, color="#ffffff", ambient=0.4, smooth_shading=True)
    ekle_mesh("gozs", siyahlar, color="#111111", smooth_shading=True)

    # halter
    hz, _ = halter_z(t)
    if hz < 550:
        az = math.atan2(poz[0], -poz[1]); ex = np.array([math.cos(az), math.sin(az), 0.0])
        bar = pv.Cylinder(center=(0, 0, hz), direction=ex, radius=7, height=330, resolution=24)
        tab = [pv.Cylinder(center=ex * x + np.array([0, 0, hz]), direction=ex, radius=50, height=24, resolution=48) for x in (-128, 128)]
        tab += [pv.Cylinder(center=ex * x + np.array([0, 0, hz]), direction=ex, radius=38, height=14, resolution=48) for x in (-106, 106)]
        pl.add_mesh(bar, name="bar", color="#4a4a4a", ambient=0.3, diffuse=0.7, specular=0.9, specular_power=40)
        ekle_mesh("tabak", tab, color=KIREMIT_A, ambient=0.3, diffuse=0.85, specular=0.5, specular_power=25, smooth_shading=True)
    else:
        pl.remove_actor("bar"); pl.remove_actor("tabak")

    # şok dalgası
    if vur > 0 and t >= 9.2:
        son = max(x for x in TEKRAR if x <= t); R = 60 + (t - son) * 900
        pl.add_mesh(pv.ParametricTorus(ringradius=R, crosssectionradius=3), name="sok", color=KIREMIT_A,
                    ambient=1, diffuse=0, opacity=float(vur))
    else:
        pl.remove_actor("sok")

    # uçuşan zerreler
    mp = MOTE.copy(); mp[:, 2] += np.sin(t * 0.8 + MOTE_F) * 12; mp[:, 0] += np.cos(t * 0.5 + MOTE_F) * 8
    pl.add_mesh(pv.PolyData(mp).glyph(geom=pv.Sphere(radius=1.8, theta_resolution=8, phi_resolution=6), scale=False, orient=False),
                name="zerre", color=ZEYTIN_A, ambient=0.9, diffuse=0.2, opacity=0.8)

    pl.camera_position = [tuple(poz), tuple(odak), (0, 0, 1)]; pl.camera.view_angle = 38
    pl.renderer.ResetCameraClippingRange(); pl.render()
    img = Image.fromarray(pl.screenshot(return_img=True)).convert("RGBA")
    return yazilar(img, t, uyku_yaz, unlem)

# ---------------- yazılar ----------------
BEYAZ = (255, 255, 255); SARI = (255, 214, 92)
def yazi(d, xy, s, boy, renk, ag=900, alfa=255):
    f = font(boy, ag)
    while d.textlength(s, font=f) > W - 110 and boy > 24: boy -= 3; f = font(boy, ag)
    d.text((xy[0] - d.textlength(s, font=f) / 2, xy[1]), s, font=f, fill=tuple(renk[:3]) + (alfa,),
           stroke_width=max(4, boy // 11), stroke_fill=(10, 10, 20, alfa))

METIN = [
    (0.0, 3.0, [("Inside your bones,", 74, BEYAZ), ("A CONSTRUCTION SITE", 92, hex2rgb(KREM_A))]),
    (3.0, 5.4, [("Calcium =", 80, BEYAZ), ("BRICKS", 150, hex2rgb(KREM_A))]),
    (5.4, 8.5, [("Pills alone?", 84, BEYAZ), ("Bricks just pile up.", 74, hex2rgb(KREM_A)),
                ("11 trials · 43,869 women: no significant gain", 36, (200, 205, 225))]),
    (8.5, 9.9, [("Who gives the", 80, BEYAZ), ("ORDER?", 150, hex2rgb(KIREMIT_A))]),
    (9.9, 11.0, [("LOAD!", 190, hex2rgb(KIREMIT_A))]),
    (11.0, 14.2, [("Sensors fire,", 74, hex2rgb(KIREMIT_A)), ("BUILDERS GET TO WORK", 84, hex2rgb(YESIL_A))]),
    (14.2, 18.0, [("13 trials: + exercise", 64, BEYAZ), ("SIGNIFICANT GAIN", 104, hex2rgb(YESIL_A))]),
    (18.0, 22.0, [("Stop loading...", 84, BEYAZ), ("the city shrinks.", 84, hex2rgb(BORDO_A))]),
    (22.0, 24.2, [("Give your bones a reason:", 62, BEYAZ), ("LIFT.", 200, SARI)]),
    (24.2, 26.1, [("Science, made with papers.", 58, hex2rgb(KREM_A)), (IMZA, 64, BEYAZ)]),
]

def yazilar(img, t, uyku_yaz, unlem):
    k = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(k)
    for a, b, og in METIN:
        if a <= t < b:
            fi = (t - a) * FPS; olc = 1 + 0.15 * max(0, 1 - fi / 5); alfa = int(255 * min(1, fi / 3, (b - t) * FPS / 3))
            y = 230
            for s, boy, renk in og:
                yazi(d, (W / 2, y), s, int(boy * olc), renk, alfa=alfa); y += int(boy * olc * 1.15)
    for i, p in enumerate(uyku_yaz):
        x, y = ekrana(p); faz = (t * 0.8 + i * 0.13) % 1
        yazi(d, (x + 20 * faz, y - 30 * faz), "z", int(30 + 16 * faz), (230, 235, 255), 800, alfa=int(255 * (1 - faz)))
    for p in unlem:
        x, y = ekrana(p); yazi(d, (x, y - 30), "!", 64, SARI)
    if t >= 24.2:
        pass
    return Image.alpha_composite(img, k).convert("RGB")

# ---------------- ses: marimba (Karplus-Strong) + efektler ----------------
SR = 44100
def nota(m): return 440.0 * 2 ** ((m - 69) / 12)
def ekle(out, bas, s):
    i0 = int(bas * SR); j = min(len(out), i0 + len(s)); out[i0:j] += s[:j - i0]
def tel(m, sure=0.6, vol=0.3, parlak=0.5):
    n = int(sure * SR); p = int(SR / nota(m)); buf = np.random.RandomState(m).uniform(-1, 1, p)
    out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = 0.996 * (parlak * buf[i % p] + (1 - parlak) * buf[(i + 1) % p])
    return out * vol
def marimba(m, vol=0.25):
    n = int(0.5 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * nota(m) * t) + 0.25 * np.sin(2 * np.pi * nota(m) * 4 * t) * np.exp(-t * 30)) * np.exp(-t * 7) * vol
def bum(vol, sure, f0):
    n = int(sure * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (f0 - 22 * t) * t) * np.exp(-t * 3.5) + np.random.RandomState(4).uniform(-1, 1, n) * np.exp(-t * 40) * 0.35) * vol
def tik(f, vol, sure=0.06):
    n = int(sure * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * f * t) * np.exp(-t * 70) * vol
def boing(vol=0.2):
    n = int(0.25 * SR); t = np.arange(n) / SR
    f = 300 + 500 * np.exp(-t * 18) * np.cos(2 * np.pi * 10 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * vol
def horlama(vol=0.08, sure=1.2):
    n = int(sure * SR); t = np.arange(n) / SR
    return np.random.RandomState(9).uniform(-1, 1, n) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.9 * t)) ** 3 * vol
def vuus(sure, vol):
    n = int(sure * SR); g = np.random.RandomState(5).uniform(-1, 1, n); y = np.empty(n); s = 0.0
    a = np.linspace(0.02, 0.3, n)
    for i in range(n): s += a[i] * (g[i] - s); y[i] = s
    return y * np.sin(np.linspace(0, np.pi, n)) * vol * 3

def ses_yap(yol):
    out = np.zeros(int(SURE * SR))
    # neşeli marimba ostinatosu (C majör pentatonik), bölümlere göre değişir
    desen = [60, 64, 67, 72, 69, 67, 64, 67]
    adim = 0.21
    for k in range(int(SURE / adim)):
        t0 = k * adim
        if 3.8 <= t0 < 8.5:              # uyku: yavaş ve kısık
            if k % 4: continue
            ekle(out, t0, marimba(desen[k % 8] - 12, 0.12)); continue
        if 18.0 <= t0 < 22.0:            # küçülme: minör renk
            ekle(out, t0, marimba([57, 60, 64, 63][k % 4], 0.13)); continue
        vol = 0.2 if 11.0 <= t0 < 18.0 else 0.15
        ekle(out, t0, marimba(desen[k % 8] + (12 if 11 <= t0 < 18 and k % 8 == 3 else 0), vol))
        if k % 4 == 0: ekle(out, t0, marimba(desen[k % 8] - 24, 0.18))
    for t0 in YAGMUR_T: ekle(out, t0, tik(2400 + 300 * (hash(t0) % 4), 0.12))
    for k in range(3): ekle(out, 4.0 + k * 1.4, horlama())
    ekle(out, 8.4, vuus(0.8, 0.3))
    for x in TEKRAR: ekle(out, x, bum(0.9 if x in (9.2, 22.3) else 0.6, 0.9, 52))
    ekle(out, 9.25, tel(76, 0.9, 0.25, 0.7)); ekle(out, 9.45, tel(79, 0.9, 0.22, 0.7))       # sensör "ding"
    for k in range(INSAATCI): ekle(out, 10.2 + k * 0.05, boing(0.12))                     # uyanış
    for k in range(int((18 - 10.4) / 0.85)): ekle(out, 10.6 + k * 0.85, tik(1300, 0.15, 0.08))  # tuğla koyma
    ekle(out, 14.2, tel(72, 1.2, 0.25)); ekle(out, 14.3, tel(76, 1.2, 0.22)); ekle(out, 14.4, tel(79, 1.2, 0.22))
    ekle(out, 22.3, tel(84, 1.4, 0.25)); ekle(out, 22.4, tel(88, 1.4, 0.2))
    out /= np.max(np.abs(out)) / 0.9
    with wave.open(yol, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if "--kare" in sys.argv:
        for s in (0.6, 2.8, 4.6, 7.0, 9.25, 10.4, 12.0, 15.5, 20.0, 22.35, 23.8, 25.0):
            kare(int(s * FPS)).save(os.path.join(BURASI, "_b%04.1f.png" % s))
        sys.exit()
    wav = os.path.join(BURASI, "_ses_sehir.wav"); ses_yap(wav)
    p = subprocess.Popen([FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                          "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                          "-shortest", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for fr in range(N):
        p.stdin.write(kare(fr).tobytes())
        if fr % 150 == 0: print("kare", fr, flush=True)
    p.stdin.close(); err = p.stderr.read().decode()[-400:]
    print("ffmpeg:", p.wait(), "" if p.returncode == 0 else err)
