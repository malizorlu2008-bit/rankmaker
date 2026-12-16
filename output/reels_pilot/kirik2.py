"""Kırık iyileşmesi v2 — kemiğin İÇİ: boyuna kesit üzerinde gerçekçi evreler, yan ışık, yakın kamera.

Kullanıcı geri bildirimi (2026-11-28): efektler saçma ve sesini bastırıyor; yazı/ses ani değişiyor;
kırılma ve onarım gerçekçi değil -> kemiğe yaklaş, içini göster, kamera hareketli, yandan güzel ışık.
Evreler (Marsell & Einhorn 2011, PMID 21489527): pıhtı + inflamasyon -> yumuşak (kıkırdak) kallus ->
damarlanma + kireçlenme ile sert kallus -> yeniden şekillenme (korteks ve ilik kanalı geri gelir).
Kesitteki doku çizimi temsilidir (gerçek histoloji değil).
Kullanım: python kirik2.py <ffmpeg> <çıktı.mp4> [--kare]
"""
import glob, math, os, subprocess, sys, wave
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from skimage import filters
IMZA = open(os.path.expanduser("~/.reels_imza")).read().strip() if os.path.exists(os.path.expanduser("~/.reels_imza")) else ""  # kanal imzasi depoda tutulmaz

FF, OUT = sys.argv[1], sys.argv[2]
_k = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kirik.py")).read()
exec(_k.split("FF, OUT = sys.argv[1], sys.argv[2]")[1].split("# ---------------- sahne ----------------")[0])

# ---------------- femur yarıları, kırık hattı ----------------
def jag(x, y=0.0):
    return 3.2 * np.sin(x * 0.55) + 1.8 * np.sin(x * 1.3 + 1.0) + 2.5 * (np.cos(y * 0.7) - 1.0)
ARKA = fm.clip(normal=(0, -1, 0), origin=(0, 0, 0)).extract_surface(algorithm="dataset_surface")
ON = fm.clip(normal=(0, 1, 0), origin=(0, 0, 0)).extract_surface(algorithm="dataset_surface")
def bol(m):
    m = m.copy(); p = m.points; m["s"] = p[:, 2] - KZ - jag(p[:, 0], p[:, 1])
    u = m.clip_scalar(scalars="s", value=0.0, invert=False).extract_surface(algorithm="dataset_surface").compute_normals()
    a = m.clip_scalar(scalars="s", value=0.0, invert=True).extract_surface(algorithm="dataset_surface").compute_normals()
    return u, a
ARKA_U, ARKA_A = bol(ARKA); ON_U, ON_A = bol(ON)
FB = fm.bounds
X0, X1, Z0, Z1 = FB[0] - 2, FB[1] + 2, FB[4] - 2, FB[5] + 2

# ---------------- kesit dokusu: taban (tüm kemik) ----------------
def _alan(x0, x1, z0, z1, tw):
    th = int(tw * (z1 - z0) / (x1 - x0))
    XX, ZZ = np.meshgrid(np.linspace(x0, x1, tw), np.linspace(z1, z0, th))
    D = pv.PolyData(np.c_[XX.ravel(), np.zeros(XX.size), ZZ.ravel()]).compute_implicit_distance(fm)["implicit_distance"].reshape(th, tw)
    return XX, ZZ, D
def _gur(shape, sy, sx, tohum):
    g = filters.gaussian(np.random.default_rng(tohum).standard_normal(shape), sigma=(sy, sx)); return g / g.std()
def _taban_renk(XX, ZZ, D, n1, n2, kal=0.30):
    zn = (ZZ - Z0) / (Z1 - Z0)
    govde = np.clip(np.minimum(zn - 0.17, 0.74 - zn) / 0.08, 0, 1)
    ic = D < 0; der = -D; kab = 1.3 + 3.2 * govde
    kor = ic & (der < kab); ucta = 1 - govde
    sun = ic & ~kor & ((np.abs(n1) < kal * ucta) | (np.abs(n2) < kal * 0.6 * ucta))
    kirmizi = np.array([128, 34, 38]); sari = np.array([222, 176, 96])
    img = np.zeros(D.shape + (4,), np.uint8)
    img[..., :3] = (kirmizi * (1 - govde[..., None]) + sari * govde[..., None]).astype(np.uint8)
    img[..., 3] = np.where(ic, 255, 0)
    img[sun] = (246, 235, 212, 255); img[kor] = (236, 224, 198, 255)
    return img, kor, ic, govde
TX, TZ, TD = _alan(X0, X1, Z0, Z1, 640)
TABAN, _, _, _ = _taban_renk(TX, TZ, TD, _gur(TD.shape, 9, 4, 4), _gur(TD.shape, 4, 9, 5))
def quad(x0, x1, z0, z1, y):
    q = pv.PolyData(np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], float), faces=[4, 0, 1, 2, 3])
    q.active_texture_coordinates = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], np.float32); return q
def tex(arr):
    t = pv.Texture(np.flipud(arr) if arr.ndim == 3 else arr); t.interpolate = True; t.mipmap = True; return t

# ---------------- kesit dokusu: kırık bölgesi (yüksek çözünürlük, evreye göre canlı) ----------------
DX0, DX1 = KM[0] - KR * 3.2, KM[0] + KR * 3.2
DZ0, DZ1 = KZ - KR * 4.6, KZ + KR * 4.6
DXX, DZZ, DD = _alan(DX0, DX1, DZ0, DZ1, 1100)
_D1, _D2 = _gur(DD.shape, 14, 6, 14), _gur(DD.shape, 6, 14, 15)
D_TABAN, D_KOR, D_IC, D_GOV = _taban_renk(DXX, DZZ, DD, _D1, _D2)
D_DZ = DZZ - (KZ + jag(DXX))                                    # kırık hattına dikey uzaklık
_lek = _gur(DD.shape, 2.5, 2.5, 21)                              # pıhtı lekeleri
_hucre = _gur(DD.shape, 1.2, 1.2, 22)                            # kıkırdak hücreleri
_orgu1, _orgu2 = _gur(DD.shape, 5, 2.2, 23), _gur(DD.shape, 2.2, 5, 24)   # örgü kemik (woven bone)
PX = (DX1 - DX0) / DD.shape[1]
CMAX, LMAX = KR * 0.95, KR * 4.0                                 # dış manşonun en kalın hali ve yarı boyu

def _manson(kalinlik, boy):
    """Kemik dışındaki iğ biçimli manşon bölgesi."""
    prof = np.clip(1 - (D_DZ / max(boy, 1e-3)) ** 2, 0, None) * kalinlik
    return (~D_IC) & (DD < prof)

_dok_ob = {}
def bolge_dokusu(acik, pihti, yumusak, sert, sekil):
    """acik: çatlak genişliği (birim); pihti/yumusak/sert/sekil: 0-1 evre ağırlıkları."""
    key = tuple(round(v, 2) for v in (acik, pihti, yumusak, sert, sekil))
    if key in _dok_ob: return _dok_ob[key]
    img = D_TABAN.copy().astype(np.float32)
    def boya(maske, renk, a=1.0):
        if a <= 0 or not maske.any(): return
        r = np.asarray(renk, np.float32)
        img[maske, :3] = img[maske, :3] * (1 - a) + r[..., :3] * a if r.ndim == 1 else img[maske, :3] * (1 - a) + r[maske][:, :3] * a
        img[maske, 3] = np.maximum(img[maske, 3], 255 * a)
    # 1) çatlak: kemik içinde ince boşluk (korteks kopuk)
    catlak = D_IC & (np.abs(D_DZ) < acik)
    # 2) pıhtı: çatlak + ilik kanalında kırık çevresi + kemik dışında ince tabaka
    p_ic = D_IC & ~D_KOR & (np.abs(D_DZ) < KR * 1.6)
    p_dis = _manson(KR * 0.55, KR * 2.0)
    pihti_renk = np.zeros(DD.shape + (3,), np.float32)
    pihti_renk[...] = (118, 22, 28); koyu = _lek > 0.9; pihti_renk[koyu] = (78, 12, 18)
    pihti_renk[_lek < -1.1] = (150, 40, 44)
    # 3) yumuşak kallus: dış manşon + çatlak + kanal içi; kıkırdak hücreleri (soluk mavi-beyaz, nokta dokulu)
    y_kal, y_boy = KR * 0.95 * yumusak, KR * 4.0
    y_bolge = _manson(y_kal, y_boy) | (catlak if yumusak > 0.3 else np.zeros_like(catlak)) | (D_IC & ~D_KOR & (np.abs(D_DZ) < KR * 1.3 * yumusak))
    kik = np.zeros(DD.shape + (3,), np.float32); kik[...] = (206, 222, 228)
    hucre = (_hucre > 1.35); kik[hucre] = (150, 178, 196)
    # 4) sert kallus: örgü kemik (krem ağ) + aralarda kırmızı ilik
    s_kal = KR * 0.95 * (1 - 0.85 * sekil)
    s_bolge = _manson(s_kal, KR * 4.0 * (1 - 0.35 * sekil)) | (D_IC & ~D_KOR & (np.abs(D_DZ) < KR * 1.3 * (1 - sekil)))
    orgu = np.zeros(DD.shape + (3,), np.float32); orgu[...] = (150, 52, 52)
    ag = (np.abs(_orgu1) < 0.32) | (np.abs(_orgu2) < 0.24); orgu[ag] = (238, 224, 196)
    # katmanlama
    boya(catlak & (pihti < 0.05) & (yumusak < 0.05) & (sert < 0.05), (40, 10, 12), 1.0)
    if pihti > 0: boya(catlak | p_ic | p_dis, pihti_renk, pihti)
    if yumusak > 0: boya(y_bolge, kik, yumusak)
    if sert > 0: boya(s_bolge | (catlak & (sert > 0.3)), orgu, sert)
    # 5) yeniden şekillenme: çatlak korteks rengine döner, kanal ilik rengine
    if sekil > 0:
        k_geri = catlak & D_KOR | (D_IC & (np.abs(D_DZ) < acik + 1) & (-DD < 1.3 + 3.2 * D_GOV))
        boya(k_geri, (236, 224, 198), sekil)
        kanal = D_IC & ~D_KOR & (np.abs(D_DZ) < KR * 1.3)
        boya(kanal, D_TABAN.astype(np.float32), ar(sekil, 0.4, 1.0))
    out = np.clip(img, 0, 255).astype(np.uint8)
    _dok_ob[key] = out
    return out

# ---------------- 3D manşon (arka yarı, kırık çevresi) ----------------
_KN = ARKA.compute_normals(auto_orient_normals=True)
_KP = _KN.points; _KNO = _KN["Normals"]
_yak = np.abs(_KP[:, 2] - KZ) < LMAX * 1.05
MANSON_TABAN = _KN.extract_points(_yak, adjacent_cells=False).extract_surface(algorithm="dataset_surface").clean() \
    .compute_normals(auto_orient_normals=True, split_vertices=False)
_MP, _MN = MANSON_TABAN.points.copy(), np.asarray(MANSON_TABAN.point_data["Normals"]).copy()
_mrng = np.random.default_rng(31)
_MGUR = np.sin(_MP[:, 0] * 0.9 + 1) * np.sin(_MP[:, 2] * 0.6) + 0.5 * np.sin(_MP[:, 1] * 1.7 + _MP[:, 2] * 1.1)
def manson_mesh(kalinlik, boy, puruz):
    if kalinlik < 0.2: return None
    dz = _MP[:, 2] - (KZ + jag(_MP[:, 0], _MP[:, 1]))
    prof = np.clip(1 - (dz / boy) ** 2, 0, None) * kalinlik
    m = MANSON_TABAN.copy(); m.points = _MP + _MN * (prof + puruz * _MGUR * (prof > 0.05))[:, None] + _MN * 0.05
    keep = prof > 0.15
    if keep.sum() < 50: return None
    return m.extract_points(keep, adjacent_cells=False).extract_surface(algorithm="dataset_surface").compute_normals(auto_orient_normals=True)

# ---------------- sahne ----------------
pl = pv.Plotter(off_screen=True, window_size=(int(W * SS), int(H * SS)))
pl.set_background("#06080d")
pl.enable_depth_peeling(10)
pl.add_mesh(pv.Disc(center=(C[0], C[1], ZEMIN), inner=0, outer=2400, c_res=80), color="#0f131b", ambient=0.2, diffuse=0.7, specular=0.2)
DUVAR_Y = GB[3] + 600
pl.add_mesh(pv.Plane(center=(0, DUVAR_Y, ZEMIN + 1200), direction=(0, -1, 0), i_size=6000, j_size=2600), color="#101825", ambient=0.12, diffuse=0.7)
CERCEVE = []
for i, (sx, sayfa) in enumerate(((-430, SAYFALAR[0]), (430, SAYFALAR[1]))):
    z0 = ZEMIN + 900; w, h = 300, 400
    pl.add_mesh(pv.Box(bounds=(sx - w / 2 - 14, sx + w / 2 + 14, DUVAR_Y - 5, DUVAR_Y, z0 - 14, z0 + h + 14)), color="#24170f", ambient=0.15)
    CERCEVE.append(pl.add_mesh(quad(sx - w / 2, sx + w / 2, z0, z0 + h, DUVAR_Y - 6), texture=tex(np.flipud(sayfa)), ambient=0.07, diffuse=0.3))
A_ISK = pl.add_mesh(ISK, color="#e7dcc6", ambient=0.18, diffuse=0.8, specular=0.25, specular_power=20, smooth_shading=True)
A_DERI = pl.add_mesh(DERI, color="#a9c8e8", opacity=0.14, ambient=0.3, diffuse=0.55, specular=0.7, specular_power=35, smooth_shading=True)
KEMIK = dict(color="#efe1c3", ambient=0.22, diffuse=0.85, specular=0.35, specular_power=28, smooth_shading=True)
A_TAM = pl.add_mesh(FEMUR_TAM, **KEMIK)
PARCALAR = {ad: pl.add_mesh(m, **KEMIK) for ad, m in (("au", ARKA_U), ("aa", ARKA_A), ("ou", ON_U), ("oa", ON_A))}
for a in PARCALAR.values():
    a.backface_prop = pv.Property(color="#a38c6c", ambient=0.35, diffuse=0.6)      # iç duvar: gölgede kemik
A_TABAN = pl.add_mesh(quad(X0, X1, Z0, Z1, -0.25), texture=tex(TABAN), ambient=0.55, diffuse=0.55)
A_BOLGE = pl.add_mesh(quad(DX0, DX1, DZ0, DZ1, -0.4), texture=tex(bolge_dokusu(0, 0, 0, 0, 0)), ambient=0.55, diffuse=0.55)
HEPSI = [A_TAM, A_TABAN, A_BOLGE] + list(PARCALAR.values())
for a in HEPSI: a.SetOrigin(*C)
pl.remove_all_lights()
ANAHTAR = pv.Light(position=(-900, -900, ZEMIN + 1500), focal_point=(0, -300, ZEMIN + 700), color="#ffdcb0", intensity=0.95,
                   positional=True, cone_angle=45, exponent=2, attenuation_values=(1, 0, 0))
KONTUR = pv.Light(position=(900, 500, 400), focal_point=(0, -700, 150), color="#9cc0ff", intensity=0.9)   # yan/arka kontur ışığı
DOLGU = pv.Light(position=(200, -1800, 300), focal_point=(0, -700, 150), color="#fff2e6", intensity=0.28)
for l in (ANAHTAR, KONTUR, DOLGU): pl.add_light(l)

# ---------------- zaman çizelgesi (anlatımla hizalı) ----------------
CIKIS = (2.8, 3.6)
KIRILMA = 4.9
ACILIS = (5.5, 6.9)                       # ön yarı kayar, iç görünür
EVRE = [(7.0, 11.4), (11.4, 16.1), (16.1, 20.9), (20.9, 26.0)]
def evre_degerleri(t):
    acik = 1.4 * min(1, max(0, (t - KIRILMA) / 0.15)) * (1 - ar(t, 18.0, 22.0))
    pihti = ar(t, 7.0, 8.6) * (1 - ar(t, 12.0, 14.5))
    yumusak = ar(t, 11.6, 14.0) * (1 - ar(t, 16.4, 19.0))
    sert = ar(t, 16.4, 19.0) * (1 - ar(t, 24.0, 25.8))
    sekil = ar(t, 21.2, 25.5)
    return acik, pihti, yumusak, sert, sekil
def femur_poz(t):
    u = (t - CIKIS[0]) / (CIKIS[1] - CIKIS[0])
    if u <= 0: return TETA0, np.zeros(3)
    u = min(1.0, u); k = 1 - (1 - u) ** 3
    return lerp(TETA0, 0, k), DISARI * k + np.array([0, 0, math.sin(u * math.pi) * 70])

def kamera(t):
    D = DISARI; odak_k = D + KM
    if t < 2.8:
        u = ar(t, 0, 2.8)
        return np.array([lerp(500, 160, u), lerp(-3100, -1650, u), lerp(ZEMIN + 1300, 300, u)]), np.array([lerp(0, -40, u), 0, lerp(ZEMIN + 850, 160, u)])
    if t < 4.6:
        u = ar(t, 2.8, 4.4)
        return np.array([lerp(160, -40, u), lerp(-1650, D[1] - 640, u), lerp(300, 260 + D[2], u)]), np.array([lerp(-40, 0, u), lerp(0, D[1], u), lerp(160, 150 + D[2], u)])
    # kırılma ve sonrası: kırık bölgesine yaklaş, yavaş yörünge (sol-önden sağ-öne), evre başlarında hafif itme
    u = ar(t, 4.6, 7.0)
    g = math.radians(lerp(-24, 18, ar(t, 6.0, 26.0)))
    itme = sum(max(0, 1 - abs(t - (a + 0.9)) / 1.1) for a, _ in EVRE) * 18
    r = lerp(640, 250, u) - itme
    if t > 26.0: r = lerp(250, 640, ar(t, 26.0, 28.4))
    hedef = np.array([0, 0, 150 + D[2]]) + D * np.array([1, 1, 0])
    odak_n = hedef * (1 - u) + odak_k * u
    if t > 26.0: odak_n = odak_k * (1 - ar(t, 26, 28.4)) + hedef * ar(t, 26, 28.4)
    yuk = lerp(110, 40, u) if t <= 26 else lerp(40, 110, ar(t, 26, 28.4))
    return odak_n + np.array([math.sin(g) * r, -math.cos(g) * r, yuk]), odak_n
def _el(t, g):
    return np.array([math.sin(t * 1.1) + 0.5 * math.sin(t * 2.3 + 1), math.sin(t * 0.9 + 2) + 0.4 * math.sin(t * 3.1), 0.6 * math.sin(t * 1.5 + 4)]) * g

def ekrana(q):
    r = pl.renderer; r.SetWorldPoint(q[0], q[1], q[2], 1.0); r.WorldToDisplay()
    x, y, _ = r.GetDisplayPoint(); return x / SS, H - y / SS

def kare(fr):
    t = fr / FPS
    aci, poz = femur_poz(t)
    kirik = t >= KIRILMA
    A_TAM.SetVisibility(not kirik)
    for a in PARCALAR.values(): a.SetVisibility(kirik)
    acik, pihti, yumusak, sert, sekil = evre_degerleri(t)
    ay = ar(t, *ACILIS)
    for a in HEPSI: a.SetOrientation(0, 0, aci); a.SetPosition(*poz)
    # parçalar kırık hattında birbirinden hafif uzaklaşır (çatlak), sert kallusla kapanır
    for ad, isaret in (("au", 1), ("ou", 1), ("aa", -1), ("oa", -1)):
        PARCALAR[ad].SetPosition(*(poz + np.array([0, 0, isaret * acik * 0.5])))
    for ad in ("ou", "oa"):     # ön yarı: sola-öne kayar ve söner
        PARCALAR[ad].SetPosition(*(PARCALAR[ad].GetPosition() + np.array([150 * ay, -70 * ay, 10 * ay])))
        PARCALAR[ad].prop.opacity = 1 - ay; PARCALAR[ad].SetVisibility(kirik and ay < 0.98)
    A_TABAN.SetVisibility(kirik and ay > 0.02); A_BOLGE.SetVisibility(kirik and ay > 0.02)
    # doku her karede yeni nesne olarak verilir (önbellekteki dokuyu yeniden atamak VTK'da bazen ekrana yansımıyor)
    A_BOLGE.texture = tex(bolge_dokusu(acik, pihti, yumusak, sert, sekil)); A_BOLGE.GetMapper().Modified()
    # 3D manşon: pıhtı (ince, koyu kırmızı) -> yumuşak (soluk mavi-beyaz) -> sert (krem, pürüzlü) -> incelir
    D0 = poz
    def koy(ad, mesh, **kw):
        if mesh is None: pl.remove_actor(ad); return
        a = pl.add_mesh(mesh, name=ad, **kw); a.SetPosition(*D0)
    koy("m_pihti", manson_mesh(KR * 0.55 * pihti, KR * 2.0, 0.5) if pihti > 0.03 else None,
        color="#6e141a", opacity=0.9 * min(1, pihti * 1.4), ambient=0.25, diffuse=0.7, specular=0.7, specular_power=45, smooth_shading=True)
    koy("m_yumusak", manson_mesh(KR * 0.95 * yumusak, KR * 4.0, 0.35) if yumusak > 0.03 else None,
        color="#cfe0e8", opacity=min(1, yumusak * 1.3), ambient=0.3, diffuse=0.75, specular=0.5, specular_power=30, smooth_shading=True)
    s_kal = KR * 0.95 * (1 - 0.85 * sekil) * min(1, sert * 1.6 + (sekil > 0) * 1)
    koy("m_sert", manson_mesh(s_kal, KR * 4.0 * (1 - 0.35 * sekil), 0.9) if (sert > 0.03 and s_kal > 0.3) else None,
        color="#eedcb8", opacity=min(1, sert * 1.5), ambient=0.25, diffuse=0.85, specular=0.3, specular_power=20, smooth_shading=True)
    sonuk = ar(t, 3.4, 5.0)
    A_DERI.prop.opacity = lerp(0.14, 0.06, sonuk); A_ISK.prop.diffuse = lerp(0.8, 0.32, sonuk); A_ISK.prop.ambient = lerp(0.18, 0.06, sonuk)
    for i, (a, b) in enumerate(((0.3, 15.5), (15.5, 30.0))):
        parla = min(1, max(0, (t - a) * 1.2), max(0, (b - t) * 1.2)) if a <= t < b else 0
        CERCEVE[i].prop.diffuse = 0.3 + 0.32 * parla; CERCEVE[i].prop.ambient = 0.07 + 0.08 * parla
    kp, ko = kamera(t); kp = kp + _el(t, 1.2 if t > 5 else 1.8); ko = ko + _el(t + 7, 0.35)
    pl.camera_position = [tuple(kp), tuple(ko), (0, 0, 1)]; pl.camera.view_angle = 36
    pl.renderer.ResetCameraClippingRange(); pl.render()
    ham = pl.screenshot(return_img=True)
    img = Image.fromarray(odak(ham, pl.get_image_depth(fill_value=None), np.linalg.norm(ko - kp)))
    img = ton(img.resize((W, H), Image.LANCZOS), fr, t)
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
# yandan gelen ışık huzmesi: sol üstten çapraz, çok hafif sıcak (yapının üstüne binmez)
_ISIK = np.clip(1 - np.abs((_X * 0.8 + _Y * 0.55) + 0.55) / 0.35, 0, 1)[..., None] * np.array([1.0, 0.86, 0.66])[None, None, :]
def ton(img, fr, t):
    a = np.asarray(img).astype(np.float32) / 255.0
    a = (a * VINYET) ** 0.95
    a = 1 - (1 - a) * (1 - _ISIK * 0.06 * ar(t, 5.0, 7.0))          # ekran karışımı: huzme
    a[..., 0] *= 1.015; a[..., 2] *= 0.99
    a = a + np.random.default_rng(fr).normal(0, 0.006, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))

# ---------------- yazı: anlatımla hizalı, yumuşak geçiş ----------------
KREM = (243, 232, 210); GRI = (190, 196, 210)
EVRE_RENK = [(220, 110, 110), (170, 205, 222), (232, 208, 160), (150, 210, 170)]
GECIS = 0.5
def _alfa(t, a, b):
    return int(255 * ease(min((t - a) / GECIS, (b - t) / GECIS, 1)))
def golgeli(k, xy, s, f, renk, alfa):
    g = Image.new("RGBA", k.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text((xy[0] + 2, xy[1] + 3), s, font=f, fill=(0, 0, 0, int(alfa * 0.7)))
    k.alpha_composite(g.filter(ImageFilter.GaussianBlur(7)))
    ImageDraw.Draw(k).text(xy, s, font=f, fill=tuple(renk[:3]) + (alfa,))
def blok(k, t, a, b, ust, baslik, alt=None, renk=(220, 110, 110), y=200):
    alfa = _alfa(t, a, b)
    if alfa <= 0: return
    kay = (1 - ease(min(1, (t - a) / 0.7))) * 10
    x = 84; d = ImageDraw.Draw(k)
    golgeli(k, (x, y + kay), "  ".join(ust.upper()), sans(28, 600), renk, alfa)
    d.line([(x, y + 44 + kay), (x + 64, y + 44 + kay)], fill=tuple(renk) + (alfa,), width=3)
    yy = y + 66 + kay
    for satir in sar(d, baslik, serif(80), W - 2 * x):
        golgeli(k, (x, yy), satir, serif(80), KREM, alfa); yy += 96
    if alt:
        for satir in sar(d, alt, sans(38, 500), W - 2 * x):
            golgeli(k, (x, yy + 10), satir, sans(38, 500), GRI, alfa); yy += 52
def rozet(k, s, alfa):
    if alfa <= 0: return
    d = ImageDraw.Draw(k); f = sans(26, 600); s = "  ".join(s.upper()).replace("     ", "   ")
    w = d.textlength(s, font=f) + 48; x = (W - w) / 2; y = 1600; h = 58
    d.rounded_rectangle([x, y, x + w, y + h], 29, fill=(8, 12, 20, int(alfa * 0.8)))
    for xx in range(int(x + 22), int(x + w - 22), 16):
        d.line([(xx, y), (xx + 8, y)], fill=(232, 200, 200, alfa), width=2); d.line([(xx, y + h), (xx + 8, y + h)], fill=(232, 200, 200, alfa), width=2)
    d.text((x + 24, y + 14), s, font=f, fill=(232, 210, 210, alfa))
def sayac(k, t, a, b, deger, renk):
    alfa = int(_alfa(t, a, b) * 0.92)
    if alfa <= 0: return
    golgeli(k, (84, 1430), "  ".join("TIME"), sans(24, 600), GRI, alfa)
    golgeli(k, (84, 1464), deger, serif(72), renk, alfa)
def yazi_katmani(img, t):
    k = Image.new("RGBA", img.size, (0, 0, 0, 0))
    blok(k, t, 0.3, 4.7, "2 papers · fracture healing", "What happens when a bone breaks?", None, (232, 160, 150))
    rozet(k, "Paper 1 · Injury 2011", _alfa(t, 0.8, 4.6))
    blok(k, t, 4.9, 6.9, "the first seconds", "Snap. Repair starts right away.", None, (232, 160, 150))
    blok(k, t, 7.0, 11.4, "stage 1 · blood clot", "Blood fills the gap and clots.", "Inflammation peaks in 24 hours, mostly done by day 7.", EVRE_RENK[0])
    sayac(k, t, 7.0, 11.4, ("%d h" % int(lerp(0, 24, ar(t, 7.4, 9.2)))) if t < 9.4 else "day %d" % int(lerp(2, 7, ar(t, 9.4, 11.0))), EVRE_RENK[0])
    blok(k, t, 11.4, 16.1, "stage 2 · soft callus", "A soft bridge of cartilage.", "Peaks around day 7–9 in animal studies.", EVRE_RENK[1])
    sayac(k, t, 11.4, 16.1, "day %d" % int(lerp(7, 9, ar(t, 11.8, 14.8))), EVRE_RENK[1])
    blok(k, t, 16.1, 20.9, "stage 3 · hard callus", "Vessels grow in. Cartilage turns to bone.", None, EVRE_RENK[2])
    sayac(k, t, 16.1, 20.9, "weeks", EVRE_RENK[2])
    rozet(k, "Paper 2 · Nat Rev Rheumatol 2015", _alfa(t, 15.6, 17.4))
    blok(k, t, 20.9, 26.0, "stage 4 · remodeling", "The extra bone is carved away.", "Starts around week 3–4. Can take years to finish.", EVRE_RENK[3])
    sayac(k, t, 20.9, 26.0, "months → years", EVRE_RENK[3])
    blok(k, t, 26.0, 28.4, "but", "About 1 in 10 fractures don't heal normally.", "Einhorn & Gerstenfeld, 2015", (232, 160, 150))
    if t >= 28.2:
        u = ar(t, 28.2, 28.9); y0 = int(lerp(H, 0, u))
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

# ---------------- ses: yalnızca sakin, sürekli ambiyans (efekt yok) ----------------
SR = 44100
def nota(m): return 440.0 * 2 ** ((m - 69) / 12)
def ses_yap(yol):
    n = int(SURE * SR); t = np.arange(n) / SR; out = np.zeros(n)
    akorlar = [(0.0, [45, 52, 57, 64]), (7.0, [41, 48, 53, 60]), (14.0, [48, 55, 60, 64]), (21.0, [43, 50, 55, 62]), (27.0, [45, 52, 57, 64])]
    for i, (a, nt) in enumerate(akorlar):
        b = akorlar[i + 1][0] if i + 1 < len(akorlar) else SURE
        zarf = np.clip(np.minimum((t - a + 2.0) / 2.5, (b + 2.0 - t) / 2.5), 0, 1)      # 2.5 sn'lik yumuşak çapraz geçiş
        ses = np.zeros(n)
        for m in nt:
            for det in (-0.06, 0.0, 0.07):
                ses += np.sin(2 * np.pi * nota(m + det) * t + m) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.08 * t + m))
        out += ses * zarf / (len(nt) * 3)
    # hafif bas nefesi ve yüksek frekansı törpüle (tek kutuplu alçak geçiren)
    y = np.empty(n); s = 0.0; k = 0.12
    for i in range(n): s += k * (out[i] - s); y[i] = s
    out = y
    giris = np.clip(t / 1.5, 0, 1); cikis = np.clip((SURE - t) / 1.5, 0, 1)
    out *= giris * cikis
    out /= np.max(np.abs(out)) / 0.5            # müzik bilinçli olarak alçak: anlatımın altında kalsın
    with wave.open(yol, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if "--doku" in sys.argv:
        for ad, prm in (("225", (0.0, 0, 0, 1.0, 0.22)), ("255", (0.0, 0, 0, 0.07, 1.0)), ("185", (0.3, 0, 0.1, 0.9, 0.0))):
            _dok_ob.clear(); bolge_dokusu(*prm)
            arr = _dok_ob[tuple(round(v, 2) for v in prm)]
            Image.fromarray(arr).resize((300, 560)).save(os.path.join(B, "_t%s.png" % ad))
        sys.exit()
    if "--kare" in sys.argv:
        for s in [float(x) for x in os.environ.get("KARELER", "5.2,6.3,7.6,10.0,13.5,18.5,22.5,25.5").split(",")]:
            kare(int(s * FPS)).save(os.path.join(B, "_r%04.1f.png" % s))
        sys.exit()
    wav = os.path.join(B, "_ses_kirik2.wav"); ses_yap(wav)
    p = subprocess.Popen([FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
                          "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow", "-b:v", "16M",
                          "-maxrate", "20M", "-bufsize", "32M", "-c:a", "aac", "-b:a", "192k",
                          "-shortest", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for fr in range(N):
        p.stdin.write(kare(fr).tobytes())
        if fr % 150 == 0: print("kare", fr, flush=True)
    p.stdin.close(); err = p.stderr.read().decode()[-400:]
    print("ffmpeg:", p.wait(), "" if p.returncode == 0 else err)
