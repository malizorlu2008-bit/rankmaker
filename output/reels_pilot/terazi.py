"""Konsept denemesi: THE EVIDENCE SCALE — efsane yargılanır, çalışmalar teraziye ağırlık olarak düşer.

Blok boyutu ~ katılımcı sayısı (log), malzeme ~ kanıt türü (altın = meta-analiz, karton = anekdot).
Rakam: 11 RCT meta-analizi, 43.869 kadın, Ca+D takviyesi omurga/kalça yoğunluğunu anlamlı artırmadı
(BMC Musculoskelet Disord 2025) — kemik gönderisinden.
Kullanım: python terazi.py <ffmpeg> <çıktı.mp4> [--kare]
"""
import math, os, subprocess, sys, wave
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont
IMZA = open(os.path.expanduser("~/.reels_imza")).read().strip() if os.path.exists(os.path.expanduser("~/.reels_imza")) else ""  # kanal imzasi depoda tutulmaz

FF, OUT = sys.argv[1], sys.argv[2]
BURASI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, SURE = 1080, 1920, 30, 15.0
FONT = os.path.expanduser("~/.reels_fontlar/Mulish.ttf")
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def font(boy, ag=900):
    f = ImageFont.truetype(FONT, boy)
    try: f.set_variation_by_axes([ag])
    except Exception: pass
    return f

L, ASKI = 150.0, 230.0          # kol yarı boyu, kefe askı boyu
pl = pv.Plotter(off_screen=True, window_size=(W, H))
pl.set_background("#07080f", top="#22203f")
pl.remove_all_lights()
pl.add_light(pv.Light(position=(400, -600, 500), color="#fff1dc", intensity=1.1))
pl.add_light(pv.Light(position=(-500, -200, 200), color="#7aa8ff", intensity=0.6))
pl.add_light(pv.Light(position=(0, 600, 300), color="#ffffff", intensity=0.4))
pl.enable_ssao(radius=8)
PIRINC = dict(color="#c9a24e", pbr=True, metallic=0.55, roughness=0.32, smooth_shading=True)

# sabit gövde
pl.add_mesh(pv.Cylinder(center=(0, 0, -200), direction=(0, 0, 1), radius=10, height=400), **PIRINC)
pl.add_mesh(pv.Cylinder(center=(0, 0, -405), direction=(0, 0, 1), radius=95, height=14, resolution=80), color="#8a6c32", pbr=True, metallic=0.3, roughness=0.6)
pl.add_mesh(pv.Cone(center=(0, 0, 22), direction=(0, 0, -1), height=40, radius=18, resolution=40), **PIRINC)
# zemin gölgesi için koyu disk
pl.add_mesh(pv.Disc(center=(0, 0, -413), inner=0, outer=520, c_res=80), color="#0b0c18", ambient=0.3)

# hareketli parçalar her karede yeniden kurulur (name= ile değiştirilir)
def kol(theta):
    c, s = math.cos(theta), math.sin(theta)
    uc_sol = np.array([-L * c, 0, L * s]); uc_sag = np.array([L * c, 0, -L * s])
    return uc_sol, uc_sag

def kefe_ciz(ad, uc):
    merkez = uc + np.array([0, 0, -ASKI])
    pl.add_mesh(pv.Cylinder(center=merkez, direction=(0, 0, 1), radius=72, height=8, resolution=80), name=ad, **PIRINC)
    teller = pv.MultiBlock()
    for a in (0, 2.094, 4.189):
        rim = merkez + np.array([math.cos(a) * 68, math.sin(a) * 68, 4])
        teller.append(pv.Line(uc, rim).tube(radius=1.6))
    pl.add_mesh(teller.combine().extract_surface(), name=ad + "_tel", color="#d8b765", pbr=True, metallic=0.5, roughness=0.4)
    return merkez + np.array([0, 0, 4])

# kanıt blokları: (ad, taraf, düşüş zamanı, kenar, malzeme, kütle, etiket satırları)
BLOK = [
    ("b1", -1, 2.4, 34, dict(color="#b98a55", roughness=0.9), 1.0, ["GRANDMA'S ADVICE", "1 person"]),
    ("b2", -1, 3.6, 30, dict(color="#d9d2c5", roughness=0.8), 0.8, ["MILK ADS", "no data"]),
    ("b3", +1, 6.2, 110, dict(color="#f5c445", pbr=True, metallic=0.25, roughness=0.3), 40.0,
     ["META-ANALYSIS", "11 trials · 43,869 women"]),
]
DUSUS = 0.55

def blok_durum(t, b):
    """(görünür mü, kefe üstü mü, z ofseti)"""
    _, _, t0, _, _, _, _ = b
    if t < t0 - DUSUS: return False, False, 0
    if t < t0:
        u = (t - (t0 - DUSUS)) / DUSUS
        return True, False, lerp(900, 0, u * u)
    return True, True, 0

def hedef_aci(t):
    sol = sum(b[5] for b in BLOK if b[1] < 0 and t >= b[2])
    sag = sum(b[5] for b in BLOK if b[1] > 0 and t >= b[2])
    # theta > 0: sag kefe iner. Hafif kanitlar sola hafif egim, agir kanit saga carpar.
    return -min(0.12, 0.06 * sol) if sag == 0 else 0.36

# sönümlü yay ile açı (önceden tümleştir)
N = int(SURE * FPS)
ACI = np.zeros(N); a, v = 0.0, 0.0
for i in range(N):
    t = i / FPS
    for _ in range(4):
        dt = 1 / FPS / 4
        acc = (hedef_aci(t) - a) * 60 - v * 7
        v += acc * dt; a += v * dt
    ACI[i] = a

def ekrana(p):
    r = pl.renderer; r.SetWorldPoint(p[0], p[1], p[2], 1.0); r.WorldToDisplay()
    x, y, _ = r.GetDisplayPoint(); return x, H - y

def yazi(d, xy, s, boy, renk, ag=900, ortala=True, kontur=None):
    f = font(boy, ag); x, y = xy
    while d.textlength(s, font=f) > W - 110 and boy > 24:
        boy -= 3; f = font(boy, ag)
    if ortala: x -= d.textlength(s, font=f) / 2
    d.text((x, y), s, font=f, fill=renk, stroke_width=kontur or max(3, boy // 12), stroke_fill=(0, 0, 0))

SARI, BEYAZ, KIRMIZI, YESIL = (255, 212, 70), (255, 255, 255), (255, 80, 80), (120, 235, 130)

def kare(fr):
    t = fr / FPS
    theta = ACI[fr]
    # çarpma sarsıntısı
    sars = np.zeros(3)
    if 6.2 <= t < 6.5: sars = np.array([8, 0, 6]) * (1 if fr % 2 else -1) * (1 - (t - 6.2) / 0.3)
    c, s = math.cos(theta), math.sin(theta)
    pl.add_mesh(pv.Box(bounds=(-L - 10, L + 10, -7, 7, -7, 7)).rotate_y(-math.degrees(theta), inplace=False),
                name="kol", **PIRINC)
    uc_sol, uc_sag = kol(theta)
    ust_sol = kefe_ciz("kefe_sol", uc_sol); ust_sag = kefe_ciz("kefe_sag", uc_sag)
    etiketler = []
    for b in BLOK:
        ad, taraf, t0, k, mat, _, satir = b
        gor, oturdu, zof = blok_durum(t, b)
        if not gor: pl.remove_actor(ad); continue
        taban = ust_sol if taraf < 0 else ust_sag
        if ad == "b2": taban = taban + np.array([18, 10, 34])   # anekdotun üstüne
        merkez = taban + np.array([0, 0, k / 2 + zof])
        kutu = pv.Box(bounds=(-k / 2, k / 2, -k / 2, k / 2, -k / 2, k / 2)).translate(merkez, inplace=False)
        pl.add_mesh(kutu, name=ad, smooth_shading=False, **mat)
        etiketler.append((merkez + np.array([0, 0, k / 2 + 20]), satir, k, t - t0))
    # kamera: yavaş yörünge + çarpmada yaklaşma
    aci = math.radians(-18 + 2.2 * t)
    mesafe = 1120 - 90 * ease((t - 9) / 2) if t > 9 else 1120
    odak = np.array([0, 0, -150.0]) + sars
    poz = odak + np.array([math.sin(aci) * mesafe, -math.cos(aci) * mesafe, 0.28 * mesafe])
    pl.camera_position = [tuple(poz), tuple(odak), (0, 0, 1)]; pl.camera.view_angle = 42
    pl.renderer.ResetCameraClippingRange(); pl.render()
    img = Image.fromarray(pl.screenshot(return_img=True)).convert("RGBA")

    k = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(k)
    # kefe adları
    for uc, ad, renk in ((uc_sol, "TRUE", YESIL), (uc_sag, "FALSE", KIRMIZI)):
        x, y = ekrana(uc + np.array([0, 0, -ASKI - 60]))
        yazi(d, (x, y), ad, 64, renk)
    # blok etiketleri
    for p, satir, kenar, yas in etiketler:
        if yas < -0.2: continue
        x, y = ekrana(p)
        alfa = 255
        boy1 = 40 if kenar > 60 else 30
        yazi(d, (x, y - boy1 * 2.3), satir[0], boy1, SARI if kenar > 60 else BEYAZ)
        yazi(d, (x, y - boy1 * 1.15), satir[1], int(boy1 * 0.8), BEYAZ, ag=700)
    # üst metin
    if t < 2.4:
        yazi(d, (W / 2, 250), "Does calcium alone", 84, BEYAZ); yazi(d, (W / 2, 350), "PROTECT YOUR BONES?", 92, SARI)
    elif t < 5.6:
        yazi(d, (W / 2, 260), "The case for TRUE:", 80, BEYAZ)
    elif t < 9.0:
        yazi(d, (W / 2, 260), "The case for FALSE:", 80, BEYAZ)
    elif t < 15.1:
        # damga
        u = ease((t - 9.0) / 0.25); olc = lerp(2.2, 1.0, u)
        damga = Image.new("RGBA", (900, 330), (0, 0, 0, 0)); dd = ImageDraw.Draw(damga)
        dd.rounded_rectangle([10, 10, 890, 320], 28, outline=KIRMIZI + (235,), width=16)
        f = font(150); dd.text((450 - dd.textlength("MYTH", font=f) / 2, 30), "MYTH", font=f, fill=KIRMIZI + (235,))
        f2 = font(46, 800); s2 = "calcium pills alone"
        dd.text((450 - dd.textlength(s2, font=f2) / 2, 220), s2, font=f2, fill=KIRMIZI + (235,))
        damga = damga.rotate(-8, expand=True, resample=Image.BICUBIC)
        damga = damga.resize((int(damga.width * olc), int(damga.height * olc)), Image.BICUBIC)
        if u < 1: damga.putalpha(damga.getchannel("A").point(lambda v: int(v * u)))
        k.alpha_composite(damga, (int(W / 2 - damga.width / 2), int(330 - damga.height / 2 + 40)))
        if t > 10.0:
            yazi(d, (W / 2, 1450), "No significant gain in", 50, BEYAZ, ag=800)
            yazi(d, (W / 2, 1515), "spine or hip bone density", 50, BEYAZ, ag=800)
        if t > 11.8:
            yazi(d, (W / 2, 1600), "So what DOES work?", 64, SARI)
            yazi(d, (W / 2, 1680), "Next trial  ▸", 46, BEYAZ, ag=800)
    yazi(d, (W / 2, 1810), IMZA, 34, (255, 255, 255, 170), ag=800)
    return Image.alpha_composite(img, k).convert("RGB")

# ---------------- ses ----------------
SR = 44100
def nota(m): return 440.0 * 2 ** ((m - 69) / 12)
def ekle(out, bas, s):
    i0 = int(bas * SR); j = min(len(out), i0 + len(s)); out[i0:j] += s[:j - i0]
def bum(vol, sure, f0):
    n = int(sure * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (f0 - 20 * t) * t) * np.exp(-t * 3) +
            np.random.RandomState(4).uniform(-1, 1, n) * np.exp(-t * 35) * 0.4) * vol
def tik(f, vol):
    n = int(0.05 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * f * t) * np.exp(-t * 90) * vol
def gerilim(sure, vol):
    n = int(sure * SR); t = np.arange(n) / SR
    f = 55 * (1 + t / sure); s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)
    return s * np.linspace(0, 1, n) ** 2 * vol
def ped(sure, notalar, vol):
    n = int(sure * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in notalar:
        for det in (-0.1, 0, 0.1): s += np.sin(2 * np.pi * nota(m + det) * t)
    e = np.ones(n); e[:int(0.5 * SR)] = np.linspace(0, 1, int(0.5 * SR)); e[-int(0.8 * SR):] = np.linspace(1, 0, int(0.8 * SR))
    return s / (len(notalar) * 3) * e * vol
def ses_yap(yol):
    out = np.zeros(int(SURE * SR))
    ekle(out, 0, ped(9.0, [45, 52, 57, 60], 0.25))
    for k in range(18):                                   # saat tıkırtısı: mahkeme gerilimi
        ekle(out, 0.3 + k * 0.5, tik(1500 if k % 2 else 1100, 0.10))
    ekle(out, 2.4, bum(0.25, 0.4, 140)); ekle(out, 3.6, bum(0.2, 0.35, 160))   # hafif bloklar
    ekle(out, 4.6, gerilim(1.6, 0.25))
    ekle(out, 6.2, bum(1.0, 1.8, 48))                     # altın blok
    ekle(out, 9.0, bum(0.8, 1.2, 70)); ekle(out, 9.0, tik(400, 0.5))          # damga
    ekle(out, 9.3, ped(5.7, [41, 48, 53, 56], 0.25))
    out /= np.max(np.abs(out)) / 0.9
    with wave.open(yol, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if "--kare" in sys.argv:
        for s in (1.0, 3.0, 4.5, 5.95, 6.4, 7.5, 9.1, 12.5):
            kare(int(s * FPS)).save(os.path.join(BURASI, "_t%04.1f.png" % s))
        sys.exit()
    wav = os.path.join(BURASI, "_ses_terazi.wav"); ses_yap(wav)
    p = subprocess.Popen([FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                          "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                          "-shortest", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for fr in range(N): p.stdin.write(kare(fr).tobytes())
    p.stdin.close(); err = p.stderr.read().decode()[-400:]
    print("ffmpeg:", p.wait(), "" if p.returncode == 0 else err)
