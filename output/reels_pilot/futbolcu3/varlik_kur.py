"""futbolcu3 için 3D varlıkları ve fontları yeniden kurar (depoda yoklar: lisans/boyut).

Kaynak: BodyParts3D (DBCLS, CC BY-SA 2.1 JP), github.com/Kevin-Mattheus-Moerman/BodyParts3D
Font: IBM Plex (OFL), npm @ibm/plex@6.4.1 (woff2 -> ttf).
Kullanım: python varlik_kur.py <hedef_klasör>
  hedef_klasör/ içine: bp3d/ (seyrek klon), iskelet/*.stl, _deri_temiz.vtp, _iskelet.vtp, _iskelet_tf.vtp,
  _eklemler.npy, skin.stl, fontlar/. Sonra futbolcu3/ içine sembolik bağ kurulur.
"""
import os, re, subprocess, sys, shutil
import numpy as np
import pyvista as pv

HEDEF = os.path.abspath(sys.argv[1]); os.makedirs(HEDEF, exist_ok=True)
BURA = os.path.dirname(os.path.abspath(__file__))
BP = os.path.join(HEDEF, "bp3d"); STL = os.path.join(BP, "assets", "BodyParts3D_data", "stl")
def sh(*a, **k): subprocess.run(a, check=True, **k)

# ---- BodyParts3D: kemik listesi + deri ----
if not os.path.isdir(BP):
    sh("git", "clone", "--depth", "1", "--filter=blob:none", "--sparse",
       "https://github.com/Kevin-Mattheus-Moerman/BodyParts3D.git", BP)
    sh("git", "-C", BP, "sparse-checkout", "set", "--no-cone", "/assets/BodyParts3D_data/*.txt")
ad = {}
for l in open(os.path.join(BP, "assets/BodyParts3D_data/parts_list_e.txt"), encoding="utf-8", errors="ignore").read().splitlines()[1:]:
    p = l.split("\t")
    if len(p) >= 2: ad[p[0]] = p[1]
var = subprocess.run(["git", "-C", BP, "ls-tree", "-r", "--name-only", "HEAD"], capture_output=True, text=True).stdout
ids = re.findall(r"BodyParts3D_data/stl/(FMA\d+)\.stl", var)
iyi = re.compile(r"bone|vertebra|rib\b|sacrum|femur|tibia\b|fibula\b|patella|humerus|radius|ulna\b|scapula\b|clavicle|phalanx|"
                 r"talus|calcaneus|manubrium|sternum|xiphoid|atlas|axis$|mandible|tooth", re.I)
kotu = re.compile(r"hyoid$|tibialis|fibularis|levator|trapezius|flexor|pronator|tract|disk|subscapularis", re.I)
kemik = sorted({i for i in ids if (iyi.search(ad.get(i, "")) and not kotu.search(ad.get(i, ""))) or ad.get(i) == "hyoid bone"})
eksik = [i for i in kemik + ["FMA7163"] if not os.path.exists(os.path.join(STL, i + ".stl"))]
if eksik:
    sh("git", "-C", BP, "sparse-checkout", "add", *["/assets/BodyParts3D_data/stl/%s.stl" % i for i in eksik])
IS = os.path.join(HEDEF, "iskelet"); os.makedirs(IS, exist_ok=True)
for i in kemik:
    d = os.path.join(IS, i + ".stl")
    if not os.path.exists(d): shutil.copy(os.path.join(STL, i + ".stl"), d)
shutil.copy(os.path.join(STL, "FMA7163.stl"), os.path.join(HEDEF, "skin.stl"))
print(len(kemik), "kemik")

# ---- deri: en büyük bağlı parça (iç kabuklar atılır) ----
y = os.path.join(HEDEF, "_deri_temiz.vtp")
if not os.path.exists(y):
    s = pv.read(os.path.join(HEDEF, "skin.stl")).clean().connectivity("largest").extract_surface(algorithm="dataset_surface")
    s.clear_data(); s.save(y)

# ---- iskelet ----
def oku(i): return pv.read(os.path.join(IS, i + ".stl")).clean()
if not os.path.exists(os.path.join(HEDEF, "_iskelet_tf.vtp")):
    tum = pv.merge([oku(i) for i in kemik]); tum.clear_data(); tum.save(os.path.join(HEDEF, "_iskelet.vtp"))
    tf = pv.merge([oku(i) for i in kemik if i not in ("FMA24478", "FMA24481")]); tf.clear_data()
    tf.save(os.path.join(HEDEF, "_iskelet_tf.vtp"))

# ---- eklem merkezleri (orijinal BodyParts3D koordinatı, mm; sağ = -x) ----
def kure(P):
    A = np.c_[2 * P, np.ones(len(P))]; b = (P ** 2).sum(1)
    c = np.linalg.lstsq(A, b, rcond=None)[0]; return c[:3]
def bas(i, mm):                      # kemik başı: en üst noktaya mm yakın noktalara küre
    P = oku(i).points; tep = P[P[:, 2].argmax()]; return kure(P[np.linalg.norm(P - tep, axis=1) < mm])
def alt(i, mm): P = oku(i).points; return P[P[:, 2] < P[:, 2].min() + mm].mean(0)
def ust(i, mm): P = oku(i).points; return P[P[:, 2] > P[:, 2].max() - mm].mean(0)
J = []
J += [bas("FMA24474", 30), bas("FMA24475", 30)]                                                   # kalça
J += [(alt("FMA24474", 20) + ust("FMA24477", 12)) / 2, (alt("FMA24475", 20) + ust("FMA24478", 12)) / 2]  # diz
J += [(alt("FMA24477", 8) + ust("FMA24482", 8)) / 2, (alt("FMA24478", 8) + ust("FMA24483", 8)) / 2]      # bilek
J += [bas("FMA23130", 35), bas("FMA23131", 35)]                                                   # omuz
J += [(alt("FMA23130", 15) + ust("FMA23464", 10)) / 2, (alt("FMA23131", 15) + ust("FMA23465", 10)) / 2]  # dirsek
J = np.array(J); np.save(os.path.join(HEDEF, "_eklemler.npy"), J)
for a, p in zip(("kalcaR", "kalcaL", "dizR", "dizL", "bilekR", "bilekL", "omuzR", "omuzL", "dirsekR", "dirsekL"), J):
    print(a, np.round(p, 1))

# ---- fontlar ----
FD = os.path.join(HEDEF, "fontlar")
if not os.path.exists(os.path.join(FD, "IBMPlexSans-VF.ttf")):
    from fontTools.ttLib import TTFont
    tmp = os.path.join(HEDEF, "_plex"); os.makedirs(tmp, exist_ok=True); os.makedirs(FD, exist_ok=True)
    sh("npm", "pack", "@ibm/plex@6.4.1", cwd=tmp); sh("tar", "xzf", "ibm-plex-6.4.1.tgz", cwd=tmp)
    k = os.path.join(tmp, "package")
    for s, o in [("IBM-Plex-Sans-Variable/fonts/complete/woff2/IBM Plex Sans Var-Roman.woff2", "IBMPlexSans-VF.ttf"),
                 ("IBM-Plex-Serif/fonts/complete/woff2/IBMPlexSerif-MediumItalic.woff2", "IBMPlexSerif-MediumItalic.ttf"),
                 ("IBM-Plex-Serif/fonts/complete/woff2/IBMPlexSerif-SemiBold.woff2", "IBMPlexSerif-SemiBold.ttf")]:
        f = TTFont(os.path.join(k, s)); f.flavor = None; f.save(os.path.join(FD, o))
    shutil.copy(os.path.join(k, "LICENSE.txt"), os.path.join(FD, "OFL.txt"))

# ---- futbolcu3/ içine bağlar ----
for n in ("iskelet", "fontlar", "skin.stl", "_deri_temiz.vtp", "_iskelet.vtp", "_iskelet_tf.vtp", "_eklemler.npy"):
    b = os.path.join(BURA, n)
    if os.path.lexists(b): os.remove(b)
    os.symlink(os.path.join(HEDEF, n), b)
print("tamam:", HEDEF)
