"""v3: Kemik insan vücudundan çıkar. Makaleler arkada, duvarda, soluk ve bulanık (güven verir, dikkat dağıtmaz).

Gövde ve femur aynı veri setinden (BodyParts3D, DBCLS; CC BY-SA 2.1 JP): femur gövdenin içinde anatomik yerinde.
Gövdeye her yaşa uygun olsun diye sitenin lacivertinde spor şortu giydirildi.
popup2.py'nin sayfa dokuları, femur kesiti, yazı katmanı ve ses kodunu kullanır.
Kullanım: python popup3.py <ffmpeg> <çıktı.mp4> [--kare]
"""
import math, os, subprocess, sys, wave
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from skimage import filters

FF, OUT = sys.argv[1], sys.argv[2]
B = os.path.dirname(os.path.abspath(__file__))
_kaynak = open(os.path.join(B, "popup2.py")).read()
_bas = _kaynak.split("# ---------------- sahne ----------------")[0]
_bas = _bas.replace('fm = fm.smooth_taubin(n_iter=150, pass_band=0.008).subdivide(1, "loop").smooth_taubin(n_iter=60, pass_band=0.02)',
                    'fm = fm.smooth_taubin(n_iter=150, pass_band=0.008).subdivide(1, "loop").smooth_taubin(n_iter=60, pass_band=0.02)\nORIG = fm.points.copy()')
exec(_bas.split('FF, OUT = sys.argv[1], sys.argv[2]')[1].replace('B = os.path.dirname(os.path.abspath(__file__))', ''))
exec("def yogunluk" + _kaynak.split("def yogunluk")[1].split("# masaya düşen yeni kâğıtlar")[0])
exec("# ---------------- yazı katmanı" + _kaynak.split("# ---------------- yazı katmanı")[1].split('if __name__ == "__main__":')[0])

# ---------------- hizalı çerçeveye gövde ----------------
A = fm.points.copy()
ma, mo = A.mean(0), ORIG.mean(0); Ac, Oc = A - ma, ORIG - mo
U, S_, Vt = np.linalg.svd(Oc.T @ Ac / len(A)); Dm = np.eye(3); Dm[2, 2] = np.sign(np.linalg.det(U @ Vt))
Rr = U @ Dm @ Vt; olc = np.trace(np.diag(S_) @ Dm) / (Ac ** 2).sum(1).mean()
def hizala(m):
    m = m.copy(); m.points = ((m.points - mo) @ Rr) / olc + ma; return m
_govde_dosya = os.path.join(B, "_govde_v3.vtp"); _sort_dosya = os.path.join(B, "_sort_v3.vtp")
if os.path.exists(_govde_dosya):
    BEDEN = pv.read(_govde_dosya); SORT = pv.read(_sort_dosya)
else:
    sk = pv.read(os.path.join(B, "skin.stl")).clean().decimate(0.88)
    P = sk.points
    def kabuk(mask, sis=6.0):
        pts = P[mask]
        h = pv.PolyData(pts).delaunay_3d().extract_surface(algorithm="dataset_surface").triangulate()
        h = h.subdivide(2, "linear").smooth_taubin(n_iter=80, pass_band=0.05)
        c = pts.mean(0); h.points = h.points + (h.points - c) / np.linalg.norm(h.points - c, axis=1)[:, None] * sis
        return h
    sort = kabuk((P[:, 2] > 770) & (P[:, 2] < 935) & (np.abs(P[:, 0]) < 200)).append_polydata(
        kabuk((P[:, 2] > 690) & (P[:, 2] < 830) & (P[:, 0] < -8) & (P[:, 0] > -200)),
        kabuk((P[:, 2] > 690) & (P[:, 2] < 830) & (P[:, 0] > 8) & (P[:, 0] < 200)),
        kabuk((P[:, 2] > 680) & (P[:, 2] < 800) & (np.abs(P[:, 0]) < 55), 7.0))
    BEDEN = hizala(sk).compute_normals(); SORT = hizala(sort).compute_normals()
    BEDEN.save(_govde_dosya); SORT.save(_sort_dosya)

# gövdeyi kameraya (-y) döndür: önü hizalı çerçevede nereye bakıyor?
_ileri = np.array([0, -1.0, 0]) @ Rr; _ileri /= np.linalg.norm(_ileri[:2])
TETA0 = math.degrees(math.atan2(-1, 0) - math.atan2(_ileri[1], _ileri[0]))      # gövdeye uygulanacak z dönüşü
GB = BEDEN.bounds
C = np.array([(GB[0] + GB[1]) / 2, (GB[2] + GB[3]) / 2, 0.0])
def rz(m, aci, merkez):
    return m.rotate_z(aci, point=tuple(merkez), inplace=False)
BEDEN = rz(BEDEN, TETA0, C); SORT = rz(SORT, TETA0, C)
GB = BEDEN.bounds; ZEMIN = GB[4]
DISARI = np.array([0.0, -680.0, 0.0])          # femurun gövde önündeki sahne yeri

# ---------------- stüdyo ----------------
SS = 1.5
pl = pv.Plotter(off_screen=True, window_size=(int(W * SS), int(H * SS)))
pl.set_background("#080b12")
def tex(arr):
    t = pv.Texture(arr); t.interpolate = True; t.mipmap = True; return t
pl.add_mesh(pv.Plane(center=(0, 200, ZEMIN), direction=(0, 0, 1), i_size=6000, j_size=6000), color="#141923", ambient=0.15, diffuse=0.75, specular=0.25, specular_power=30)
DUVAR_Y = GB[3] + 520
pl.add_mesh(pv.Plane(center=(0, DUVAR_Y, ZEMIN + 1200), direction=(0, -1, 0), i_size=6000, j_size=2400), color="#131c2b", ambient=0.12, diffuse=0.7)
A_GOVDE = pl.add_mesh(BEDEN, color="#d8cebf", ambient=0.16, diffuse=0.82, specular=0.18, specular_power=18, smooth_shading=True)
A_SORT = pl.add_mesh(SORT, color="#20395C", ambient=0.16, diffuse=0.8, specular=0.25, specular_power=25, smooth_shading=True)
# duvardaki çerçeveli makaleler (soluk)
CERCEVE = []
for i, (sx, sayfa) in enumerate(((-520, SAYFA1), (0, SAYFA2), (520, SAYFA3))):
    z0 = ZEMIN + 880; w, h = 300, 400
    q = pv.PolyData(np.array([(sx - w / 2, DUVAR_Y - 6, z0), (sx + w / 2, DUVAR_Y - 6, z0), (sx + w / 2, DUVAR_Y - 6, z0 + h), (sx - w / 2, DUVAR_Y - 6, z0 + h)], float), faces=[4, 0, 1, 2, 3])
    q.active_texture_coordinates = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], np.float32)
    pl.add_mesh(pv.Box(bounds=(sx - w / 2 - 14, sx + w / 2 + 14, DUVAR_Y - 5, DUVAR_Y, z0 - 14, z0 + h + 14)), color="#2a1a12", ambient=0.15)
    CERCEVE.append(pl.add_mesh(q, texture=tex(sayfa), ambient=0.08, diffuse=0.32))
# femur parçaları
A_ARKA = pl.add_mesh(ARKA, color="#efe3c8", ambient=0.22, diffuse=0.85, specular=0.3, specular_power=22, smooth_shading=True)
A_ON = pl.add_mesh(ON, color="#efe3c8", ambient=0.22, diffuse=0.85, specular=0.3, specular_power=22, smooth_shading=True)
A_KAP = pl.add_mesh(KAPAK, texture=doku(0.11), ambient=0.45, diffuse=0.6)
for a in (A_ARKA, A_ON, A_KAP): a.SetOrigin(*C)
pl.remove_all_lights()
pl.add_light(pv.Light(position=(-700, -1300, ZEMIN + 1900), focal_point=(0, -200, ZEMIN + 700), color="#ffe3bd", intensity=1.15,
                      positional=True, cone_angle=38, exponent=4, attenuation_values=(1, 0, 0)))          # anahtar: sıcak spot
pl.add_light(pv.Light(position=(900, DUVAR_Y - 100, ZEMIN + 1500), focal_point=(0, 0, ZEMIN + 800), color="#8fb0ff", intensity=0.55))   # arka kenar ışığı
pl.add_light(pv.Light(position=(400, -1500, ZEMIN + 600), focal_point=(0, -300, ZEMIN + 700), color="#fff0e0", intensity=0.22))         # dolgu
pl.enable_shadows()

# ---------------- zaman çizelgesi ----------------
CIKIS = (2.7, 3.45)
def femur_poz(t):
    """(z açısı, konum) — içeride TETA0/0, dışarıda 0/DISARI."""
    u = (t - CIKIS[0]) / (CIKIS[1] - CIKIS[0])
    if u <= 0: return TETA0, np.zeros(3)
    u = min(1.0, u); k = 1 - (1 - u) ** 3            # ani çıkış, yumuşak duruş
    tasma = math.sin(min(1, u) * math.pi) * 0.06
    return lerp(TETA0, 0, k), DISARI * (k + tasma) + np.array([0, 0, math.sin(u * math.pi) * 60])

def kamera_ham(t):
    D = DISARI
    if t < 2.7:   # tüm beden -> uyluğa yaklaş
        u = ar(t, 0, 2.7)
        return np.array([lerp(380, 120, u), lerp(-2900, -1500, u), lerp(ZEMIN + 1200, 260, u)]), np.array([lerp(0, -60, u), 0, lerp(ZEMIN + 820, 170, u)])
    if t < 3.9:   # çıkış: geri çekil, kemiği karşıla
        u = ar(t, 2.7, 3.7)
        return np.array([lerp(120, -60, u), lerp(-1500, D[1] - 700, u), lerp(260, 250 + D[2], u)]), np.array([lerp(-60, 0, u), lerp(0, D[1], u), lerp(170, 168 + D[2], u)])
    def yor(a, b, a0, a1, r, z, oz):
        u = ar(t, a, b); g = math.radians(lerp(a0, a1, u))
        return D + np.array([math.sin(g) * r, -math.cos(g) * r, z]), D + np.array([0, 0, oz])
    if t < 10.6: return yor(3.9, 10.6, -6, 14, lerp(700, 680, ar(t, 3.9, 5.2)), 250, 168)
    if t < 17.2: return yor(10.6, 17.2, 14, -8, 680, 250, 168)
    return yor(17.2, 21.5, -8, 8, 670, 250, 168)
def _el(t, g):
    return np.array([math.sin(t * 1.3) + 0.5 * math.sin(t * 2.9 + 1), math.sin(t * 1.1 + 2) + 0.4 * math.sin(t * 3.7), 0.6 * math.sin(t * 1.7 + 4)]) * g

def ekrana(p):
    q = np.array(p, float) + DISARI                  # etiketler femur yerel koordinatında verilir
    r = pl.renderer; r.SetWorldPoint(q[0], q[1], q[2], 1.0); r.WorldToDisplay()
    x, y, _ = r.GetDisplayPoint(); return x / SS, H - y / SS

def kare(fr):
    t = fr / FPS
    aci, poz = femur_poz(t)
    ay = ar(t, 3.9, 5.2)
    s = 1 - 0.03 * vurus(t)
    for a in (A_ARKA, A_ON, A_KAP):
        a.SetOrientation(0, 0, aci); a.SetScale(1, 1, s)
    A_ARKA.SetPosition(*poz); A_KAP.SetPosition(*poz)
    A_ON.SetPosition(*(poz + np.array([0, -lerp(0, 240, ay), lerp(0, 50, ay)]))); A_ON.SetVisibility(ay < 0.98)
    A_KAP.SetVisibility(t >= 3.9); A_KAP.texture = doku(yogunluk(t))
    sonuk = ar(t, 3.3, 4.6)                          # çıkıştan sonra beden arka planda söner
    A_GOVDE.prop.diffuse = lerp(0.82, 0.42, sonuk); A_GOVDE.prop.ambient = lerp(0.16, 0.08, sonuk)
    A_SORT.prop.diffuse = lerp(0.8, 0.45, sonuk)
    # duvardaki makaleler: sırası gelen hafifçe aydınlanır
    for i, (a, b) in enumerate(((0.3, 9.6), (10.0, 16.2), (16.6, 21.0))):
        parla = min(1, max(0, (t - a) * 2), max(0, (b - t) * 2)) if a <= t < b else 0
        CERCEVE[i].prop.diffuse = 0.32 + 0.4 * parla; CERCEVE[i].prop.ambient = 0.08 + 0.12 * parla
    # haplar ve oklar femurun sahne yerine taşınır
    p1, p2 = hap_mesh(t)
    if p1 and t < 10.0:
        pl.add_mesh((p1[0].append_polydata(*p1[1:]) if len(p1) > 1 else p1[0]).translate(DISARI, inplace=False), name="hap1", color="#b8403f", ambient=0.25, specular=0.6, specular_power=30, smooth_shading=True)
        pl.add_mesh((p2[0].append_polydata(*p2[1:]) if len(p2) > 1 else p2[0]).translate(DISARI, inplace=False), name="hap2", color="#f4ead6", ambient=0.25, specular=0.6, specular_power=30, smooth_shading=True)
    else:
        pl.remove_actor("hap1"); pl.remove_actor("hap2")
    om = ok_mesh(t)
    if om is not None: pl.add_mesh(om.translate(DISARI, inplace=False), name="ok", color=KIREMIT_A, ambient=0.3, specular=0.4, smooth_shading=True)
    else: pl.remove_actor("ok")
    kp, ko = kamera_ham(t); kp = kp + _el(t, 2.0); ko = ko + _el(t + 7, 0.7)
    v = vurus(t); sars = np.array([2.5, -2.5, 1.5]) * v * (1 if fr % 2 else -1)
    if CIKIS[0] + 0.15 <= t < CIKIS[0] + 0.5: sars = sars + np.array([5, -3, 4]) * (1 if fr % 2 else -1) * (1 - (t - CIKIS[0] - 0.15) / 0.35)
    pl.camera_position = [tuple(kp + sars), tuple(ko + sars), (0, 0, 1)]; pl.camera.view_angle = 40
    pl.renderer.ResetCameraClippingRange(); pl.render()
    ham = pl.screenshot(return_img=True)
    img = Image.fromarray(odak_bulanikligi(ham, pl.get_image_depth(fill_value=None), np.linalg.norm(ko - kp)))
    img = renk_tonu(img.resize((W, H), Image.LANCZOS), fr)
    # çıkış anında hafif ışık patlaması
    if CIKIS[0] + 0.2 <= t < CIKIS[0] + 0.55:
        g = 1 - abs(t - (CIKIS[0] + 0.32)) / 0.23
        img = Image.blend(img, Image.new("RGB", img.size, (255, 240, 220)), max(0, 0.35 * g))
    return yazilar(img.convert("RGBA"), t)

def odak_bulanikligi(rgb, derinlik, odak_mesafe):
    d = np.abs(np.nan_to_num(derinlik, nan=1e5))
    if d.shape != rgb.shape[:2]: d = np.array(Image.fromarray(d.astype(np.float32)).resize((rgb.shape[1], rgb.shape[0])))
    fark = np.clip((d - odak_mesafe) / (odak_mesafe * 0.8), 0, 1) ** 1.1 + np.clip((odak_mesafe - d) / (odak_mesafe * 0.5), 0, 1) * 0.6
    im = Image.fromarray(rgb)
    b1 = np.asarray(im.filter(ImageFilter.GaussianBlur(5 * SS))).astype(np.float32)
    b2 = np.asarray(im.filter(ImageFilter.GaussianBlur(13 * SS))).astype(np.float32)
    a = np.clip(fark, 0, 1)[..., None]; o = rgb.astype(np.float32)
    out = np.where(a < 0.5, o * (1 - a * 2) + b1 * (a * 2), b1 * (1 - (a - 0.5) * 2) + b2 * ((a - 0.5) * 2))
    return np.clip(out, 0, 255).astype(np.uint8)
_YX = np.linspace(-1, 1, W)[None, :]; _YY = np.linspace(-1, 1, H)[:, None]
VINYET = (1 - 0.42 * np.clip((_YX ** 2 * 0.9 + _YY ** 2 * 0.55) - 0.15, 0, 1))[..., None]
def renk_tonu(img, fr):
    a = np.asarray(img).astype(np.float32) / 255.0
    a = (a * VINYET) ** 0.95; a[..., 0] *= 1.02; a[..., 2] *= 0.98
    gren = np.random.default_rng(fr).normal(0, 0.008, a.shape[:2])[..., None]
    return Image.fromarray(np.clip((a + gren) * 255, 0, 255).astype(np.uint8))

# ses: popup2 sesine çıkış "vuuş"u eklenir
_eski_ses = ses_yap
def ses_yap(yol):
    _eski_ses(yol)
    with wave.open(yol, "rb") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32767
    n = int(0.9 * SR); g = np.random.RandomState(8).uniform(-1, 1, n); y = np.empty(n); s_ = 0.0
    a = np.linspace(0.02, 0.45, n)
    for i in range(n): s_ += a[i] * (g[i] - s_); y[i] = s_
    vu = y * np.sin(np.linspace(0, np.pi, n)) ** 2 * 1.2
    i0 = int((CIKIS[0] - 0.35) * SR); x[i0:i0 + n] += vu[:len(x) - i0]
    tt = np.arange(int(0.7 * SR)) / SR; bm = np.sin(2 * np.pi * (60 - 20 * tt) * tt) * np.exp(-tt * 5) * 0.8
    i1 = int((CIKIS[0] + 0.25) * SR); x[i1:i1 + len(bm)] += bm[:len(x) - i1]
    x /= np.max(np.abs(x)) / 0.9
    with wave.open(yol, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if "--kare" in sys.argv:
        for s in (0.5, 2.2, 2.95, 3.3, 4.6, 7.5, 10.5, 13.0, 17.1, 19.5):
            kare(int(s * FPS)).save(os.path.join(B, "_g%04.1f.png" % s))
        sys.exit()
    wav = os.path.join(B, "_ses_v3.wav"); ses_yap(wav)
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
