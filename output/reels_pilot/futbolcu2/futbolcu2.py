"""Futbolcu hikâyesi v2: koşan oyuncu + arkadan kayarak gelen rakip, ağır çekim darbe, daha yavaş anlatım (50 sn).

futbolcu.py'nin tibia/kesit/çivi/manşon kurulumunu ve yazı/ton yardımcılarını kullanır; sahne ve zaman çizelgesi yeni.
Pozlama: deri modeli orijinal koordinatta, eklemler iskeletten (kalça, diz, omuz) — doğrusal harmanlı iskelet bükme.
Kullanım: python futbolcu2.py <ffmpeg> <çıktı.mp4> [--kare]
"""
import glob, math, os, subprocess, sys, wave
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from skimage import filters
IMZA = open(os.path.expanduser("~/.reels_imza")).read().strip() if os.path.exists(os.path.expanduser("~/.reels_imza")) else ""  # kanal imzasi depoda tutulmaz

FF, OUT = sys.argv[1], sys.argv[2]
_kaynak = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "futbolcu.py")).read()
_govde = _kaynak.split("FF, OUT = sys.argv[1], sys.argv[2]")[1]
exec(_govde.split("# ---------------- stadyum ----------------")[0])
exec("def odak" + _govde.split("def odak")[1].split("# ---------------- ses")[0])
SURE = 50.0; N = int(SURE * FPS)

# ---------------- dönüşüm: orijinal -> sahne ----------------
_ta = math.radians(TETA0); _RZ = np.array([[math.cos(_ta), -math.sin(_ta), 0], [math.sin(_ta), math.cos(_ta), 0], [0, 0, 1]])
def S(p):
    q = ((np.asarray(p, float) - mo) @ Rr) / olc + ma
    return (q - C) @ _RZ.T + C
J = dict(zip(("kalcaR", "kalcaL", "dizR", "dizL", "bilekR", "bilekL", "omuzR", "omuzL", "dirsekR", "dirsekL"), np.load(os.path.join(B, "_eklemler.npy"))))
PELVIS = (J["kalcaR"] + J["kalcaL"]) / 2

# ---------------- poz: doğrusal harmanlı bükme (orijinal koordinat, ön = -y) ----------------
def _ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def rot_x(p, c, a):
    ca, sa = math.cos(a), math.sin(a); q = p - c
    return np.c_[q[:, 0], q[:, 1] * ca - q[:, 2] * sa, q[:, 1] * sa + q[:, 2] * ca] + c
class Poz:
    def __init__(self, P):
        self.P = P.copy(); x, z = P[:, 0], P[:, 2]; ax = np.abs(x)
        bacak = (ax < 205) & (z < 900)
        self.solB = bacak & (x > 0); self.sagB = bacak & (x <= 0)
        self.w_kalca = _ss((860 - z) / 110)                       # uyluk üstünde yumuşak geçiş
        self.w_diz = _ss((470 - z) / 80)
        kol = (ax >= 172) & (z > 640) & (z < 1440)
        self.solK = kol & (x > 0); self.sagK = kol & (x <= 0)
        self.w_omuz = _ss((1400 - z) / 70)
    def uygula(self, kalca=(0, 0), diz=(0, 0), omuz=(0, 0)):
        """açılar radyan, (sağ, sol). negatif = öne (−y)."""
        P = self.P.copy()
        for i, (m, kj, dj) in enumerate(((self.sagB, J["kalcaR"], J["dizR"]), (self.solB, J["kalcaL"], J["dizL"]))):
            if not m.any(): continue
            q = P[m]
            if abs(diz[i]) > 1e-4:
                wd = self.w_diz[m][:, None]; q = q + wd * (rot_x(q, dj, diz[i]) - q)
            if abs(kalca[i]) > 1e-4:
                wk = self.w_kalca[m][:, None]; q = q + wk * (rot_x(q, kj, kalca[i]) - q)
            P[m] = q
        for i, (m, oj) in enumerate(((self.sagK, J["omuzR"]), (self.solK, J["omuzL"]))):
            if m.any() and abs(omuz[i]) > 1e-4:
                q = P[m]; w = self.w_omuz[m][:, None]; P[m] = q + w * (rot_x(q, oj, omuz[i]) - q)
        return P

def forma_rakip(m):
    p = m.points; x, z = p[:, 0], p[:, 2]; ax = np.abs(x)
    renk = np.tile(np.array([188, 160, 132], np.uint8), (len(p), 1))
    kir = (140, 69, 38); gece = (40, 40, 44); krem = (233, 226, 210)
    renk[z < 72] = (230, 230, 228)                                            # beyaz krampon
    renk[(z >= 72) & (z < 400) & (ax < 200)] = gece
    renk[(z >= 690) & (z < 930) & (ax < 205)] = gece
    renk[((z >= 930) & (z < 1405) & (ax < 195)) | ((z >= 1150) & (z < 1405) & (ax >= 170))] = kir
    renk[(z >= 1385) & (z < 1405) & (ax < 70)] = krem
    m = m.copy(); m["forma"] = renk; return m
_ham = pv.read(os.path.join(B, "_deri_temiz.vtp"))
KURBAN_O = forma_renkleri(_ham); RAKIP_O = forma_rakip(_ham)
POZ_K = Poz(KURBAN_O.points); POZ_R = Poz(RAKIP_O.points)

# ---------------- zaman: ağır çekim ----------------
DARBE = 6.8                       # video saniyesi (temas)
def tau(t):                        # hikâye zamanı: 5.6-6.8 arası 0.3x, 6.8-7.4 donma
    if t < 5.6: return t
    if t < DARBE: return 5.6 + (t - 5.6) * 0.3
    return 5.6 + (DARBE - 5.6) * 0.3 + min(t - DARBE, 0.6) * 0.08
TAU_D = tau(DARBE)
HIZ = 850.0                        # mm/sn (kameraya doğru koşu; ağır çekimle birlikte okunaklı)
def kurban_ofset(tt): return np.array([0.0, HIZ * max(0.0, TAU_D - tt), 0.0])
def kurban_poz(tt):
    """koşu: yürüme döngüsü, darbe yaklaştıkça sıfıra iner."""
    genlik = 1 - _ss((tt - (TAU_D - 0.7)) / 0.7)
    f = 1.6 * 2 * math.pi * tt
    s = math.sin(f)
    kal = (math.radians(30) * s * genlik, -math.radians(30) * s * genlik)
    diz = (math.radians(55) * max(0, -math.cos(f)) * genlik, math.radians(55) * max(0, math.cos(f)) * genlik)
    om = (-math.radians(26) * s * genlik, math.radians(26) * s * genlik)
    P = POZ_K.uygula(kal, diz, om)
    P = P + kurban_ofset(tt) + np.array([0, 0, 14 * abs(math.cos(f)) * genlik])
    return P
# rakip: arkaya yaslanmış kayma; sol bacak (öndeki) uzanır, sağ diz bükük
_R_POZ = POZ_R.uygula(kalca=(math.radians(-5), math.radians(-28)), diz=(math.radians(95), 0.0), omuz=(math.radians(-20), math.radians(35)))
_R_POZ = rot_x(_R_POZ, PELVIS, math.radians(-62))
_R_POZ[:, 2] -= _R_POZ[:, 2].min() - 4
_ayak_m = POZ_R.solB & (RAKIP_O.points[:, 2] < 90)
_R_AYAK = _R_POZ[_ayak_m].mean(0)
HEDEF = J["bilekL"] + np.array([0, 85, 0])                                    # kurbanın sol bileğinin arkası
def rakip_P(tt):
    if tt < 3.6: return None
    u = (tt - 3.6) / (TAU_D - 3.6)
    yol = 2600 * (1 - u) ** 1.6 if u < 1 else -260 * min(1, (tt - TAU_D) / 0.4)
    kay = HEDEF - _R_AYAK + np.array([0, yol, 0])
    kay[2] = 0
    return _R_POZ + kay

# ---------------- stadyum (futbolcu.py ile aynı) ----------------
pl = pv.Plotter(off_screen=True, window_size=(int(W * SS), int(H * SS)))
pl.set_background("#05070c")
pl.enable_depth_peeling(10)
exec(("def cim" + _govde.split("def cim")[1].split("A_DERI = pl.add_mesh")[0]).replace("* 4200", "* 9000").replace("i_size=3000, j_size=1300", "i_size=7000, j_size=2600"))
KURBAN = DERI.copy()                                       # sahne koordinatında, formalı
A_DERI = pl.add_mesh(KURBAN, scalars="forma", rgb=True, ambient=0.2, diffuse=0.82, specular=0.2, specular_power=18, smooth_shading=True)
A_CAM = pl.add_mesh(DERI.copy(), color="#a9c8e8", opacity=0.0, ambient=0.3, diffuse=0.55, specular=0.7, specular_power=35, smooth_shading=True)
RAKIP = pv.PolyData(S(RAKIP_O.points), RAKIP_O.faces); RAKIP["forma"] = RAKIP_O["forma"]
A_RAKIP = pl.add_mesh(RAKIP, scalars="forma", rgb=True, ambient=0.2, diffuse=0.82, specular=0.2, specular_power=18, smooth_shading=True)
TOP = pv.Sphere(radius=110 / olc, theta_resolution=40, phi_resolution=30)
_tp = TOP.points; _tr = np.where((np.sin(_tp[:, 0] * 0.35) * np.sin(_tp[:, 1] * 0.35) * np.sin(_tp[:, 2] * 0.35)) > 0.25, 0, 1)
TOP["r"] = np.where(_tr[:, None] == 1, np.array([[238, 238, 232]]), np.array([[30, 32, 38]])).astype(np.uint8)
A_TOP = pl.add_mesh(TOP, scalars="r", rgb=True, ambient=0.25, diffuse=0.8, specular=0.5, specular_power=40, smooth_shading=True)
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
pl.add_light(pv.Light(position=(C[0] - 2600, C[1] + 3500, ZEMIN + 2600), focal_point=(C[0], C[1], ZEMIN + 800), color="#f4f6ff", intensity=0.95))
pl.add_light(pv.Light(position=(C[0] + 2600, C[1] + 3500, ZEMIN + 2600), focal_point=(C[0], C[1], ZEMIN + 800), color="#dfe8ff", intensity=0.7))
pl.add_light(pv.Light(position=(C[0] - 900, C[1] - 1800, ZEMIN + 900), focal_point=(C[0], C[1] - 300, ZEMIN + 500), color="#ffe2bf", intensity=0.65))
pl.add_light(pv.Light(position=(C[0] + 600, C[1] - 2000, ZEMIN + 300), focal_point=(C[0], C[1] - 500, ZEMIN + 300), color="#ffffff", intensity=0.22))

# ---------------- zaman çizelgesi (yavaş) ----------------
KIRIL = 7.9
CIKIS = (9.2, 10.4); ACILIS = (10.6, 11.9)
CIVI = (12.0, 15.6)
EVRE = [(16.2, 21.6), (21.6, 27.2), (27.2, 32.8), (32.8, 37.8)]
DONUS = (37.8, 39.8)
def evre_degerleri(t):
    acik = 1.3 * min(1, max(0, (t - KIRIL) / 0.15)) * (1 - ar(t, 30.0, 33.5))
    pihti = ar(t, 16.2, 18.0) * (1 - ar(t, 22.0, 24.5))
    yumusak = ar(t, 21.8, 24.2) * (1 - ar(t, 27.6, 30.2))
    sert = ar(t, 27.6, 30.2) * (1 - ar(t, 35.0, 37.4))
    sekil = ar(t, 33.0, 37.4)
    civi = ar(t, CIVI[0] + 0.4, CIVI[1])
    return acik, pihti, yumusak, sert, sekil, civi
def tibia_poz(t):
    if t < CIKIS[0]: return TETA0, np.zeros(3), 0.0
    if t < DONUS[0]:
        u = min(1.0, (t - CIKIS[0]) / (CIKIS[1] - CIKIS[0])); k = 1 - (1 - u) ** 3
        return lerp(TETA0, 0, k), DISARI * k + np.array([0, 0, math.sin(u * math.pi) * 60]), k
    u = ar(t, *DONUS); return lerp(0, TETA0, u), DISARI * (1 - u), 1 - u
def rontgen(t): return ar(t, 7.3, 8.4) * (1 - ar(t, 39.0, 40.5))

def kamera(t):
    tt = tau(t)
    kp_o = PELVIS + kurban_ofset(tt)                           # oyuncunun beli (orijinal)
    bel = S(kp_o)
    bacak = tibia_dunya(KM)
    if t < 5.6:        # yan-ön alçak yayın kamerası, oyuncuyu takip
        u = ar(t, 0, 5.6)
        p = S(kp_o + np.array([lerp(2400, 1900, u), lerp(-3600, -2600, u), lerp(-80, -200, u)]))
        return p, bel * 0.85 + S(kp_o + np.array([0, 600 * u, 0])) * 0.15
    if t < 7.3:        # ağır çekim: temas noktasına süzül
        u = ar(t, 5.6, 7.1); hedef = S(J["bilekL"] + np.array([0, 60, 250]))
        p0 = S(kp_o + np.array([1900, -2600, -200])); p1 = S(J["bilekL"] + np.array([1150, -1150, 260]))
        return p0 * (1 - u) + p1 * u, bel * (1 - u) + hedef * u
    if t < 9.2:        # röntgen: bacakta
        hedef = S(J["bilekL"] + np.array([0, 60, 250])); u = ar(t, 7.3, 9.2)
        o = hedef * (1 - u) + (bacak + np.array([0, 0, 60])) * u
        p = S(J["bilekL"] + np.array([1150, -1150, 260])) * (1 - u) + (o + np.array([300, -900, 140])) * u
        return p, o
    D = DISARI; odak_k = D + KM
    if t < 12.0:
        u = ar(t, 9.2, 12.0); hedef = bacak + np.array([0, 0, 60])
        o = hedef * (1 - u) + odak_k * u
        g = math.radians(lerp(18, -22, u)); r = lerp(950, 280, u)
        return o + np.array([math.sin(g) * r, -math.cos(g) * r, lerp(140, 40, u)]), o
    if t < DONUS[0]:
        g = math.radians(lerp(-22, 18, ar(t, 12.0, 37.8)))
        itme = sum(max(0, 1 - abs(t - (a + 1.0)) / 1.3) for a, _ in EVRE) * 16
        r = 280 - itme
        return odak_k + np.array([math.sin(g) * r, -math.cos(g) * r, 40]), odak_k
    u = ar(t, DONUS[0], 42.0)
    bel0 = S(PELVIS)
    o = odak_k * (1 - u) + bel0 * u
    g = math.radians(lerp(18, -10, u)); r = lerp(280, 2300, u)
    return o + np.array([math.sin(g) * r, -math.cos(g) * r, lerp(40, -300, u)]), o

def _el(t, g):
    return np.array([math.sin(t * 1.1) + 0.5 * math.sin(t * 2.3 + 1), math.sin(t * 0.9 + 2) + 0.4 * math.sin(t * 3.1), 0.6 * math.sin(t * 1.5 + 4)]) * g

def kare(fr):
    t = fr / FPS; tt = tau(t)
    # oyuncular
    def _normal(m):
        n = m.compute_normals(cell_normals=False, split_vertices=False, consistent_normals=False, auto_orient_normals=False)
        m.point_data["Normals"] = n.point_data["Normals"]; m.Modified()
    if t < 9.0 or t > DONUS[0]:
        KURBAN.points = S(kurban_poz(tt)); _normal(KURBAN)
    rp = rakip_P(tt)
    A_RAKIP.SetVisibility(rp is not None and t < 9.0)
    if rp is not None and t < 9.0: RAKIP.points = S(rp); _normal(RAKIP)
    top_o = J["bilekL"] + np.array([-40, -260 - 380 * max(0, tt - TAU_D + 0.6), 110 - 71]) + kurban_ofset(tt)
    A_TOP.SetPosition(*(S(top_o) - S(np.zeros(3)) + S(np.zeros(3)))); A_TOP.SetVisibility(t < 9.0 or t > DONUS[1])
    A_TOP.SetOrientation(-tt * 400, 0, 0)
    # tibia ve evreler (futbolcu.py ile aynı mantık)
    aci, poz, disari = tibia_poz(t)
    kirik = t >= KIRIL
    acik, pihti, yumusak, sert, sekil, civi = evre_degerleri(t)
    x = rontgen(t)
    A_DERI.prop.opacity = 1 - x; A_DERI.SetVisibility(x < 0.99)
    A_CAM.prop.opacity = 0.14 * x * (1 - 0.5 * disari); A_CAM.SetVisibility(x > 0.01)
    A_ISK.SetVisibility(x > 0.01); A_ISK.prop.opacity = x; A_ISK.prop.diffuse = lerp(0.8, 0.35, disari)
    fa = 1.6 * min(1, max(0, (t - KIRIL) / 0.12)) * (1 - ar(t, 30.0, 33.5))
    for a, s_ in ((A_FU, 1), (A_FA, -1)):
        a.SetVisibility(x > 0.01); a.prop.opacity = x; a.SetPosition(0, 0, s_ * fa * 0.5)
    A_TAM.SetVisibility(not kirik and x > 0.01)
    for a in PAR.values(): a.SetVisibility(kirik)
    for a in TIBIA: a.SetOrientation(0, 0, aci); a.SetPosition(*poz)
    for a in (A_TAM, *PAR.values()): a.prop.color = "#f6d9a2" if disari < 0.5 else "#efe1c3"
    for ad, s_ in (("au", 1), ("ou", 1), ("aa", -1), ("oa", -1)):
        PAR[ad].SetPosition(*(poz + np.array([0, 0, s_ * acik * 0.5])))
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
    kp, ko = kamera(t); kp = kp + _el(t, 1.4 if t > 9 else 2.6); ko = ko + _el(t + 7, 0.4)
    sars = np.zeros(3)
    if DARBE <= t < DARBE + 0.45: sars = np.array([9, -6, 7]) * (1 if fr % 2 else -1) * (1 - (t - DARBE) / 0.45)
    pl.camera_position = [tuple(kp + sars), tuple(ko + sars), (0, 0, 1)]; pl.camera.view_angle = 36
    pl.renderer.ResetCameraClippingRange(); pl.render()
    ham = pl.screenshot(return_img=True)
    img = Image.fromarray(odak(ham, pl.get_image_depth(fill_value=None), np.linalg.norm(ko - kp)))
    img = ton(img.resize((W, H), Image.LANCZOS), fr, t)
    if 5.6 <= t < DARBE + 0.6:      # ağır çekim: hafif soğuk ton + sinematik şeritler
        g = ar(t, 5.6, 6.0) * (1 - ar(t, DARBE + 0.2, DARBE + 0.6))
        a = np.asarray(img).astype(np.float32); a[..., 2] *= 1 + 0.06 * g; a[..., 0] *= 1 - 0.04 * g
        bant = int(90 * g); a[:bant] *= 0.25; a[H - bant:] *= 0.25
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if DARBE <= t < DARBE + 0.12: img = Image.blend(img, Image.new("RGB", img.size, (255, 250, 245)), 0.22 * (1 - (t - DARBE) / 0.12))
    return yazi_katmani(img.convert("RGBA"), t)

def yazi_katmani(img, t):
    k = Image.new("RGBA", img.size, (0, 0, 0, 0))
    blok(k, t, 0.5, 5.4, "minute 51", "He's sprinting for the ball.", None, RENK["mac"])
    blok(k, t, 5.6, 7.3, "replay", "A tackle from behind.", None, RENK["mac"])
    blok(k, t, 7.6, 11.6, "x-ray", "Shin bone and fibula: broken.", None, RENK["mac"])
    blok(k, t, 12.0, 16.0, "surgery", "A titanium rod goes inside the bone.", "Intramedullary nail: the most studied fix for this break.", RENK["civi"])
    blok(k, t, 16.2, 21.6, "stage 1 · blood clot", "Blood fills the gap and clots.", "Inflammation peaks in 24 hours, mostly done by day 7.", RENK["e1"])
    sayac(k, t, 16.2, 21.6, "time", ("%d h" % int(lerp(0, 24, ar(t, 16.8, 18.8)))) if t < 19.0 else "day %d" % int(lerp(2, 7, ar(t, 19.0, 21.0))), RENK["e1"])
    rozet(k, "Paper 1 · Injury 2011", _alfa(t, 16.4, 19.5))
    blok(k, t, 21.6, 27.2, "stage 2 · soft callus", "Soft cartilage bridges the break.", "Peaks around day 7–9 in animal studies.", RENK["e2"])
    sayac(k, t, 21.6, 27.2, "time", "day %d" % int(lerp(7, 9, ar(t, 22.2, 26.0))), RENK["e2"])
    blok(k, t, 27.2, 32.8, "stage 3 · hard callus", "Vessels grow in. It hardens into bone.", None, RENK["e3"])
    sayac(k, t, 27.2, 32.8, "time", "weeks", RENK["e3"])
    blok(k, t, 32.8, 37.8, "stage 4 · remodeling", "Over months, the bone reshapes itself.", None, RENK["e4"])
    sayac(k, t, 32.8, 37.8, "time", "months", RENK["e4"])
    blok(k, t, 38.0, 46.4, "back on the pitch?", "About 41 weeks on average.", "Athletes with a nail: 88% returned. Range after surgery: 12–54 weeks.", RENK["donus"])
    sayac(k, t, 39.4, 46.4, "week", "%d" % int(lerp(0, 41, ar(t, 39.8, 44.5))), RENK["donus"], y=1380)
    rozet(k, "Paper 2 · Sports Health 2016", _alfa(t, 38.4, 45.8))
    if t >= 46.4:
        u = ar(t, 46.4, 47.2); y0 = int(lerp(H, 0, u))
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

SR = 44100
def nota(m): return 440.0 * 2 ** ((m - 69) / 12)
def ses_yap(yol):
    n = int(SURE * SR); t = np.arange(n) / SR; out = np.zeros(n)
    akorlar = [(0.0, [45, 52, 57, 64]), (5.6, [41, 48, 53, 57]), (16.2, [41, 48, 53, 60]), (27.2, [48, 55, 60, 64]), (38.0, [43, 50, 55, 62]), (44.5, [45, 52, 57, 64])]
    for i, (a, nt) in enumerate(akorlar):
        b = akorlar[i + 1][0] if i + 1 < len(akorlar) else SURE
        zarf = np.clip(np.minimum((t - a + 2.0) / 2.5, (b + 2.0 - t) / 2.5), 0, 1)
        ses = np.zeros(n)
        for m in nt:
            for det in (-0.06, 0.0, 0.07): ses += np.sin(2 * np.pi * nota(m + det) * t + m) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.08 * t + m))
        out += ses * zarf / (len(nt) * 3)
    g = np.random.default_rng(3).standard_normal(n); y = np.empty(n); s = 0.0
    for i in range(n): s += 0.02 * (g[i] - s); y[i] = s
    ugultu = y / (np.abs(y).max() + 1e-9) * (np.clip((5.6 - t) / 0.8, 0, 1) * 1.0 + np.clip((t - 40.0) / 2.0, 0, 1) * np.clip((47.0 - t) / 1.5, 0, 1))
    out = out / (np.abs(out).max() + 1e-9) + ugultu * 0.4
    y = np.empty(n); s = 0.0
    for i in range(n): s += 0.12 * (out[i] - s); y[i] = s
    out = y * np.clip(t / 1.5, 0, 1) * np.clip((SURE - t) / 1.5, 0, 1)
    out /= np.max(np.abs(out)) / 0.5
    with wave.open(yol, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if "--kare" in sys.argv:
        for s in [float(v) for v in os.environ.get("KARELER", "1.0,3.5,5.0,6.2,6.8,7.6,8.6,10.0,13.5,24.0,41.0").split(",")]:
            kare(int(s * FPS)).save(os.path.join(B, "_g2_%05.1f.png" % s))
        sys.exit()
    wav = os.path.join(B, "_ses_futbol2.wav"); ses_yap(wav)
    p = subprocess.Popen([FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow", "-b:v", "16M",
                          "-maxrate", "20M", "-bufsize", "32M", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for fr in range(N):
        p.stdin.write(kare(fr).tobytes())
        if fr % 150 == 0: print("kare", fr, flush=True)
    p.stdin.close(); err = p.stderr.read().decode()[-400:]
    print("ffmpeg:", p.wait(), "" if p.returncode == 0 else err)
