"""3D pilot: 'Kalsiyum kemiğe yeter mi?' — gerçek femur modeli (BodyParts3D) + üretilmiş trabeküler yapı.

Rakamlar 2026-11-28 kemik gönderisinin kısa cevaplarından (bkz. ../pilot/kemik_pilot.py başlığı).
Kullanım: python kemik3d.py <ffmpeg> <çıktı.mp4> [--kare]
"""
import math, os, subprocess, sys, wave
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont
from skimage import measure, filters
IMZA = open(os.path.expanduser("~/.reels_imza")).read().strip() if os.path.exists(os.path.expanduser("~/.reels_imza")) else ""  # kanal imzasi depoda tutulmaz

FF, OUT = sys.argv[1], sys.argv[2]
BURASI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, SURE = 1080, 1920, 30, 28.0
N_KARE = int(SURE * FPS)
FONT = os.path.expanduser("~/.reels_fontlar/Mulish.ttf")

def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def aralik(t, a, b): return ease((t - a) / (b - a))

# ---------------- sahne 1: femur ----------------
fm = pv.read(os.path.join(BURASI, "femur_R.stl")).clean()
fm = fm.smooth_taubin(n_iter=150, pass_band=0.008).subdivide(1, "loop") \
       .smooth_taubin(n_iter=60, pass_band=0.02).compute_normals(auto_orient_normals=True)
fm.translate(-np.array(fm.center), inplace=True)
P = fm.points
BAS = P[P[:, 2] > P[:, 2].max() - 35].mean(0)          # femur başı (kalça eklemi tarafı)
OK_TABAN = (P[:, 2].max() - BAS[2]) + 110 - 22          # ok ucu femur başının tepesine değsin

def isiklar(pl):
    pl.remove_all_lights()
    pl.add_light(pv.Light(position=(300, -400, 300), color="#fff1dc", intensity=1.0))
    pl.add_light(pv.Light(position=(-400, 300, 100), color="#7aa8ff", intensity=0.75))
    pl.add_light(pv.Light(position=(0, 500, -300), color="#ffffff", intensity=0.35))

p1 = pv.Plotter(off_screen=True, window_size=(W, H))
p1.set_background("#06070f", top="#1b1740")
femur_aktor = p1.add_mesh(fm, color="#eadcc0", pbr=True, metallic=0.0, roughness=0.45, smooth_shading=True)
isiklar(p1); p1.enable_ssao(radius=6)
ok = pv.Arrow(start=(0, 0, 0), direction=(0, 0, -1), tip_length=0.35, tip_radius=0.16, shaft_radius=0.06, scale=110)
ok_aktor = p1.add_mesh(ok, color="#ff8a3d", ambient=0.45, diffuse=0.7, specular=0.5, smooth_shading=True)
ok_aktor.SetVisibility(False)

# ---------------- sahne 2: trabeküler yapı ----------------
rng = np.random.default_rng(3); NN = 90
f1 = filters.gaussian(rng.standard_normal((NN,) * 3), sigma=4.5); f1 /= f1.std()
f2 = filters.gaussian(rng.standard_normal((NN,) * 3), sigma=4.5); f2 /= f2.std()
R = np.sqrt(f1 ** 2 + f2 ** 2)
g = np.indices((NN,) * 3) - NN / 2
KURE = np.sqrt((g ** 2).sum(0)) / (NN / 2)
_onbellek = {}
def trabekul(kal):
    k = round(kal, 3)
    if k not in _onbellek:
        alan = k - R - np.clip(KURE - 0.78, 0, None) * 2.5
        v, fa, _, _ = measure.marching_cubes(alan, 0.0)
        _onbellek[k] = pv.PolyData(v - NN / 2, np.hstack([np.full((len(fa), 1), 3), fa]).ravel()) \
                         .compute_normals(flip_normals=True)
    return _onbellek[k]

p2 = pv.Plotter(off_screen=True, window_size=(W, H))
p2.set_background("#07060d", top="#3a1428")
isiklar(p2); p2.enable_ssao(radius=3)

# ---------------- zaman çizelgesi ----------------
def kalinlik(t):
    """Trabekül kalınlığı = kemik yoğunluğu göstergesi (0.20 seyrek .. 0.40 yoğun)."""
    if t < 9.0:  return 0.20 + 0.008 * aralik(t, 5.0, 9.0)      # takviye: neredeyse kıpırdamıyor
    if t < 11.6: return 0.208
    if t < 17.4:                                                # tekrarlarla basamak basamak artış
        k = (t - 11.6) / 0.725
        return 0.208 + (0.40 - 0.208) * min(1.0, (math.floor(k) + ease(k - math.floor(k))) / 8)
    if t < 19.4: return 0.40
    if t < 21.4: return lerp(0.40, 0.31, aralik(t, 19.4, 21.4))
    return 0.31

def yogunluk_orani(k): return (k - 0.18) / (0.42 - 0.18)

SAHNE = [  # (bas, bit, hangi)
    (0.0, 6.2, "femur"), (6.2, 9.0, "trab"), (9.0, 11.6, "femur"),
    (11.6, 23.0, "trab"), (23.0, 28.01, "femur")]
def hangi_sahne(t):
    for a, b, s in SAHNE:
        if a <= t < b: return s

def femur_kamera(t):
    aci = math.radians(25 + 360 * t / SURE)                       # 28 sn'de tam tur: döngü dikişsiz
    mesafe, odak = 1300.0, np.array([0.0, 0.0, 70.0])
    if 0.0 <= t < 2.6: mesafe = lerp(1550, 1300, aralik(t, 0, 2.6))
    if 4.8 <= t < 6.2:                                            # femur boynuna dalış
        u = aralik(t, 4.8, 6.2)
        mesafe, odak = lerp(1300, 140, u * u), odak + (BAS - odak) * u
    if 9.0 <= t < 11.6: mesafe, odak = 520.0, BAS + np.array([0.0, 0.0, 20.0])
    if 23.0 <= t < 24.0: mesafe = lerp(1000, 1300, aralik(t, 23, 24))
    poz = odak + np.array([math.sin(aci) * mesafe, -math.cos(aci) * mesafe, 0.07 * mesafe])
    return poz, odak

def trab_kamera(t):
    aci = math.radians(30 + 18 * t)
    d = 210 - (40 * aralik(t, 6.2, 7.2) if t < 9 else 0)
    if t >= 11.6: d = lerp(260, 200, aralik(t, 11.6, 12.4))
    return (math.cos(aci) * d, math.sin(aci) * d, 0.55 * d), (0, 0, 0)

# kalsiyum parçacıkları
PARCA_N = 46
prng = np.random.default_rng(11)
PX = prng.uniform(-150, 150, PARCA_N); PY = prng.uniform(-150, 150, PARCA_N); PF = prng.uniform(0, 1, PARCA_N)

# ---------------- metin ----------------
def font(boy, agirlik=900):
    f = ImageFont.truetype(FONT, boy)
    try: f.set_variation_by_axes([agirlik])
    except Exception: pass
    return f

SARI, BEYAZ, KIRMIZI, YESIL, MAVI = (255, 212, 70), (255, 255, 255), (255, 92, 92), (120, 235, 130), (120, 210, 255)
METIN = [  # (bas, bit, [(metin, boy, renk)])
    (0.0, 2.6, [("Kalsiyum kemiğe", 92, BEYAZ), ("YETER Mİ?", 150, SARI)]),
    (2.6, 5.0, [("Sadece kalsiyum", 84, BEYAZ), ("+ D vitamini takviyesi", 60, SARI)]),
    (5.0, 7.0, [("11 çalışma", 110, SARI), ("43.869 kadın", 84, BEYAZ)]),
    (7.0, 9.0, [("Omurga ve kalçada", 64, BEYAZ), ("anlamlı artış YOK", 92, KIRMIZI)]),
    (9.0, 11.6, [("Kemiğe", 84, BEYAZ), ("YÜK BİNİNCE...", 110, SARI)]),
    (11.6, 14.0, [("Kemik hücreleri", 88, MAVI), ("iç yapıyı sıklaştırır", 64, BEYAZ)]),
    (14.0, 17.4, [("13 çalışma: egzersiz eklenince", 54, SARI), ("kadınlarda bel ve uylukta", 60, BEYAZ),
                  ("ANLAMLI ARTIŞ", 104, YESIL)]),
    (17.4, 19.4, [("Egzersizi", 84, BEYAZ), ("BIRAKINCA?", 120, SARI)]),
    (21.4, 23.0, [("Kazanç aylar içinde", 72, BEYAZ), ("GERİLER", 130, KIRMIZI)]),
    (23.0, 25.4, [("Kalsiyum tek başına yetmez", 60, BEYAZ), ("KEMİK YÜK İSTER", 108, YESIL)]),
    (25.4, 27.6, [("23 makale · kaynaklar gönderide", 52, SARI), ("Spor yapmayan", 80, BEYAZ),
                  ("arkadaşına gönder", 80, BEYAZ)]),
    (27.6, 28.01, [("Kalsiyum kemiğe", 92, BEYAZ), ("YETER Mİ?", 150, SARI)]),
]

def metin_ciz(img, ogeler, fr_ici):
    d = ImageDraw.Draw(img)
    olcek = 1.0 + 0.12 * max(0, 1 - fr_ici / 5)          # "pop" girişi
    y = 250
    for s, boy, renk in ogeler:
        f = font(int(boy * olcek))
        while d.textlength(s, font=f) > W - 120 and boy > 30:
            boy -= 4; f = font(int(boy * olcek))
        x = (W - d.textlength(s, font=f)) / 2
        d.text((x, y), s, font=f, fill=renk, stroke_width=max(4, boy // 12), stroke_fill=(0, 0, 0))
        y += int(boy * olcek * 1.18)

def olcer_ciz(img, oran):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 70, 820, 106, 1380
    d.rounded_rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], 20, fill=(0, 0, 0, 160))
    d.rounded_rectangle([x0, y0, x1, y1], 16, fill=(40, 40, 60))
    h = int((y1 - y0) * max(0.04, min(1, oran)))
    renk = KIRMIZI if oran < 0.35 else (SARI if oran < 0.7 else YESIL)
    d.rounded_rectangle([x0, y1 - h, x1, y1], 16, fill=renk)
    f = font(30, 800)
    d.text((x0 - 18, y0 - 58), "KEMİK", font=f, fill=BEYAZ, stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((x0 - 34, y1 + 16), "YOĞUNLUĞU", font=font(26, 800), fill=BEYAZ, stroke_width=3, stroke_fill=(0, 0, 0))

def sayac_ciz(img, ust, alt, renk=SARI):
    d = ImageDraw.Draw(img)
    f1, f2 = font(40, 800), font(120, 900)
    d.text(((W - d.textlength(ust, font=f1)) / 2, 1430), ust, font=f1, fill=BEYAZ, stroke_width=4, stroke_fill=(0, 0, 0))
    d.text(((W - d.textlength(alt, font=f2)) / 2, 1480), alt, font=f2, fill=renk, stroke_width=8, stroke_fill=(0, 0, 0))

# ---------------- kare ----------------
def kare(fr):
    t = fr / FPS
    sahne = hangi_sahne(t)
    sars = np.zeros(3)
    if sahne == "femur":
        poz, odak = femur_kamera(t)
        # yük oku (9.0-11.6): femur başına ritmik bas
        if 9.0 <= t < 11.6:
            k = (t - 9.3) / 0.6; faz = k - math.floor(k) if k > 0 else 0.99
            iniş = ease(faz / 0.5) if faz < 0.5 else 1 - ((faz - 0.5) / 0.5) ** 2   # faz 0 = çarpma
            ok_aktor.SetVisibility(True)
            ok_aktor.SetPosition(*(BAS + np.array([0, 0, OK_TABAN + 90 * iniş])))
            if faz < 0.12 and k > 0:
                sars = np.array([6, -6, 4]) * (1 if fr % 2 else -1)
                femur_aktor.prop.color = "#ffcf9e"
            else:
                femur_aktor.prop.color = "#eadcc0"
        else:
            ok_aktor.SetVisibility(False); femur_aktor.prop.color = "#eadcc0"
        # kalsiyum parçacıkları (2.6-5.0)
        if 2.4 <= t < 5.2:
            faz = ((t - 2.4) * 0.9 + PF) % 1.0
            z = lerp(320, -260, faz)
            noktalar = np.c_[PX * 0.6, PY * 0.6, z]
            p1.add_mesh(pv.PolyData(noktalar).glyph(geom=pv.Sphere(radius=7), scale=False, orient=False),
                        color="#fffbe8", ambient=0.55, diffuse=0.6, specular=0.6, name="ca", smooth_shading=True)
        else:
            p1.remove_actor("ca")
        p1.camera_position = [tuple(poz + sars), tuple(odak + sars), (0, 0, 1)]
        p1.camera.view_angle = 30
        p1.renderer.ResetCameraClippingRange()
        p1.render(); img = Image.fromarray(p1.screenshot(return_img=True))
    else:
        p2.add_mesh(trabekul(kalinlik(t)), color="#eadcc0", pbr=True, roughness=0.5, smooth_shading=True, name="trab")
        poz, odak = trab_kamera(t)
        # tekrar anında hafif sarsıntı
        if 11.6 <= t < 17.4 and ((t - 11.6) / 0.725) % 1 < 0.1:
            poz = tuple(np.array(poz) + np.array([3, -3, 2]) * (1 if fr % 2 else -1))
        p2.camera_position = [tuple(poz), tuple(odak), (0, 0, 1)]
        p2.renderer.ResetCameraClippingRange()
        p2.render(); img = Image.fromarray(p2.screenshot(return_img=True))
    img = img.convert("RGBA")

    # geçişler: dalış anında beyaz parlama, sahne dönüşlerinde kısa karartma
    for a, renk, sure in ((6.2, (255, 255, 255), 0.35), (11.6, (0, 0, 0), 0.25), (9.0, (0, 0, 0), 0.25), (23.0, (0, 0, 0), 0.25)):
        if a - sure <= t < a + sure:
            guc = 1 - abs(t - a) / sure
            img = Image.blend(img, Image.new("RGBA", img.size, renk + (255,)), 0.85 * guc)

    katman = Image.new("RGBA", img.size, (0, 0, 0, 0))
    if sahne == "trab":
        olcer_ciz(katman, yogunluk_orani(kalinlik(t)))
    if 11.6 <= t < 17.4:
        n = min(8, int((t - 11.6) / 0.725) + 1); sayac_ciz(katman, "TEKRAR", str(n), MAVI)
    if 19.4 <= t < 21.4:
        ay = min(6, int((t - 19.4) / (2.0 / 6)) + 1); sayac_ciz(katman, "EGZERSİZ YOK", "%d. AY" % ay)
    for a, b, ogeler in METIN:
        if a <= t < b: metin_ciz(katman, ogeler, int((t - a) * FPS))
    d = ImageDraw.Draw(katman)
    d.text(((W - d.textlength(IMZA, font=font(38, 800))) / 2, 1640), IMZA,
           font=font(38, 800), fill=(255, 255, 255, 170), stroke_width=3, stroke_fill=(0, 0, 0, 170))
    img = Image.alpha_composite(img, katman)
    return img.convert("RGB")

# ---------------- ses (sinematik) ----------------
SR = 44100
def nota(m): return 440.0 * 2 ** ((m - 69) / 12)
def alcak(x, a):
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
def ekle(out, bas, s):
    i0 = int(bas * SR); j = min(len(out), i0 + len(s)); out[i0:j] += s[:j - i0]
def zarf(n, a, r):
    e = np.ones(n); a, r = int(a * SR), int(r * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r)
    return e
def ped(sure, notalar, vol):
    n = int(sure * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in notalar:
        for det in (-0.12, 0.0, 0.11):
            s += np.sin(2 * np.pi * nota(m + det) * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.15 * t + m))
    return s / (len(notalar) * 3) * zarf(n, 0.6, 0.8) * vol
def bum(vol=0.8, sure=1.2, f0=70):
    n = int(sure * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (f0 - 25 * t) * t) * np.exp(-t * 3.2)
    s += np.random.RandomState(4).uniform(-1, 1, n) * np.exp(-t * 40) * 0.35
    return s * vol
def vuus(sure=0.7, vol=0.35, yukari=True):
    n = int(sure * SR); g = np.random.RandomState(5).uniform(-1, 1, n)
    a = np.linspace(0.02, 0.35, n) if yukari else np.linspace(0.35, 0.02, n)
    y = np.empty(n); s = 0.0
    for i in range(n): s += a[i] * (g[i] - s); y[i] = s
    return y * np.sin(np.linspace(0, np.pi, n)) * vol * 3
def tik(f=2200, vol=0.25):
    n = int(0.03 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 160) * vol
def zil(notalar, aralik_s=0.09, vol=0.22):
    n = int((len(notalar) * aralik_s + 1.2) * SR); s = np.zeros(n)
    for i, m in enumerate(notalar):
        k = int(1.0 * SR); t = np.arange(k) / SR
        ton = (np.sin(2 * np.pi * nota(m) * t) + 0.3 * np.sin(4 * np.pi * nota(m) * t)) * np.exp(-t * 4)
        i0 = int(i * aralik_s * SR); s[i0:i0 + k] += ton * vol
    return s

def ses_yap(yol):
    n = int(SURE * SR); out = np.zeros(n)
    akorlar = [(0, [45, 52, 57, 60]), (7, [41, 48, 53, 57]), (14, [48, 55, 60, 64]), (21, [43, 50, 55, 59])]
    for bas, nt in akorlar:
        ekle(out, bas, ped(7.6, nt, 0.22))
    # nabız: 8'lik alçak bas
    for k in range(int(SURE / 0.5)):
        tb = k * 0.5; kok = [45, 41, 48, 43][int(tb // 7) % 4] - 12
        m = int(0.42 * SR); t = np.arange(m) / SR
        ekle(out, tb, np.sin(2 * np.pi * nota(kok) * t) * np.exp(-t * 6) * 0.18)
    ekle(out, 0.0, bum(0.7, 1.4, 60))
    for a, _, _ in METIN: ekle(out, a, tik(1800, 0.12))
    for k in range(18): ekle(out, 2.6 + k * 0.13, tik(2600 + (k % 5) * 300, 0.06))   # kalsiyum tıkırtısı
    ekle(out, 7.0, zil([64, 60, 57], 0.16, 0.16))                                       # "olmadı"
    ekle(out, 4.9, vuus(1.3, 0.35, True)); ekle(out, 6.2, bum(0.5, 0.8, 90))            # dalış
    ekle(out, 8.7, vuus(0.6, 0.25, False))
    for k in range(4): ekle(out, 9.3 + k * 0.6, bum(0.75, 0.6, 55))                    # yük vuruşları
    ekle(out, 11.3, vuus(0.6, 0.3, True))
    for k in range(8):
        ekle(out, 11.6 + k * 0.725, bum(0.45, 0.45, 70)); ekle(out, 11.65 + k * 0.725, tik(900 + k * 120, 0.18))
    ekle(out, 14.0, zil([69, 73, 76, 81], 0.08, 0.22))                                  # anlamlı artış
    for k in range(6): ekle(out, 19.4 + k * (2.0 / 6), tik(1400, 0.2))
    ekle(out, 21.4, zil([67, 63, 60, 55], 0.14, 0.18))                                  # geriler
    ekle(out, 22.8, vuus(0.5, 0.25, True)); ekle(out, 23.0, bum(0.6, 1.2, 60))
    ekle(out, 25.4, zil([60, 64, 67, 72], 0.08, 0.18))
    out /= np.max(np.abs(out)) / 0.9
    with wave.open(yol, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if "--kare" in sys.argv:
        for s in (0.5, 3.5, 5.9, 9.3, 9.6, 10.2, 15.5, 20.5, 24.0, 27.0):
            kare(int(s * FPS)).save(os.path.join(BURASI, "_k%04.1f.png" % s))
        sys.exit()
    wav = os.path.join(BURASI, "_ses3d.wav"); ses_yap(wav)
    p = subprocess.Popen([FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium",
                          "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                          "-shortest", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for fr in range(N_KARE):
        im = kare(fr)
        if im.size != (W, H): im = im.resize((W, H))
        p.stdin.write(im.tobytes())
        if fr % 120 == 0: print("kare", fr, flush=True)
    p.stdin.close(); err = p.stderr.read().decode()[-500:]
    print("ffmpeg:", p.wait(), "" if p.returncode == 0 else err)
