"""Klip sesinde MUZIK var mi? (telif/Content ID riski) — yalniz numpy + ffmpeg.

NEDEN (2026-12-17, Studio olcumu): kanalin ~141 videosunda hak talebi var ve
baktigimiz taleplerin HEPSI SES: "Wrecking Ball" (Miley Cyrus), "Paloma Blanca",
"Pirate Token" (bir Fortnite videosunda). Goruntu talebi yok. Bu klipler
TikTok'ta "orijinal ses" isaretli oldugu icin discovery.is_original_sound()
onlari GECIRIYOR: kullanici kendi videosunu cekerken arkada sarki caliyor ya
da oyunun ustune sarki koyup "orijinal ses" diye yukluyor. Yani music_info
bayragi tek basina yetmiyor; sesin KENDISINE bakmak gerekiyor.

Ne yapilmaz: sarkiyi Content ID'den kacirmak icin perdesini/hizini degistirmek.
Bu tespit edilen muzigi KALDIRMAK (klibi susturmak) icindir, gizlemek icin degil.

Yontem: muzigi konusmadan ve oyun/ortam sesinden ayiran uc olcu.
  - tonal  : spektral duzluk dusuk kare orani (nota/akor = keskin tepeler)
  - surek  : ardisik karelerin kroma (12 nota sinifi) benzerligi — muzikte
             notalar suruyor, konusmada perde hizla kayiyor
  - ritim  : vurgu zarfinin 60-180 BPM araliginda otokorelasyon tepesi
Skor 0..1. Esik olcumle belirlenir (bkz. ESIK); kalibrasyon notu asagida.
"""
import subprocess

import numpy as np

SR = 22050
N_FFT = 2048
HOP = 512


def _ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def ses_oku(path, start=0.0, length=None):
    """mono float32 SR Hz. Ses yoksa bos dizi."""
    cmd = [_ffmpeg(), "-v", "error", "-ss", f"{start:.3f}", "-i", path]
    if length:
        cmd += ["-t", f"{length:.3f}"]
    cmd += ["-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        return np.zeros(0, dtype=np.float32)
    return np.frombuffer(r.stdout, dtype=np.float32)


def _stft(x):
    n = 1 + (len(x) - N_FFT) // HOP
    if n < 8:
        return None
    idx = np.arange(N_FFT)[None, :] + HOP * np.arange(n)[:, None]
    return np.abs(np.fft.rfft(x[idx] * np.hanning(N_FFT), axis=1)).astype(np.float32)


def olc(x):
    """{'tonal','surek','ritim','skor','sessiz'} — x: mono SR Hz."""
    if len(x) < SR or float(np.sqrt(np.mean(x ** 2))) < 1e-3:
        return {"tonal": 0.0, "surek": 0.0, "ritim": 0.0, "skor": 0.0, "sessiz": True}
    S = _stft(x)
    if S is None:
        return {"tonal": 0.0, "surek": 0.0, "ritim": 0.0, "skor": 0.0, "sessiz": True}
    f = np.fft.rfftfreq(N_FFT, 1 / SR)
    band = (f >= 100) & (f <= 5000)
    B = S[:, band] + 1e-9
    enerji = B.sum(axis=1)
    canli = enerji > np.percentile(enerji, 20) * 0.5 + 1e-6
    duzluk = np.exp(np.mean(np.log(B), axis=1)) / np.mean(B, axis=1)
    tonal = float(np.mean(duzluk[canli] < 0.08)) if canli.any() else 0.0

    # kroma: her bin en yakin nota sinifina
    fb = f[band]
    nota = np.mod(np.round(12 * np.log2(fb / 440.0)), 12).astype(int)
    C = np.zeros((B.shape[0], 12), dtype=np.float32)
    for k in range(12):
        C[:, k] = (B[:, nota == k] ** 2).sum(axis=1)
    C /= np.linalg.norm(C, axis=1, keepdims=True) + 1e-9
    benz = np.sum(C[1:] * C[:-1], axis=1)
    surek = float(np.mean(benz[canli[1:]] > 0.9)) if canli[1:].any() else 0.0

    # ritim: spektral aki otokorelasyonu, 60-180 BPM
    aki = np.maximum(np.diff(np.log1p(S), axis=0), 0).sum(axis=1)
    aki = aki - aki.mean()
    ac = np.correlate(aki, aki, mode="full")[len(aki) - 1:]
    ac = ac / (ac[0] + 1e-9)
    kare_sn = SR / HOP
    lo, hi = int(kare_sn * 60 / 180), int(kare_sn * 60 / 60)
    ritim = float(max(0.0, ac[lo:hi + 1].max())) if hi < len(ac) else 0.0

    skor = 0.4 * tonal + 0.35 * surek + 0.25 * min(1.0, ritim / 0.5)
    return {"tonal": round(tonal, 3), "surek": round(surek, 3), "ritim": round(ritim, 3),
            "skor": round(float(skor), 3), "sessiz": False}


def klip_skoru(path, start=0.0, length=None):
    return olc(ses_oku(path, start, length))
