"""futbolcu3 three.js hattı: Python tarafının paylaşılan parçaları.

- yukle(): futbolcu.py'nin tibia/kesit/doku kısmını ve futbolcu3.py'nin dünya çerçevesi + zaman çizelgesi
  fonksiyonlarını tek bir sözlüğe (g) yükler (aynı hikâye, zamanlama, kamera).
- Kemik iskeleti: KEMIKLER (ad, ebeveyn, eklem). Poz -> her kemiğin yerel kuaterniyonu.
  Aynı dönüşler three.js'te SkinnedMesh'e uygulanır; numpy LBS burada yalnız ölçüm/kontrol için.
"""
import math, os
import numpy as np
from scipy.spatial.transform import Rotation

BURA = os.path.dirname(os.path.abspath(__file__))
F3 = os.path.dirname(BURA)

_BASLIK = ("import glob, math, os, subprocess, sys, wave\nimport numpy as np\nimport pyvista as pv\n"
           "from PIL import Image, ImageDraw, ImageFont, ImageFilter\nfrom skimage import filters\n"
           "from scipy.spatial.transform import Rotation, Slerp\nimport vtk\n")


def _parca(src, bas, son):
    i = src.index(bas)
    j = src.index(son, i) if son else len(src)
    return src[i:j]


def yukle(zaman=True):
    g = {"__file__": os.path.join(F3, "futbolcu3.py"), "__name__": "futbolcu3_ortak"}
    f1 = open(os.path.join(F3, "futbolcu.py"), encoding="utf-8").read()
    govde = f1.split("FF, OUT = sys.argv[1], sys.argv[2]")[1]
    exec(_BASLIK + govde.split("# ---------------- stadyum ----------------")[0], g)
    exec("def odak" + govde.split("def odak")[1].split("# ---------------- ses")[0], g)
    f3 = open(os.path.join(F3, "futbolcu3.py"), encoding="utf-8").read()
    exec("SURE = 58.0; N = int(SURE * FPS)\n" + _parca(f3, "# ---------------- dünya çerçevesi", "class Poz:"), g)
    if zaman:
        exec(_parca(f3, "def jonglor", "# rakip pozu"), g)
        exec(_parca(f3, "HEDEF = ", "# ---------------- sahne"), g)
        exec(_parca(f3, "# ---------------- zaman çizelgesi", "def kare(fr):"), g)
        exec(_parca(f3, "def yazi_katmani", "if __name__"), g)
    return g


# ---------------- iskelet ----------------
# (ad, ebeveyn, eklem anahtarı) — eklemler _eklemler.npy (orijinal BodyParts3D mm)
KEMIKLER = [("kok", -1, "PELVIS"),
            ("uylukR", 0, "kalcaR"), ("baldirR", 1, "dizR"),
            ("uylukL", 0, "kalcaL"), ("baldirL", 3, "dizL"),
            ("kolR", 0, "omuzR"), ("onkolR", 5, "dirsekR"),
            ("kolL", 0, "omuzL"), ("onkolL", 7, "dirsekL")]
NK = len(KEMIKLER)

# el uyluktan ayrık dursun: temel kol açıklığı ve hafif dirsek bükümü (radyan)
TEMEL_ACIK = math.radians(9.0)
TEMEL_DIRSEK = math.radians(-14.0)


def eklemler(J, PELVIS):
    return np.array([PELVIS if k == "PELVIS" else J[k] for _, _, k in KEMIKLER], float)


def _q(R):
    return Rotation.from_matrix(R).as_quat()  # x, y, z, w


def _rx(a): return Rotation.from_rotvec([a, 0, 0]).as_matrix()
def _ry(a): return Rotation.from_rotvec([0, a, 0]).as_matrix()


def poz_dondur(kalca=(0, 0), diz=(0, 0), omuz=(0, 0), acik=(0.0, 0.0), dirsek=(0.0, 0.0), kok=np.eye(3)):
    """Eski Poz.uygula ile aynı işaretler: kalca/diz/omuz x-ekseni (negatif = öne), acik kolu yana açar.
    Dönen: (NK,3,3) yerel dönüş matrisleri."""
    R = np.tile(np.eye(3), (NK, 1, 1))
    R[0] = kok
    for i, (u, b) in enumerate(((1, 2), (3, 4))):
        R[u] = _rx(kalca[i]); R[b] = _rx(diz[i])
    for i, (k, o) in enumerate(((5, 6), (7, 8))):
        yan = (acik[i] + TEMEL_ACIK) * (-1 if i == 0 else 1)
        R[k] = _rx(omuz[i]) @ _ry(-yan)
        R[o] = _rx(dirsek[i] + TEMEL_DIRSEK)
    return R


def dunya_matrisleri(R, JE, kok_konum=None):
    """Yerel dönüşlerden kemik dünya dönüşleri (dinlenme konumu eklemde, dönüş eklem etrafında).
    Dönen: (NK,4,4) — dinlenme uzayından poz uzayına."""
    M = np.zeros((NK, 4, 4))
    G = [None] * NK  # global: (Rg, tg) kemik yerel->dünya, kemik orijini eklemde
    for i, (_, e, _) in enumerate(KEMIKLER):
        if e < 0:
            Rg = R[i]; tg = JE[i] if kok_konum is None else np.asarray(kok_konum, float)
        else:
            Rp, tp = G[e]; Rg = Rp @ R[i]; tg = Rp @ (JE[i] - JE[e]) + tp
        G[i] = (Rg, tg)
        m = np.eye(4); m[:3, :3] = Rg; m[:3, 3] = tg - Rg @ JE[i]
        M[i] = m
    return M


def lbs(P, idx, w, M):
    out = np.zeros_like(P)
    for k in range(idx.shape[1]):
        Mi = M[idx[:, k]]
        out += w[:, k:k + 1] * (np.einsum("nij,nj->ni", Mi[:, :3, :3], P) + Mi[:, :3, 3])
    return out


def kuaterniyonlar(R):
    return [list(map(float, _q(r))) for r in R]
