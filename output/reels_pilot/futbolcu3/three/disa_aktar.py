"""futbolcu3 varlıklarını three.js için GLB'ye aktarır.

Kullanım: python three/disa_aktar.py <çıktı klasörü>   (önce varlik_kur.py çalışmış olmalı)
Üretir: deri.glb (iskelete bağlı), forma/sort/tozluk/krampon.glb (iskelete bağlı kumaş), cam.glb (röntgen bedeni),
        iskelet.glb, fib_u/fib_a.glb, tibia_*.glb (hizalı tibia çerçevesi), cim.png, tribun.png, taban.png, meta.json, rig.npz

Neden yeni rig: eski doğrusal harmanlı bükmede kol etiketi koltuk altında sert kesiliyordu ve elin değdiği uyluk yaması
kola dahildi -> kol açılınca deri "levha" gibi sünüyordu. Burada:
  1) kol/gövde köprü üçgenleri koltuk altının (z<1135) altında kesilir, kesik delikleri her tarafta ayrı kapatılır;
  2) kol etiketinin kola bağlı olmayan adaları (uyluk yaması) gövdeye geri verilir;
  3) omuzda kol ağırlığı ağ üzerinde yayılır (difüzyon) -> geçiş yumuşak;
  4) kıyafet kenarları yüz maskesiyle değil, düzgün skaler alanla kırpılır (tırtık yok);
  5) şort kasıkta yumuşatılır ve kumaşın altında kalan deri atılır (kasık belli olmaz, deri kumaştan taşmaz).
"""
import json, math, os, struct, sys
import numpy as np
import pyvista as pv
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak

OUTD = os.path.abspath(sys.argv[1]); os.makedirs(OUTD, exist_ok=True)
g = ortak.yukle(zaman=False)
Wt, J, PELVIS, olc = g["Wt"], g["J"], g["PELVIS"], float(g["olc"])
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


# ---------------- GLB yazıcı ----------------
def glb_yaz(ad, poz, yuz, ek=None):
    bufs, views, accs = [], [], []
    off = [0]
    def ekle(arr, target, ctype, typ, minmax=False):
        b = np.ascontiguousarray(arr).tobytes(); pad = (-len(b)) % 4
        views.append(dict(buffer=0, byteOffset=off[0], byteLength=len(b), target=target))
        acc = dict(bufferView=len(views) - 1, componentType=ctype, count=int(len(arr)), type=typ)
        if minmax: acc["min"] = arr.min(0).tolist(); acc["max"] = arr.max(0).tolist()
        accs.append(acc); bufs.append(b + b"\0" * pad); off[0] += len(b) + pad
        return len(accs) - 1
    attrs = {"POSITION": ekle(np.asarray(poz, "<f4"), 34962, 5126, "VEC3", True)}
    for k, (a, ct, ty) in (ek or {}).items(): attrs[k] = ekle(a, 34962, ct, ty)
    ind = ekle(np.asarray(yuz, "<u4").ravel(), 34963, 5125, "SCALAR")
    gl = dict(asset={"version": "2.0"}, scene=0, scenes=[{"nodes": [0]}], nodes=[{"mesh": 0, "name": ad}],
              meshes=[{"name": ad, "primitives": [{"attributes": attrs, "indices": ind}]}],
              buffers=[{"byteLength": off[0]}], bufferViews=views, accessors=accs)
    j = json.dumps(gl).encode(); j += b" " * ((-len(j)) % 4); binb = b"".join(bufs)
    with open(os.path.join(OUTD, ad + ".glb"), "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(binb)))
        f.write(struct.pack("<II", len(j), 0x4E4F534A)); f.write(j)
        f.write(struct.pack("<II", len(binb), 0x004E4942)); f.write(binb)
    print("glb", ad, len(poz), "nokta", len(yuz), "üçgen")
def yuzler(m):
    m = m.triangulate(); return m.faces.reshape(-1, 4)[:, 1:]
def statik(ad, m, dunya=True):
    m = m.triangulate().clean(); glb_yaz(ad, Wt(m.points) if dunya else m.points, yuzler(m))


# ---------------- deri: seyrelt ----------------
ham = pv.read(os.path.join(ortak.F3, "_deri_temiz.vtp")).triangulate().clean()
d = ham.decimate(0.50, volume_preservation=True).clean()
# BodyParts3D "skin" (FMA7163) tek parça ama dış deriye ek olarak iç fasya/kas sınırı yüzeylerini de içeriyor (kesitte iç içe
# konturlar). Eski hatta kumaş bunların üstüne de üretiliyordu -> tırtıklı kenarlar. Yalnız dışarıdan görünen yüzü tut:
# yüzler kimlik rengiyle çok yönden (paralel izdüşüm, 4 yükseklik dilimi) çizilir; görünenler + onlara bitişik küçük
# görünmez cepler (parmak arası vb.) = dış deri. (xvfb altında çalıştır.)
def dis_yuzey(d):
    from scipy.sparse.csgraph import connected_components as cc
    F_ = d.faces.reshape(-1, 4)[:, 1:]; nf = len(F_); ids = np.arange(nf) + 1
    m = pv.PolyData(d.points, d.faces); m.cell_data["id"] = np.stack([ids & 255, (ids >> 8) & 255, (ids >> 16) & 255], 1).astype(np.uint8)
    pl = pv.Plotter(off_screen=True, window_size=(1600, 1600)); pl.disable_anti_aliasing(); pl.set_background("black")
    pl.add_mesh(m, scalars="id", rgb=True, lighting=False, preference="cell", show_scalar_bar=False)
    cam = pl.renderer.GetActiveCamera(); cam.ParallelProjectionOn(); cam.SetParallelScale(320)
    gor = np.zeros(nf + 1, bool); mer = np.array(m.center); yon = [np.array([0, 0, 1.0]), np.array([0, 0, -1.0])]
    for el in np.linspace(-75, 75, 11):
        for az in np.linspace(0, 360, 16, endpoint=False):
            e, a = np.radians(el), np.radians(az); yon.append(np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)]))
    for v in yon:
        up = (0, 0, 1) if abs(v[2]) < 0.95 else (0, 1, 0)
        for z0, z1 in ((-20, 450), (400, 870), (820, 1290), (1240, 1660)):
            c = np.array([mer[0], mer[1], (z0 + z1) / 2])
            cam.SetPosition(*(c + v * 4000)); cam.SetFocalPoint(*c); cam.SetViewUp(*up); cam.SetClippingRange(1000, 7000); pl.render()
            img = pl.screenshot(None, return_img=True).astype(np.int64)
            gor[np.unique(img[..., 0] + (img[..., 1] << 8) + (img[..., 2] << 16))] = True
    pl.close()
    dis = gor[1:].copy(); Fi = np.where(~dis)[0]
    e = np.sort(np.vstack([F_[Fi][:, [0, 1]], F_[Fi][:, [1, 2]], F_[Fi][:, [2, 0]]]), 1); fid = np.tile(np.arange(len(Fi)), 3)
    o = np.lexsort((e[:, 1], e[:, 0])); e, fid = e[o], fid[o]; ay = (e[1:] == e[:-1]).all(1)
    nc, comp = cc(coo_matrix((np.ones(ay.sum()), (fid[:-1][ay], fid[1:][ay])), shape=(len(Fi),) * 2), directed=False)
    say = np.bincount(comp)
    kucuk = (say < 3000)[comp]; dis[Fi[kucuk]] = True
    o = pv.PolyData(d.points, np.hstack([np.full((dis.sum(), 1), 3), F_[dis]]).ravel()).clean()
    o = o.connectivity("largest").extract_surface(algorithm="dataset_surface").clean(); o.clear_data()
    print("dış deri:", o.n_cells, "üçgen (toplam %d içinden)" % nf)
    return o
d = dis_yuzey(d)
def bol4(m):   # orta nokta bölümleme (VTK alt bölümleme filtreleri bu ağı reddediyor)
    Pp = m.points.astype(np.float64); Ff = m.faces.reshape(-1, 4)[:, 1:]
    e = np.sort(np.vstack([Ff[:, [0, 1]], Ff[:, [1, 2]], Ff[:, [2, 0]]]), 1)
    u, ters = np.unique(e, axis=0, return_inverse=True); ters = ters.ravel()
    mid = len(Pp) + ters.reshape(3, -1).T          # (nf,3): kenar 01, 12, 20 orta noktaları
    a, b, c = Ff.T; ab, bc, ca = mid.T
    F2 = np.vstack([np.c_[a, ab, ca], np.c_[ab, b, bc], np.c_[ca, bc, c], np.c_[ab, bc, ca]])
    P2 = np.vstack([Pp, (Pp[u[:, 0]] + Pp[u[:, 1]]) / 2])
    return pv.PolyData(P2, np.hstack([np.full((len(F2), 1), 3), F2]).ravel())
d = bol4(d).smooth_taubin(n_iter=25, pass_band=0.08)   # yakın planlarda köşeli siluet olmasın
P = d.points.astype(np.float64); F = yuzler(d); n = len(P)
x, y, z = P.T; ax = np.abs(x)
print("deri:", n, "nokta", len(F), "üçgen")
# kasık: dış organlar deriden düzleştirilir (harmonik dolgu, sınır sabit) -> şort kılıf gibi sarmaz, kasık belli olmaz
def _kasik():
    global P
    A0 = coo_matrix((np.ones(len(F) * 6), (np.r_[F[:, 0], F[:, 1], F[:, 2], F[:, 1], F[:, 2], F[:, 0]],
                                             np.r_[F[:, 1], F[:, 2], F[:, 0], F[:, 0], F[:, 1], F[:, 2]])), shape=(n, n)).tocsr()
    A0.data[:] = 1.0; dg = np.asarray(A0.sum(1)).ravel(); O = diags(1 / np.maximum(dg, 1)) @ A0
    w = ss((68 - ax) / 22) * ss((z - 630) / 20) * ss((840 - z) / 25) * ss((-55 - y) / 30)
    from scipy.sparse.linalg import spsolve
    from scipy.sparse import identity
    R = np.where(w > 0.01)[0]; Rb = np.zeros(n, bool); Rb[R] = True
    L = (identity(n, format="csr") - O)
    A_ = L[R][:, R].tocsc(); B_ = -(L[R][:, ~Rb] @ P[~Rb])
    H_ = np.column_stack([spsolve(A_, B_[:, i]) for i in range(3)])     # harmonik dolgu (sınır sabit)
    Q = P.copy(); Q[R] = P[R] + ss(w[R] * 1.6)[:, None] * (H_ - P[R])
    print("kasık düzleştirildi: en çok kayma %.0f mm" % np.linalg.norm(Q - P, axis=1).max())
    P = Q
_kasik(); x, y, z = P.T; ax = np.abs(x)
def komsuluk(F, n):
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    A = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr()
    A.data[:] = 1.0; return A
def seg(Pp, a, b):
    ab = b - a; t = np.clip(((Pp - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(Pp - (a + t[:, None] * ab), axis=1), t

# ---------------- kol etiketi (eski maske) ----------------
EL = {0: np.array([-257.0, -112, 815]), 1: np.array([257.0, -112, 815])}
OM = {0: J["omuzR"], 1: J["omuzL"]}; DI = {0: J["dirsekR"], 1: J["dirsekL"]}
KAL = {0: (J["kalcaR"], J["dizR"]), 1: (J["kalcaL"], J["dizL"])}
etiket = np.zeros(n, np.int8)     # 0 gövde/bacak, 1 sağ kol, 2 sol kol
TT = np.zeros(n)
for s in (0, 1):
    om, el = OM[s], EL[s]
    uc = el + (el - om) * 0.22 + np.array([0, 0, -60])
    dd, tt = seg(P, om, uc)
    ic_kenar = ax > (172 + 30 * ss((z - 1150) / 200))
    du, _ = seg(P, *KAL[s])
    de, _ = seg(P, el + np.array([0, 0, 40]), el + np.array([0, -20, -190]))
    el_bolge = ((ax > 168) & (z > 470) & (z < 1100) & (du > 98)) | ((de < 72) & (ax > 150))
    m = ((dd < 105 + 90 * tt) | el_bolge) & (np.sign(x) == (1 if s else -1)) & ic_kenar & (z < om[2] + 60)
    etiket[m] = s + 1; TT[m] = tt[m]
KOLTUK = 1135.0

def kopru_at(F, etiket):
    L = etiket[F]; karisik = (L[:, 0] != L[:, 1]) | (L[:, 1] != L[:, 2])
    alt = P[F][:, :, 2].mean(1) < KOLTUK
    return F[~(karisik & alt)], int((karisik & alt).sum())
F0 = F.copy()
# kaynak deride sol kolun içinde gövdeye bağlı ikinci bir kol kabuğu var (omuzdan ele): kol etiketinde ana kolla aynı boyda
# ikinci büyük parça -> o yüzler tamamen atılır (kumaş da üstünde üretilmesin)
for lab in (1, 2):
    Fl = F0[(etiket[F0] == lab).all(1)]
    nc, comp = connected_components(komsuluk(Fl, n), directed=False)
    ic = np.where(etiket == lab)[0]; say = np.bincount(comp[ic], minlength=nc)
    for c_ in np.argsort(-say)[1:]:
        v = ic[comp[ic] == c_]
        if len(v) < 1000: break
        if np.ptp(P[v, 2]) > 400:
            sil = np.zeros(n, bool); sil[v] = True; F0 = F0[~sil[F0].any(1)]; etiket[v] = 0
            print("iç kabuk atıldı: etiket", lab, len(v), "nokta")
for tur in range(6):
    F, k = kopru_at(F0, etiket)
    # adalar: her kol etiketinde en büyük bağlı parça kalır; gövdede de en büyük parça gövdedir
    degisen = 0
    for lab in (1, 2, 0):
        Fl = F[(etiket[F] == lab).all(1)]
        A = komsuluk(Fl, n); nc, comp = connected_components(A, directed=False)
        ic = np.where(etiket == lab)[0]
        say = np.bincount(comp[ic], minlength=nc); buyuk = say.argmax()
        kucuk = ic[comp[ic] != buyuk]
        if lab == 0:   # gövdenin kol içindeki küçük adaları -> komşu kol
            kol_yan = np.where(x[kucuk] < 0, 1, 2); boy0 = np.bincount(comp[kucuk], minlength=nc)[comp[kucuk]]
            hedef_ok = (ax[kucuk] > 150) & (boy0 >= 3)
            etiket[kucuk[hedef_ok]] = kol_yan[hedef_ok]; degisen += int(hedef_ok.sum())
        else:   # kola bağlı olmayan adalar gövdeye döner; uyluk yüzeyindeki el-uyluk temas zarı ise tamamen atılır
            du_, _ = seg(P[kucuk], *KAL[lab - 1])
            zar = du_ < 110
            if zar.any():
                sil = np.zeros(n, bool); sil[kucuk[zar]] = True; F0 = F0[~sil[F0].any(1)]
                print("el-uyluk temas zarı atıldı:", int(zar.sum()), "nokta")
            geri = kucuk; etiket[geri] = 0; degisen += int((~zar).sum())
    print("tur", tur, "köprü", k, "etiket değişen", degisen)
    if degisen == 0: break
F, k = kopru_at(F0, etiket)

# ---------------- delikleri kapat (her etiket kendi tarafında) ----------------
def kapat(F, etiket):
    he = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    key = he[:, 0].astype(np.int64) * n + he[:, 1]; rkey = he[:, 1].astype(np.int64) * n + he[:, 0]
    sinir = he[~np.isin(key, rkey)]
    nxt = {}
    for a, b in sinir: nxt.setdefault(int(a), []).append(int(b))
    gorulen = set(); yeniP = []; yeniF = []; yeniL = []
    for a0, b0 in sinir:
        a0 = int(a0)
        if (a0, int(b0)) in gorulen: continue
        dongu = [a0]; cur = int(b0); gorulen.add((a0, cur)); ok = True
        while cur != a0:
            dongu.append(cur)
            if cur not in nxt or len(dongu) > 5000: ok = False; break
            nb = nxt[cur][0]; gorulen.add((cur, nb)); cur = nb
        if not ok or len(dongu) < 3: continue
        dongu = np.array(dongu)
        if np.linalg.norm(P[dongu].max(0) - P[dongu].min(0)) > 260: continue   # büyük açıklık (boyun vb. değil; güvenlik)
        L = etiket[dongu]
        # aynı etiketli ardışık parçalar -> her biri kendi merkezine yelpaze
        kay = np.argmax(L != np.roll(L, 1)) if (L != L[0]).any() else 0
        dongu = np.roll(dongu, -kay); L = np.roll(L, -kay)
        bas = 0
        for i in range(1, len(dongu) + 1):
            if i == len(dongu) or L[i] != L[bas]:
                parca = dongu[bas:i] if (L != L[0]).any() else np.r_[dongu, dongu[:1]]
                if len(parca) >= 3 or (not (L != L[0]).any()):
                    c = len(P) + len(yeniP); yeniP.append(P[parca].mean(0)); yeniL.append(L[bas])
                    for u, v in zip(parca[:-1], parca[1:]): yeniF.append((v, u, c))
                bas = i
    return np.array(yeniP).reshape(-1, 3), np.array(yeniF, np.int64).reshape(-1, 3), np.array(yeniL, np.int8)
yP, yF, yL = kapat(F, etiket)
print("kapama:", len(yP), "merkez,", len(yF), "üçgen")
P = np.vstack([P, yP]); F = np.vstack([F, yF]); etiket = np.r_[etiket, yL]; TT = np.r_[TT, np.zeros(len(yP))]
n = len(P); x, y, z = P.T; ax = np.abs(x)
d = pv.PolyData(P, np.hstack([np.full((len(F), 1), 3), F]).ravel())
N0 = d.compute_normals(cell_normals=False, split_vertices=False, auto_orient_normals=False, consistent_normals=False).point_data["Normals"]
Anb = komsuluk(F, n); deg = np.asarray(Anb.sum(1)).ravel(); deg[deg == 0] = 1
Ort = diags(1 / deg) @ Anb   # komşu ortalaması

# ---------------- ağırlıklar ----------------
Wm = np.zeros((n, ortak.NK))
kol = etiket > 0
# bacaklar
wk = ss((860 - z) / 110); wd = ss((520 - z) / 170)
for s, (u, b) in enumerate(((1, 2), (3, 4))):
    m = (~kol) & (z < 900) & (ax < 230) & ((x <= 0) if s == 0 else (x > 0))
    Wm[m, u] = (wk - wd)[m]; Wm[m, b] = wd[m]
# kollar: omuz payı TT boyunca, sonra omuz çevresinde ağ üzerinde yayılır
wa = np.where(kol, ss((TT - 0.03) / 0.22), 0.0)
bolge = (z > 1060) & (ax > 90) & (z < 1480)
for s in (0, 1):
    yan = (x < 0) if s == 0 else (x > 0)
    w = np.where(etiket == s + 1, wa, 0.0)
    R = bolge & yan & (np.linalg.norm(P - OM[s], axis=1) < 260) & ((etiket == s + 1) | (z > KOLTUK))
    for _ in range(80):
        w2 = Ort @ w; w = np.where(R, w2, w)
    w = np.clip(w, 0, 1)
    eks = (DI[s] - OM[s]) / np.linalg.norm(DI[s] - OM[s])
    sp = (P - OM[s]) @ eks; se = (DI[s] - OM[s]) @ eks
    we = np.where(etiket == s + 1, ss((sp - se + 35) / 70), 0.0)
    k1, k2 = (5, 6) if s == 0 else (7, 8)
    Wm[:, k1] += w * (1 - we); Wm[:, k2] += w * we
Wm[:, 0] = np.clip(1 - Wm[:, 1:].sum(1), 0, 1)
Wm /= Wm.sum(1, keepdims=True)
yeni = np.arange(n) >= n - len(yP)        # kapama merkezleri: kenar noktalarının ortalaması
for _ in range(3): Wm[yeni] = (Ort @ Wm)[yeni]
Wm /= Wm.sum(1, keepdims=True)
def ilk4(W):
    idx = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, idx, 1); w /= w.sum(1, keepdims=True)
    return idx.astype("<u2"), w.astype("<f4")

# ---------------- kıyafet: skaler alanla kırpılan kumaş ----------------
SP = np.zeros(n)            # kol ekseni boyunca omuzdan uzaklık (mm)
for s in (0, 1):
    m = etiket == s + 1
    eks = (EL[s] - OM[s]) / np.linalg.norm(EL[s] - OM[s]); SP[m] = ((P[m] - OM[s]) @ eks)
YAKA = 1398.0
KUMAS = {
    "forma": dict(aday=((~kol) & (z > 860) & (z < 1470)) | (kol & (SP < 300)),
                  f=np.where(kol, np.minimum(205 - SP, YAKA - z), np.minimum(z - 922, YAKA - z)),
                  off=lambda zz: 9 + 14 * ss((995 - zz) / 55)),
    "sort": dict(aday=(~kol) & (z > 640) & (z < 1010), f=np.minimum(z - 702, 952 - z),
                 off=lambda zz: 15 + 16 * ss((760 - zz) / 80)),
    "tozluk": dict(aday=(~kol) & (z > 30) & (z < 450), f=np.minimum(z - 68, 398 - z),
                   off=lambda zz: 4.5 + 2 * ss((zz - 370) / 30)),
    "krampon": dict(aday=(~kol) & (z < 160), f=96 - z, off=lambda zz: np.full(len(zz), 11.0)),
}
ORTU = {"forma": 25, "sort": 22, "tozluk": 12, "krampon": 9}
for ad, k in KUMAS.items():
    sec = F[k["aday"][F].all(1)]
    ids, ters = np.unique(sec, return_inverse=True)
    yuz = pv.PolyData(P[ids].copy(), np.hstack([np.full((len(sec), 1), 3), ters.reshape(-1, 3)]).ravel())
    dinlen = P[ids] + N0[ids] * k["off"](z[ids])[:, None]
    yuz.points = dinlen
    p = yuz.smooth_taubin(n_iter=40, pass_band=0.03).points.astype(np.float64)
    if ad == "krampon":   # ayakkabı: parmaklar belli olmasın (güçlü düzleştirme, burun hafif yuvarlak)
        p = yuz.smooth_taubin(n_iter=400, pass_band=0.002).points.astype(np.float64)
    kiv = np.sin(p[:, 2] * 0.09 + p[:, 0] * 0.03) * np.sin(p[:, 0] * 0.05) * (2.0 if ad in ("forma", "sort") else 0.5)
    p = p + N0[ids] * kiv[:, None]
    yuz.points = p
    # kenar çizgisi kumaşın kendi (düzleştirilmiş) yüksekliğinden: düz etek/paça, tırtıksız
    pz = p[:, 2]; kl = kol[ids]
    fz = {"forma": np.minimum(pz - 922, YAKA - pz), "sort": np.minimum(pz - 702, 952 - pz),
          "tozluk": np.minimum(pz - 68, 398 - pz), "krampon": 96 - pz}[ad]
    yuz["f"] = np.where(kl, k["f"][ids], fz) if ad == "forma" else fz
    for b in range(ortak.NK): yuz["w%d" % b] = Wm[ids, b]
    c = yuz.clip_scalar(scalars="f", value=0.0, invert=False).extract_surface(algorithm="dataset_surface").triangulate().clean()
    W = np.stack([c.point_data["w%d" % b] for b in range(ortak.NK)], 1)
    idx, w = ilk4(W)
    glb_yaz(ad, Wt(c.points), yuzler(c), {"JOINTS_0": (idx, 5123, "VEC4"), "WEIGHTS_0": (w, 5126, "VEC4")})
    k["ortu"] = k["aday"] & (k["f"] > ORTU[ad])
    if ad == "sort": k["ortu"] &= ~((ax < 75) & (z < 800))     # bacak arası: deri kalsın (şortun içi görünmesin)

# ---------------- deri (kumaş altı atılır) ----------------
ortu = np.zeros(n, bool)
for k in KUMAS.values(): ortu |= k["ortu"]
Fd = F[~ortu[F].all(1)]
idx, w = ilk4(Wm)
glb_yaz("deri", Wt(P), Fd, {"JOINTS_0": (idx, 5123, "VEC4"), "WEIGHTS_0": (w, 5126, "VEC4")})
glb_yaz("cam", Wt(P), F)
np.savez_compressed(os.path.join(OUTD, "rig.npz"), P=P, F=F, Fd=Fd, idx=idx, w=w, etiket=etiket)

# ---------------- iskelet, fibula, tibia ----------------
statik("iskelet", pv.read(os.path.join(ortak.F3, "_iskelet_tf.vtp")).triangulate().decimate(0.85))
_fib = pv.read(os.path.join(ortak.F3, "iskelet", "FMA24481.stl")).clean().smooth_taubin(n_iter=60, pass_band=0.05)
KM, Rr, ma, mo = g["KM"], g["Rr"], g["ma"], g["mo"]
_KZ = ((KM - ma) * olc) @ Rr.T + mo
_fib["s"] = _fib.points[:, 2] - (_KZ[2] + 35) - 1.5 * np.sin(_fib.points[:, 0] * 0.9)
statik("fib_u", _fib.clip_scalar(scalars="s", value=0.0, invert=False).extract_surface(algorithm="dataset_surface"))
statik("fib_a", _fib.clip_scalar(scalars="s", value=0.0, invert=True).extract_surface(algorithm="dataset_surface"))
for ad, m in (("tibia_tam", g["fm"]), ("tibia_au", g["ARKA_U"]), ("tibia_aa", g["ARKA_A"]), ("tibia_ou", g["ON_U"]), ("tibia_oa", g["ON_A"])):
    statik(ad, m, dunya=False)

# ---------------- dokular ----------------
Image.fromarray(g["TABAN"]).save(os.path.join(OUTD, "taban.png"))
def cim(w=2048, h=2048):
    from skimage import filters
    from PIL import ImageDraw
    yy = np.arange(h)[:, None]; serit = ((yy // 128) % 2).astype(np.float32)
    a = np.array([65, 85, 47]); b = np.array([37, 70, 54])
    gg = filters.gaussian(np.random.default_rng(7).standard_normal((h, w)), sigma=1.2) * 0.07
    img = np.clip((a * serit[..., None] + b * (1 - serit[..., None])) * (1 + gg[..., None]) * np.ones((1, w, 1)), 0, 255).astype(np.uint8)
    im = Image.fromarray(img); dr = ImageDraw.Draw(im)
    dr.line([(0, 1300), (w, 1300)], fill=(225, 225, 215), width=10)
    dr.ellipse([w / 2 - 520, 1300 - 520, w / 2 + 520, 1300 + 520], outline=(225, 225, 215), width=10)
    return im
cim().save(os.path.join(OUTD, "cim.png"))
def tribun(w=3000, h=700):
    r = np.random.default_rng(9); img = np.zeros((h, w, 3), np.uint8); img[...] = (14, 16, 24)
    ys, xs = r.integers(80, h, 9000), r.integers(0, w, 9000)
    renk = r.choice(np.array([[124, 42, 44], [233, 226, 210], [32, 57, 92], [236, 235, 230], [60, 64, 76]]), 9000)
    for (a_, b_), c in zip(zip(ys, xs), renk): img[a_:a_ + 5, b_:b_ + 4] = c
    return Image.fromarray(img)
tribun().save(os.path.join(OUTD, "tribun.png"))

JE = ortak.eklemler(J, PELVIS)
meta = dict(
    olc=olc, ZY=float(g["ZY"]),
    kemikler=[dict(ad=a, ebeveyn=e, eklem=list(map(float, Wt(JE[i])))) for i, (a, e, _) in enumerate(ortak.KEMIKLER)],
    tibia=dict(X0=float(g["X0"]), X1=float(g["X1"]), Z0=float(g["Z0"]), Z1=float(g["Z1"]),
               DX0=float(g["DX0"]), DX1=float(g["DX1"]), DZ0=float(g["DZ0"]), DZ1=float(g["DZ1"])),
    top_r=110.0 / olc,
)
json.dump(meta, open(os.path.join(OUTD, "meta.json"), "w"), indent=1)
print("tamam:", OUTD)
