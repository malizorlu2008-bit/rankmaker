"""Futbolcu hikâyesi v3 — three.js render (aynı hikâye, zamanlama, kamera, renkler, kumaş katmanları).

Hat: three/disa_aktar.py -> GLB + rig;  bu betik: zaman çizelgesi (futbolcu3.py'den) -> her kare durum ->
headless Chromium'da three.js (three/sahne.html, PBR + yumuşak gölge + yan ışık) -> renk + derinlik ->
odak bulanıklığı / ton / yazı katmanı (Python, eskisiyle aynı) -> ffmpeg.
Kullanım:
  python three/disa_aktar.py <varlık>/web
  python futbolcu3_three.py <ffmpeg> <çıktı.mp4> [--kare] [--varlik <varlık>/web]
  KARELER=1.0,5.0 ... ile --kare önizleme kareleri _t3_*.png olarak yazılır.
  Paralel: --aralik 0:580 parca1.mp4 ... (sessiz), sonra --ses ses.wav ve ffmpeg concat + ses.
"""
import base64, io, json, math, os, subprocess, sys, threading, time
import numpy as np
import pyvista as pv
from PIL import Image
from scipy.spatial.transform import Rotation
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BURA, "three"))
import ortak

FF, OUT = sys.argv[1], sys.argv[2]
VARLIK = sys.argv[sys.argv.index("--varlik") + 1] if "--varlik" in sys.argv else os.path.join(
    os.path.dirname(os.path.realpath(os.path.join(BURA, "_eklemler.npy"))), "web")
THREE_DIR = os.environ.get("THREE_DIR", "/opt/threejs/node_modules/three")
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome")

g = ortak.yukle()
g["SS"] = 2 / 3          # odak bulanıklığı yarıçapları: eskiden 1.5x çözünürlükte; şimdi doğrudan 1080x1920
W, H, FPS, N, SURE = g["W"], g["H"], g["FPS"], g["N"], g["SURE"]
Wt, J, PELVIS, ar, lerp = g["Wt"], g["J"], g["PELVIS"], g["ar"], g["lerp"]
JE = ortak.eklemler(J, PELVIS)

# ---------------- rakip pozu ve ayak noktası (rig ile) ----------------
rig = np.load(os.path.join(VARLIK, "rig.npz"))
R_KOK = Rotation.from_rotvec([0, math.radians(-14), 0]).as_matrix() @ Rotation.from_rotvec([math.radians(-60), 0, 0]).as_matrix()
R_POZ = ortak.poz_dondur(kalca=(math.radians(-75), math.radians(-30)), diz=(math.radians(95), 0.0),   # bükülü bacak zeminin üstünde
                         omuz=(math.radians(-18), math.radians(-12)), acik=(math.radians(4), math.radians(4)), kok=R_KOK)
R_KOK_ORJ = np.array([PELVIS[0], PELVIS[1], 115.0])
_M = ortak.dunya_matrisleri(R_POZ, JE, R_KOK_ORJ)
_Pr = ortak.lbs(rig["P"], rig["idx"].astype(int), rig["w"], _M)
_ayak = (rig["etiket"] == 0) & (rig["P"][:, 0] > 0) & (rig["P"][:, 2] < 90)
g["_R_AYAK"] = _Pr[_ayak].mean(0)
print("rakip en alçak nokta (mm):", round(float(_Pr[:, 2].min()), 1))


def poz_durum(R, kok_orj):
    return dict(q=ortak.kuaterniyonlar(R), kok=list(map(float, Wt(kok_orj))))


def ag(m):
    if m is None: return None
    m = m.triangulate().clean()
    f = m.faces.reshape(-1, 4)[:, 1:].astype("<u4")
    return dict(p=base64.b64encode(np.asarray(m.points, "<f4").tobytes()).decode(), f=base64.b64encode(f.tobytes()).decode())


def durum(fr):
    t = fr / FPS; tt = g["tau"](t)
    DARBE, DONUS = g["DARBE"], g["DONUS"]
    # kurban
    if t < DARBE:
        gg = 1 - g["_ss"]((tt - (g["TAU_D"] - 0.35)) / 0.35)
        poz, s = g["jonglor"](tt, gg); top = g["top_jonglor"](tt, s)
    elif t >= DONUS[1]:
        poz, s = g["jonglor"](t - DONUS[1], 1.0); top = g["top_jonglor"](t - DONUS[1], s)
    else:
        poz = {}; u = min(1.0, (t - DARBE) / 1.6)
        top = g["top_jonglor"](g["tau"](DARBE), 0) + np.array([-700 * u, -2200 * u, 300 * 4 * u * (1 - u) - 1650 * u * u])
    top[2] = max(top[2], 110)
    ro = g["rakip_ofset"](tt)
    x = g["rontgen"](t); k = g["disari_k"](t)
    kirik = t >= g["KIRIL"]
    acik, pihti, yumusak, sert, sekil, civi = g["evre_degerleri"](t)
    M = g["tibia_matris"](k)
    ay = ar(t, *g["ACILIS"]) * (1 - ar(t, DONUS[0] - 0.8, DONUS[0]))
    fa = 1.6 * min(1, max(0, (t - g["KIRIL"]) / 0.12)) * (1 - ar(t, 32.0, 35.5))
    par = {}
    for ad, s_ in (("au", 1), ("ou", 1), ("aa", -1), ("oa", -1)):
        o = np.array([0, 0, s_ * acik * 0.5])
        if ad in ("ou", "oa"): o = o + np.array([150 * ay, -70 * ay, 10 * ay])
        gor = kirik and x > 0.01 and (ad in ("au", "aa") or ay < 0.98)
        par[ad] = dict(o=list(map(float, o)), gorunur=bool(gor), opak=float(1 - ay) if ad in ("ou", "oa") else 1.0)
    din = dict(pihti=None, yumusak=None, sert=None, civi=None)
    if ay >= 0.02:
        KR = g["KR"]
        if pihti > 0.03:
            a = ag(g["manson_mesh"](KR * 0.55 * pihti, KR * 2.0, 0.5))
            if a: din["pihti"] = dict(a, renk="#6e141a", opak=0.9 * min(1, pihti * 1.4), puruz=0.22, cila=1.0)
        if yumusak > 0.03:
            a = ag(g["manson_mesh"](KR * 0.9 * yumusak, KR * 4.0, 0.35))
            if a: din["yumusak"] = dict(a, renk="#cfe0e8", opak=min(1, yumusak * 1.3), puruz=0.35, cila=0.6)
        s_kal = KR * 0.9 * (1 - 0.85 * sekil) * min(1, sert * 1.6 + (sekil > 0))
        if sert > 0.03 and s_kal > 0.3:
            a = ag(g["manson_mesh"](s_kal, KR * 4.0 * (1 - 0.35 * sekil), 0.9))
            if a: din["sert"] = dict(a, renk="#eedcb8", opak=min(1, sert * 1.5), puruz=0.6, cila=0.2)
        if civi > 0:
            parla = 0.5 + 0.5 * math.sin((t - g["CIVI_SON"][0]) * 3.0) if g["CIVI_SON"][0] <= t < g["CIVI_SON"][1] else 0
            a = ag(g["civi_mesh"](civi))
            if a: din["civi"] = dict(a, renk="#a7afba", opak=1.0, puruz=0.28, metal=1.0, cila=0.5, parla=0.25 * parla)
    kp, ko = g["kamera"](t, ro)
    kp = kp + g["_el"](t, 1.4 if t > 10 else 2.4); ko = ko + g["_el"](t + 7, 0.4)
    if DARBE <= t < DARBE + 0.45:
        sars = np.array([9, -6, 7]) * (1 if fr % 2 else -1) * (1 - (t - DARBE) / 0.45); kp = kp + sars; ko = ko + sars
    s = dict(
        kurban=dict(poz=poz_durum(ortak.poz_dondur(**poz), PELVIS), gorunur=True, opak=float(1 - x)),
        rakip=dict(poz=poz_durum(R_POZ, R_KOK_ORJ + (ro if ro is not None else 0)), gorunur=bool(ro is not None and t < 11.0)),
        top=dict(p=list(map(float, Wt(top))), r=[math.radians(-t * 260), math.radians(t * 40), 0.0],
                 gorunur=bool(t < 11.5 or t >= DONUS[1] - 0.2)),
        cam=float(0.16 * x * (1 - 0.5 * k)),
        isk=dict(opak=float(x), parlak=float(lerp(1.0, 0.5, k))),
        fib=dict(opak=float(x), dz=float(fa * 0.5)),
        tibia=dict(gorunur=bool(x > 0.01), M=list(map(float, M.T.ravel())), tam=bool((not kirik) and x > 0.01), opak=float(x),
                   renk="#f6d9a2" if k < 0.5 else "#efe1c3", par=par, taban=bool(kirik and ay > 0.02)),
        din=din,
        kamera=dict(p=list(map(float, kp)), o=list(map(float, ko))),
        golge_alan=1500.0 if t < 11.0 or t >= DONUS[0] else 600.0,
    )
    if kirik and ay > 0.02:
        anah = tuple(round(v, 2) for v in (acik, pihti, yumusak, sert, sekil, civi))
        if anah != durum.son_anahtar:
            b = io.BytesIO(); Image.fromarray(g["bolge_dokusu"](acik, pihti, yumusak, sert, sekil, civi)).save(b, "PNG", compress_level=1)
            s["bolge"] = dict(anahtar=str(anah), png=base64.b64encode(b.getvalue()).decode()); durum.son_anahtar = anah
    return s, t, kp, ko
durum.son_anahtar = None


def son_islem(sonuc, fr, t, kp, ko):
    rgba = np.frombuffer(base64.b64decode(sonuc["renk"]), np.uint8).reshape(H, W, 4)[::-1, :, :3]
    dd = np.frombuffer(base64.b64decode(sonuc["derin"]), np.uint8).reshape(H // 2, W // 2, 4)[::-1].astype(np.float32)
    derin = (dd[..., 0] + dd[..., 1] / 255.0) / 255.0 * sonuc["uzak"]
    derin[dd[..., 0] >= 255] = 1e5
    img = Image.fromarray(g["odak"](np.ascontiguousarray(rgba), derin, float(np.linalg.norm(ko - kp))))
    img = g["ton"](img, fr, t)
    DARBE = g["DARBE"]
    if 8.0 <= t < DARBE + 0.6:
        gg = ar(t, 8.0, 8.4) * (1 - ar(t, DARBE + 0.2, DARBE + 0.6))
        a = np.asarray(img).astype(np.float32); a[..., 2] *= 1 + 0.06 * gg; a[..., 0] *= 1 - 0.04 * gg
        bant = int(90 * gg); a[:bant] *= 0.25; a[H - bant:] *= 0.25
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if DARBE <= t < DARBE + 0.12: img = Image.blend(img, Image.new("RGB", img.size, (255, 250, 245)), 0.22 * (1 - (t - DARBE) / 0.12))
    return img if os.environ.get("YAZISIZ") else g["yazi_katmani"](img.convert("RGBA"), t)


# ---------------- sunucu + tarayıcı ----------------
def sunucu_kur():
    kok = VARLIK
    for ad, hedef in (("three", THREE_DIR), ("sahne.html", os.path.join(BURA, "three", "sahne.html"))):
        yol = os.path.join(kok, ad)
        if os.path.lexists(yol): os.remove(yol)
        os.symlink(hedef, yol)
    class Sessiz(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Sessiz, directory=kok))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return "http://127.0.0.1:%d/sahne.html?w=%d&h=%d" % (srv.server_address[1], W, H)


def main():
    if "--ses" in sys.argv:   # yalnız ses izi (paralel parçalar birleştirilirken)
        g["ses_yap"](OUT); return
    from playwright.sync_api import sync_playwright
    url = sunucu_kur()
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = b.new_page(viewport=dict(width=W, height=H))
        pg.on("console", lambda m: print("[tarayıcı]", m.text) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: print("[sayfa hatası]", e))
        pg.goto(url); pg.wait_for_function("window.hazir === true", timeout=600000)
        def ciz(fr):
            s, t, kp, ko = durum(fr)
            return son_islem(pg.evaluate("s => window.kare(s)", s), fr, t, kp, ko)
        if "--kare" in sys.argv:
            for sn in [float(v) for v in os.environ.get("KARELER", "1.0,2.6,5.0,7.2,8.8,9.6,11.0,16.0,26.0,42.0,51.0").split(",")]:
                t0 = time.time(); durum.son_anahtar = None
                ciz(int(sn * FPS)).save(os.path.join(BURA, "_t3_%05.1f.png" % sn)); print("kare", sn, "%.1f sn" % (time.time() - t0), flush=True)
            b.close(); return
        wav = os.path.join(BURA, "_ses_futbol3.wav")
        bas, bit = 0, N
        if "--aralik" not in sys.argv: g["ses_yap"](wav)
        if "--aralik" in sys.argv:
            a_, b_ = sys.argv[sys.argv.index("--aralik") + 1].split(":"); bas, bit = int(a_), int(b_)
        p = subprocess.Popen([FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                              *(["-i", wav] if bas == 0 and bit == N else []), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow",
                              "-b:v", "16M", "-maxrate", "20M", "-bufsize", "32M", *(["-c:a", "aac", "-b:a", "192k", "-shortest"] if bas == 0 and bit == N else []),
                              "-movflags", "+faststart", OUT], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        t0 = time.time()
        for fr in range(bas, bit):
            p.stdin.write(ciz(fr).tobytes())
            if fr % 30 == 0: print("kare", fr, "/", bit, "%.1f sn/kare" % ((time.time() - t0) / max(1, fr - bas + 1)), flush=True)
        p.stdin.close(); err = p.stderr.read().decode()[-400:]
        print("ffmpeg:", p.wait(), "" if p.returncode == 0 else err)
        b.close()


if __name__ == "__main__":
    main()
