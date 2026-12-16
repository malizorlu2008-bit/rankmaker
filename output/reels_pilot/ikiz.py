"""Konsept denemesi: THE TWIN TEST — aynı kemik iki ayrı seçimle; zaman akar, iç yapı ayrışır.

Sol: yalnızca kalsiyum + D takviyesi (11 RCT, 43.869 kadın: omurga/kalça yoğunluğunda anlamlı artış yok).
Sağ: takviye + egzersiz (13 çalışma: bel ve uylukta anlamlı artış). Süre ekseni bilinçli olarak sayısız.
Kullanım: python ikiz.py <ffmpeg> <çıktı.mp4> [--kare]
"""
import math, os, subprocess, sys, wave
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont
from skimage import measure, filters
IMZA = open(os.path.expanduser("~/.reels_imza")).read().strip() if os.path.exists(os.path.expanduser("~/.reels_imza")) else ""  # kanal imzasi depoda tutulmaz

FF, OUT = sys.argv[1], sys.argv[2]
BURASI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, SURE = 1080, 1920, 30, 15.0
N = int(SURE * FPS)
FONT = os.path.expanduser("~/.reels_fontlar/Mulish.ttf")
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def font(boy, ag=900):
    f = ImageFont.truetype(FONT, boy)
    try: f.set_variation_by_axes([ag])
    except Exception: pass
    return f

rng = np.random.default_rng(3); NN = 80
f1 = filters.gaussian(rng.standard_normal((NN,) * 3), sigma=4.0); f1 /= f1.std()
f2 = filters.gaussian(rng.standard_normal((NN,) * 3), sigma=4.0); f2 /= f2.std()
R = np.sqrt(f1 ** 2 + f2 ** 2)
g = np.indices((NN,) * 3) - NN / 2
KURE = np.sqrt((g ** 2).sum(0)) / (NN / 2)
_ob = {}
def trab(k):
    k = round(k, 3)
    if k not in _ob:
        v, fa, _, _ = measure.marching_cubes(k - R - np.clip(KURE - 0.78, 0, None) * 2.5, 0.0)
        _ob[k] = pv.PolyData(v - NN / 2, np.hstack([np.full((len(fa), 1), 3), fa]).ravel()).compute_normals(flip_normals=True)
    return _ob[k]

pl = pv.Plotter(off_screen=True, window_size=(W, H))
pl.set_background("#06070f", top="#1d1a3c")
pl.remove_all_lights()
pl.add_light(pv.Light(position=(300, -500, 400), color="#fff1dc", intensity=1.1))
pl.add_light(pv.Light(position=(-400, -100, 100), color="#7aa8ff", intensity=0.6))
pl.enable_ssao(radius=3)
ARA = 43.0

def kal_A(t): return 0.205 + 0.006 * ease((t - 2.5) / 8)
def kal_B(t):
    if t < 2.5: return 0.205
    k = min(1.0, (t - 2.5) / 8.5)
    adim = 12 * k; return 0.205 + (0.37 - 0.205) * (math.floor(adim) + ease(adim - math.floor(adim))) / 12
def nabiz_B(t):
    if not (2.5 <= t < 11.0): return 0
    f = ((t - 2.5) / (8.5 / 12)) % 1; return max(0, 1 - f / 0.15)

def ekrana(p):
    r = pl.renderer; r.SetWorldPoint(p[0], p[1], p[2], 1.0); r.WorldToDisplay()
    x, y, _ = r.GetDisplayPoint(); return x, H - y
def yazi(d, xy, s, boy, renk, ag=900):
    f = font(boy, ag)
    while d.textlength(s, font=f) > W - 110 and boy > 24: boy -= 3; f = font(boy, ag)
    d.text((xy[0] - d.textlength(s, font=f) / 2, xy[1]), s, font=f, fill=renk, stroke_width=max(3, boy // 12), stroke_fill=(0, 0, 0))
SARI, BEYAZ, KIRMIZI, YESIL, MAVI, GRI = (255, 212, 70), (255, 255, 255), (255, 90, 90), (120, 235, 130), (120, 200, 255), (170, 170, 190)

def kare(fr):
    t = fr / FPS
    aci = math.radians(20 * t)
    for ad, x, k in (("A", -ARA, kal_A(t)), ("B", ARA, kal_B(t))):
        m = trab(k).rotate_z(math.degrees(aci), inplace=False)
        olc = 1.0 + (0.04 * nabiz_B(t) if ad == "B" else 0)
        m = m.scale(olc, inplace=False).translate((x, 0, 0), inplace=False)
        pl.add_mesh(m, name=ad, color="#eadcc0", pbr=True, roughness=0.5, smooth_shading=True)
    pl.camera_position = [(0, -445, 105), (0, 0, 25), (0, 0, 1)]; pl.camera.view_angle = 40
    pl.renderer.ResetCameraClippingRange(); pl.render()
    img = Image.fromarray(pl.screenshot(return_img=True)).convert("RGBA")
    k = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(k)
    xa, ya = ekrana((-ARA, 0, 52)); xb, _ = ekrana((ARA, 0, 52))
    _, yalt = ekrana((0, 0, -55))
    # sütun başlıkları
    yazi(d, (xa, ya - 150), "TWIN A", 64, GRI); yazi(d, (xa, ya - 80), "calcium pills", 40, BEYAZ, 800)
    yazi(d, (xb, ya - 150), "TWIN B", 64, SARI); yazi(d, (xb, ya - 80), "pills + lifting", 40, BEYAZ, 800)
    # zaman çubuğu
    if t >= 2.5:
        u = min(1, (t - 2.5) / 8.5); x0, x1, yy = 140, W - 140, yalt + 60
        d.rounded_rectangle([x0, yy, x1, yy + 22], 11, fill=(40, 40, 64))
        d.rounded_rectangle([x0, yy, x0 + (x1 - x0) * u, yy + 22], 11, fill=MAVI)
        yazi(d, (W / 2, yy + 36), "TIME  ▸", 36, GRI, 800)
        if nabiz_B(t) > 0.6:
            yazi(d, (xb, yalt - 10), "LIFT!", 54, SARI)
    # üst metin
    if t < 2.5:
        yazi(d, (W / 2, 260), "Same bones.", 96, BEYAZ); yazi(d, (W / 2, 370), "TWO CHOICES.", 110, SARI)
    elif t < 11.0:
        yazi(d, (W / 2, 290), "Watch the inside of the bone", 54, BEYAZ, 800)
    else:
        u = ease((t - 11.0) / 0.4)
        yazi(d, (xa, yalt + 150), "no significant", 44, KIRMIZI, 800); yazi(d, (xa, yalt + 200), "gain", 44, KIRMIZI, 800)
        yazi(d, (xb, yalt + 150), "SIGNIFICANT", 50, YESIL); yazi(d, (xb, yalt + 205), "GAIN", 50, YESIL)
        yazi(d, (W / 2, 250), "Calcium needs a reason", 70, BEYAZ); yazi(d, (W / 2, 335), "TO STAY: LOAD.", 96, SARI)
        if t > 12.0:
            yazi(d, (W / 2, yalt + 300), "meta-analyses in women: 11 trials (pills) · 13 trials (+exercise)", 30, GRI, 700)
    yazi(d, (W / 2, 1810), IMZA, 34, (255, 255, 255, 170), 800)
    return Image.alpha_composite(img, k).convert("RGB")

SR = 44100
def nota(m): return 440.0 * 2 ** ((m - 69) / 12)
def ekle(out, bas, s):
    i0 = int(bas * SR); j = min(len(out), i0 + len(s)); out[i0:j] += s[:j - i0]
def bum(vol, sure, f0):
    n = int(sure * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (f0 - 20 * t) * t) * np.exp(-t * 4) + np.random.RandomState(4).uniform(-1, 1, n) * np.exp(-t * 40) * 0.35) * vol
def ped(sure, notalar, vol):
    n = int(sure * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in notalar:
        for det in (-0.1, 0, 0.1): s += np.sin(2 * np.pi * nota(m + det) * t)
    e = np.ones(n); e[:int(0.4 * SR)] = np.linspace(0, 1, int(0.4 * SR)); e[-int(0.6 * SR):] = np.linspace(1, 0, int(0.6 * SR))
    return s / (len(notalar) * 3) * e * vol
def zil(notalar, a, vol):
    n = int((len(notalar) * a + 1.2) * SR); s = np.zeros(n)
    for i, m in enumerate(notalar):
        k = int(SR); t = np.arange(k) / SR
        s[int(i * a * SR):int(i * a * SR) + k] += (np.sin(2 * np.pi * nota(m) * t) + 0.3 * np.sin(4 * np.pi * nota(m) * t)) * np.exp(-t * 4) * vol
    return s
def ses_yap(yol):
    out = np.zeros(int(SURE * SR))
    ekle(out, 0, bum(0.7, 1.2, 55))
    ekle(out, 0.0, ped(11.2, [45, 52, 57, 59], 0.22))
    for i in range(12): ekle(out, 2.5 + i * 8.5 / 12, bum(0.55, 0.4, 62))     # her "lift"
    ekle(out, 11.0, zil([69, 73, 76, 81], 0.09, 0.24)); ekle(out, 11.0, ped(4.0, [45, 52, 57, 61, 64], 0.22))
    out /= np.max(np.abs(out)) / 0.9
    with wave.open(yol, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if "--kare" in sys.argv:
        for s in (1.0, 5.0, 9.0, 13.0):
            kare(int(s * FPS)).save(os.path.join(BURASI, "_i%04.1f.png" % s))
        sys.exit()
    wav = os.path.join(BURASI, "_ses_ikiz.wav"); ses_yap(wav)
    p = subprocess.Popen([FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                          "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                          "-shortest", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for fr in range(N): p.stdin.write(kare(fr).tobytes())
    p.stdin.close(); err = p.stderr.read().decode()[-400:]
    print("ffmpeg:", p.wait(), "" if p.returncode == 0 else err)
