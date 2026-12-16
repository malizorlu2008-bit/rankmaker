"""Pilot: 'Kalsiyum tek başına kemiği korur mu?' — piksel animasyon + 8-bit ses.

Tüm rakamlar 2026-11-28 kemik gönderisinin kısa cevaplarından:
  - 11 çalışma, 43 869 kadın: Ca + D takviyesi omurga/kalça yoğunluğunu anlamlı artırmadı (BMC Musculoskelet Disord 2025)
  - 13 çalışma: egzersiz eklenince bel omurları ve uylukta anlamlı artış (Nutrients 2025)
  - Egzersiz bırakılınca kazanç birkaç ay içinde kademeli geriler
"""
import math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import pikselfont as PF
IMZA = open(os.path.expanduser("~/.reels_imza")).read().strip() if os.path.exists(os.path.expanduser("~/.reels_imza")) else ""  # kanal imzasi depoda tutulmaz

FF = sys.argv[1]
OUT = sys.argv[2]
TMP = os.path.dirname(os.path.abspath(OUT))
FPS = 30
SURE = 28.0
CW, CH = 180, 320
N = int(SURE * FPS)

# ---------- palet ----------
ZEMIN = (14, 16, 38)
IZGARA = (28, 32, 66)
BALON = (34, 30, 80)
KEMIK = (236, 222, 190)
KEMIK_G = (196, 176, 138)
KEMIK_HAT = (60, 40, 40)
DELIK = (92, 60, 70)
GOZ = (30, 20, 30)
YANAK = (240, 150, 150)
SARI = (255, 214, 64)
BEYAZ = (245, 245, 245)
KIRMIZI = (255, 96, 96)
YESIL = (110, 232, 120)
CAMGOB = (90, 220, 255)
GRI = (150, 156, 180)
PLAKA = (180, 40, 60)

# ---------- kemik maskesi ve delikler ----------
def kemik_maskesi():
    m = Image.new("L", (CW, CH), 0)
    d = ImageDraw.Draw(m)
    d.rectangle([79, 132, 101, 242], fill=255)
    for cx, cy in ((81, 128), (99, 128), (81, 246), (99, 246)):
        d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=255)
    return m

MASKE = kemik_maskesi()
M = np.array(MASKE) > 0
HAT = (np.array(MASKE.filter(ImageFilter.MaxFilter(3))) > 0) & ~M
IC = np.array(MASKE.filter(ImageFilter.MinFilter(7))) > 0
rng = random.Random(7)
DELIKLER = []
for y in range(118, 258, 5):
    for x in range(70, 112, 5):
        ox = x + (2 if (y // 5) % 2 else 0)
        if IC[y, ox] and IC[y + 1, ox + 1] and not (82 <= ox <= 98 and 162 <= y <= 186):
            DELIKLER.append((ox, y))
rng.shuffle(DELIKLER)

def kemik_katmani(yogunluk, yuz):
    img = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    a = np.zeros((CH, CW, 4), np.uint8)
    a[M] = KEMIK + (255,)
    # sol kenar gölgesi (dithering)
    ys, xs = np.nonzero(M)
    for y, x in zip(ys, xs):
        if not M[y, max(x - 3, 0)] and (x + y) % 2 == 0:
            a[y, x, :3] = KEMIK_G
        if not M[y, min(x + 2, CW - 1)]:
            a[y, x, :3] = KEMIK_G
    a[HAT] = KEMIK_HAT + (255,)
    img = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(img)
    dolu = int(round(yogunluk * len(DELIKLER)))
    for x, y in DELIKLER[dolu:]:
        d.rectangle([x, y, x + 1, y + 1], fill=DELIK)
    # yüz
    ex = (85, 94)
    if yuz == "zor":
        for x in ex:
            d.point([(x - 1, 170), (x, 171), (x - 1, 172)] if x == 85 else [(x + 1, 170), (x, 171), (x + 1, 172)], fill=GOZ)
    else:
        for x in ex:
            d.rectangle([x - 1, 169, x, 171], fill=GOZ)
            d.point((x - 1, 169), fill=BEYAZ)
    d.rectangle([82, 174, 83, 175], fill=YANAK)
    d.rectangle([96, 174, 97, 175], fill=YANAK)
    if yuz == "mutlu":
        d.point([(87, 176), (88, 177), (89, 177), (90, 177), (91, 177), (92, 176)], fill=GOZ)
    elif yuz == "uzgun":
        d.point([(87, 178), (88, 177), (89, 177), (90, 177), (91, 177), (92, 178)], fill=GOZ)
    elif yuz == "zor":
        d.rectangle([87, 176, 92, 178], fill=GOZ)
    else:
        d.line([(87, 177), (92, 177)], fill=GOZ)
    return img

# ---------- sprite'lar ----------
def sut_kutusu(d, x, y):
    d.polygon([(x, y + 6), (x + 7, y), (x + 14, y + 6)], fill=(210, 220, 240))
    d.rectangle([x, y + 6, x + 14, y + 26], fill=BEYAZ)
    d.rectangle([x, y + 12, x + 14, y + 18], fill=(70, 130, 230))
    d.rectangle([x + 5, y - 2, x + 8, y + 1], fill=(70, 130, 230))
    d.rectangle([x - 1, y + 6, x - 1, y + 26], fill=GOZ)
    d.rectangle([x + 15, y + 6, x + 15, y + 26], fill=GOZ)

def hap(d, x, y):
    d.rectangle([x, y, x + 4, y + 4], fill=(255, 190, 60))
    d.rectangle([x + 5, y, x + 9, y + 4], fill=(240, 240, 240))
    d.rectangle([x, y + 5, x + 9, y + 5], fill=GOZ)

def halter(d, x, y):
    d.rectangle([x - 34, y - 1, x + 34, y + 1], fill=GRI)
    for sx in (-30, 24):
        d.rectangle([x + sx, y - 11, x + sx + 6, y + 11], fill=PLAKA)
        d.rectangle([x + sx, y - 11, x + sx + 1, y + 11], fill=(230, 90, 100))
    for sx in (-36, 37):
        d.rectangle([x + sx, y - 2, x + sx + 1, y + 2], fill=GRI)

def hucre(d, x, y, faz):
    x, y = int(x), int(y)
    d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=CAMGOB)
    d.point([(x - 1, y - 1), (x + 1, y - 1)], fill=GOZ)
    if faz % 10 < 5:
        d.point((x - 3, y + 3), fill=CAMGOB)

# ---------- yardımcılar ----------
def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)

def lerp(a, b, t):
    return a + (b - a) * t

def arka_plan(fr):
    img = Image.new("RGB", (CW, CH), ZEMIN)
    d = ImageDraw.Draw(img)
    for y in range(4, CH, 10):
        for x in range(4, CW, 10):
            d.point((x, y), fill=IZGARA)
    for i in range(6):
        r = 6 + (i * 5) % 11
        cx = (i * 47 + fr * (0.15 + i * 0.03)) % (CW + 40) - 20
        cy = (i * 71 + 30) % CH
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=BALON)
    return img

def metin_blogu(d, ogeler, fr_ici):
    """ogeler: [(metin, olcek, renk)] — üstte ortalı; ilk 3 karede zıplama."""
    y = 24 - (2 if fr_ici < 3 else 0)
    for s, o, r in ogeler:
        for satir in PF.sar(s, o, 168):
            x = (CW - PF.genislik(satir, o)) // 2
            PF.ciz(d, satir, x, y, o, r)
            y += PF.SATIR * o + 2
        y += 4

def olcer(d, yogunluk):
    x0, y0, x1, y1 = 20, 140, 30, 240
    d.rectangle([x0 - 1, y0 - 1, x1 + 1, y1 + 1], fill=GOZ)
    d.rectangle([x0, y0, x1, y1], fill=(40, 40, 70))
    h = int((y1 - y0) * yogunluk)
    renk = KIRMIZI if yogunluk < 0.42 else (SARI if yogunluk < 0.65 else YESIL)
    d.rectangle([x0, y1 - h, x1, y1], fill=renk)
    for yy in range(y0 + 10, y1, 12):
        d.line([(x0, yy), (x0 + 2, yy)], fill=GOZ)
    PF.ciz(d, "KEMİK", 11, 124, 1, GRI)
    PF.ciz(d, "GÜCÜ", 14, 244, 1, GRI)

# ---------- zaman çizelgesi ----------
METINLER = [  # (başla, bitir, öğeler)
    (0.0, 2.6, [("KALSİYUM KEMİĞE", 2, BEYAZ), ("YETER Mİ?", 3, SARI)]),
    (2.6, 5.0, [("SADECE KALSİYUM", 2, BEYAZ), ("+ D VİTAMİNİ TAKVİYESİ", 1, SARI)]),
    (5.0, 7.0, [("11 ÇALIŞMA", 2, SARI), ("43.869 KADIN", 2, BEYAZ)]),
    (7.0, 9.0, [("OMURGA VE KALÇADA", 1, BEYAZ), ("ANLAMLI ARTIŞ YOK", 2, KIRMIZI)]),
    (9.0, 11.6, [("YÜK BİNİNCE...", 2, SARI)]),
    (11.6, 14.0, [("KEMİK HÜCRELERİ", 2, CAMGOB), ("ÇALIŞMAYA BAŞLAR", 1, BEYAZ)]),
    (14.0, 17.4, [("13 ÇALIŞMA: EGZERSİZ EKLENİNCE", 1, SARI), ("KADINLARDA BEL VE UYLUKTA", 1, BEYAZ), ("ANLAMLI ARTIŞ", 2, YESIL)]),
    (17.4, 19.4, [("EGZERSİZİ BIRAKINCA?", 2, SARI)]),
    (21.4, 23.0, [("KAZANÇ AYLAR İÇİNDE", 1, BEYAZ), ("GERİLER", 2, KIRMIZI)]),
    (23.0, 25.4, [("KALSİYUM TEK BAŞINA YETMEZ", 1, KIRMIZI), ("KEMİK YÜK İSTER", 2, YESIL)]),
    (25.4, 27.6, [("23 MAKALE", 2, SARI), ("KAYNAKLAR GÖNDERİDE", 1, BEYAZ), ("SPOR YAPMAYAN ARKADAŞINA GÖNDER", 1, CAMGOB)]),
    (27.6, 28.01, [("KALSİYUM KEMİĞE", 2, BEYAZ), ("YETER Mİ?", 3, SARI)]),
]

def yogunluk(t):
    if t < 2.6: return 0.30
    if t < 9.0: return lerp(0.30, 0.32, ease((t - 2.6) / 6))
    if t < 10.0: return 0.32
    if t < 17.2: return lerp(0.32, 0.80, (t - 10.0) / 7.2)
    if t < 19.4: return 0.80
    if t < 21.4: return lerp(0.80, 0.50, (t - 19.4) / 2.0)
    if t < 27.0: return 0.50
    return lerp(0.50, 0.30, ease((t - 27.0) / 0.6))

TEKRAR_BAS, TEKRAR_SURE, TEKRAR_SAYI = 10.0, 0.8, 9

def kare(fr):
    t = fr / FPS
    img = arka_plan(fr)
    d = ImageDraw.Draw(img)
    yg = yogunluk(t)
    olcer(d, yg)

    # yüz
    if t < 2.6: yuz = "duz"
    elif t < 7.0: yuz = "duz"
    elif t < 9.0: yuz = "uzgun"
    elif t < 17.4: yuz = "mutlu"
    elif t < 23.0: yuz = "uzgun"
    else: yuz = "mutlu"

    # halter konumu ve ezilme
    ezil, sars, hy = 1.0, 0, None
    if 9.0 <= t < 10.0:
        u = (t - 9.0) / 0.35
        hy = lerp(-30, 108, min(1, u * u))
        if u >= 1:
            k = (t - 9.35) * FPS
            if k < 5: ezil, sars, yuz = 0.9, (2 if int(k) % 2 else -2), "zor"
    elif 10.0 <= t < 17.4:
        k = (t - TEKRAR_BAS) / TEKRAR_SURE
        faz = k - math.floor(k)
        hy = 108 - 8 * math.sin(math.pi * faz)
        if faz < 0.18 and k < TEKRAR_SAYI:
            ezil, yuz = 0.95, "zor"
    elif 17.4 <= t < 18.2:
        hy = lerp(108, -40, ease((t - 17.4) / 0.8))

    kat = kemik_katmani(yg, yuz)
    if ezil != 1.0:
        alt = 260
        h = int(CH * ezil)
        kat = kat.resize((CW, h), Image.NEAREST)
        tuval = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        tuval.paste(kat, (0, CH - h - int((CH - alt) * (1 - ezil))))
        kat = tuval
    img.paste(kat, (sars, 0), kat)
    d = ImageDraw.Draw(img)

    # süt ve hap (0.2-8.6)
    tt = t - SURE if t >= SURE - 0.4 else t
    if -0.4 <= tt < 8.8:
        if tt < 0.2:
            u = (tt + 0.4) / 0.6
            ky = lerp(-30, 100, u * u)
        elif tt < 8.4:
            ky = 100 + (2 if 0.2 <= tt < 0.3 else 0)
        else:
            ky = lerp(100, -40, ease((tt - 8.4) / 0.4))
        sut_kutusu(d, 30, int(ky))
        hap(d, 122, int(ky) + 12)
        # damlalar
        if 2.6 <= t < 8.3:
            for i in range(12):
                faz = ((t - 2.6) * 1.6 + i / 12) % 1.0
                x = 66 + (i * 37) % 48
                y = int(lerp(106, 118, faz))
                if y < 118:
                    d.rectangle([x, y, x + 1, y + 1], fill=BEYAZ if i % 2 else (255, 200, 90))

    # kemik hücreleri (osteoblast) — tekrarlar boyunca deliklere uçar
    if 11.0 <= t < 17.4:
        for i in range(8):
            faz = ((t - 11.0) * 0.9 + i / 8) % 1.0
            hx, hyy = DELIKLER[(i * 13 + int((t - 11) * 0.9 + i / 8) * 7) % len(DELIKLER)]
            sx = 44 if i % 2 == 0 else 136
            sy = 140 + (i * 23) % 110
            hucre(d, lerp(sx, hx, ease(faz)), lerp(sy, hyy, ease(faz)), fr + i)

    if hy is not None:
        halter(d, 90, int(hy) + sars)

    # KAMERA: viral orneklerdeki gibi hucre sahnesinde kemigin icine yaklas,
    # carpmada kisa bir "punch-in" ve beyaz flas. Arayuz (metin, sayac) kamera
    # disinda cizildigi icin kirpilmiyor.
    z = 1.0
    if 9.33 <= t < 9.55: z = 1.12
    if 11.6 <= t < 14.2:
        z = 1 + 0.8 * (ease((t - 11.6) / 0.8) if t < 13.6 else 1 - ease((t - 13.6) / 0.6))
    if z > 1.001:
        cx, cy = 90, 196
        w, h = CW / z, CH / z
        x0 = max(0, min(CW - w, cx - w / 2)); y0 = max(0, min(CH - h, cy - h / 2))
        img = img.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((CW, CH), Image.NEAREST)
    if 9.33 <= t < 9.43:
        img = Image.blend(img, Image.new("RGB", (CW, CH), (255, 250, 230)), 0.55)
    d = ImageDraw.Draw(img)

    # tekrar sayacı
    if 10.0 <= t < 17.4:
        n = min(TEKRAR_SAYI, int((t - TEKRAR_BAS) / TEKRAR_SURE) + 1)
        PF.ciz(d, "TEKRAR", 116, 150, 1, CAMGOB)
        PF.ciz(d, str(n), 122, 162, 3, BEYAZ)

    # ay sayacı
    if 19.4 <= t < 21.4:
        ay = min(6, int((t - 19.4) / (2.0 / 6)) + 1)
        PF.ciz(d, "%d. AY" % ay, (CW - PF.genislik("%d. AY" % ay, 3)) // 2, 34, 3, SARI)
        PF.ciz(d, "EGZERSİZ YOK", (CW - PF.genislik("EGZERSİZ YOK", 1)) // 2, 72, 1, GRI)

    # metin
    for bas, bit, ogeler in METINLER:
        if bas <= t < bit:
            metin_blogu(d, ogeler, int((t - bas) * FPS))

    PF.ciz(d, IMZA.upper(), (CW - PF.genislik(IMZA.upper(), 1)) // 2, 270, 1, (120, 126, 170), golge=None)
    return img

# ---------- ses ----------
SR = 44100

def kare_dalga(f, n, duty=0.5):
    t = np.arange(n) / SR
    return np.where((t * f) % 1.0 < duty, 1.0, -1.0)

def zarf(n, atak=0.005, birak=0.05):
    e = np.ones(n)
    a = int(atak * SR); r = int(birak * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r and r < n: e[-r:] = np.linspace(1, 0, r)
    return e

def nota(m):
    return 440.0 * 2 ** ((m - 69) / 12)

def muzik():
    n = int(SURE * SR)
    out = np.zeros(n)
    bpm = 120
    sekizlik = 60 / bpm / 2
    akorlar = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]
    adim = 0
    t = 0.0
    while t < SURE - 1e-6:
        olcu = int(t // 2.0) % 4
        kok, akor = akorlar[olcu]
        i0 = int(t * SR); ln = int(sekizlik * SR)
        if i0 + ln > n: ln = n - i0
        # bas
        b = kare_dalga(nota(kok - 12 + (12 if adim % 2 else 0)), ln, 0.5) * zarf(ln, 0.002, 0.08) * 0.10
        # arpej (25% duty)
        a = kare_dalga(nota(akor[adim % 3] + 12), ln, 0.25) * zarf(ln, 0.002, 0.12) * 0.05
        out[i0:i0 + ln] += b + a
        # davul: her vuruşta hi-hat, 1 ve 3'te kick
        if adim % 2 == 0:
            hl = int(0.03 * SR)
            out[i0:i0 + hl] += np.random.RandomState(adim).uniform(-1, 1, hl) * np.linspace(1, 0, hl) * 0.04
        if adim % 4 == 0:
            kl = int(0.12 * SR)
            tt = np.arange(kl) / SR
            out[i0:i0 + kl] += np.sin(2 * np.pi * (120 - 400 * tt) * tt) * np.linspace(1, 0, kl) * 0.18
        adim += 1
        t += sekizlik
    return out

def sfx_ekle(out, bas, ses):
    i0 = int(bas * SR)
    son = min(len(out), i0 + len(ses))
    out[i0:son] += ses[:son - i0]

def tarama(f0, f1, sure, duty=0.5, gurultu=0.0, vol=0.3):
    n = int(sure * SR)
    tt = np.arange(n) / SR
    f = np.linspace(f0, f1, n)
    faz = np.cumsum(f) / SR
    s = np.where(faz % 1.0 < duty, 1.0, -1.0)
    if gurultu:
        s = s * (1 - gurultu) + np.random.RandomState(1).uniform(-1, 1, n) * gurultu
    return s * zarf(n, 0.002, sure * 0.6) * vol

def gumm(vol=0.5, sure=0.35):
    n = int(sure * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * (90 - 120 * tt) * tt) + np.random.RandomState(2).uniform(-1, 1, n) * 0.4 * np.exp(-tt * 30)
    return s * np.exp(-tt * 9) * vol

def jingle(notalar, aralik=0.07, vol=0.18, duty=0.25):
    parca = []
    for m in notalar:
        ln = int(aralik * SR * 1.6)
        parca.append((m, ln))
    n = int((len(notalar) * aralik + 0.2) * SR)
    s = np.zeros(n)
    for i, (m, ln) in enumerate(parca):
        i0 = int(i * aralik * SR)
        s[i0:i0 + ln] += kare_dalga(nota(m), ln, duty) * zarf(ln, 0.002, 0.08) * vol
    return s

def ses_yap(yol):
    out = muzik()
    sfx_ekle(out, 0.0, tarama(1200, 400, 0.18, duty=0.25, vol=0.12))  # kutu dusuyor
    sfx_ekle(out, 0.2, gumm(0.35, 0.18))                              # kutu indi
    sfx_ekle(out, 0.2, tarama(500, 1100, 0.08, vol=0.18))
    for bas, _, _ in METINLER:                                      # metin blip
        sfx_ekle(out, bas, tarama(1400, 1800, 0.05, duty=0.25, vol=0.12))
    for k in range(int((8.3 - 2.6) / 0.35)):                        # damlalar
        sfx_ekle(out, 2.6 + k * 0.35, tarama(1800, 1200, 0.04, duty=0.25, vol=0.05))
    sfx_ekle(out, 7.0, jingle([64, 60, 55], 0.12, 0.16, 0.5))       # "olmadı"
    sfx_ekle(out, 9.33, gumm(0.7, 0.5))                             # halter düştü
    for k in range(TEKRAR_SAYI):
        sfx_ekle(out, TEKRAR_BAS + k * TEKRAR_SURE, gumm(0.3, 0.2))
        sfx_ekle(out, TEKRAR_BAS + k * TEKRAR_SURE + 0.05, tarama(600 + k * 60, 900 + k * 60, 0.06, duty=0.25, vol=0.08))
    sfx_ekle(out, 14.0, jingle([72, 76, 79, 84], 0.07, 0.18))       # anlamlı artış
    sfx_ekle(out, 17.4, tarama(200, 1200, 0.4, gurultu=0.5, vol=0.12))  # halter kalkıyor
    for k in range(6):
        sfx_ekle(out, 19.4 + k * (2.0 / 6), tarama(1000, 1000, 0.03, duty=0.5, vol=0.1))
    sfx_ekle(out, 21.4, jingle([67, 63, 60, 55], 0.12, 0.16, 0.5))  # geriler
    sfx_ekle(out, 23.0, jingle([60, 64, 67, 72, 76], 0.06, 0.18))
    sfx_ekle(out, 27.62, tarama(1200, 400, 0.18, duty=0.25, vol=0.12))  # dongu: kutu yeniden dusuyor
    sfx_ekle(out, 11.6, tarama(300, 1400, 0.6, duty=0.5, gurultu=0.2, vol=0.10))  # yakinlasma
    # kenarları yumuşat, normalize
    out /= max(1e-9, np.max(np.abs(out))) / 0.85
    pcm = (out * 32767).astype(np.int16)
    with wave.open(yol, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())

if __name__ == "__main__":
    wav = os.path.join(TMP, "_ses.wav")
    ses_yap(wav)
    if "--kare" in sys.argv:
        for s in (0.1, 1.0, 6.0, 9.36, 12.8, 15.0, 20.0, 24.0, 26.0, 27.9):
            kare(int(s * FPS)).resize((CW * 3, CH * 3), Image.NEAREST).save(os.path.join(TMP, "_k%04.1f.png" % s))
        sys.exit()
    p = subprocess.Popen([FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (CW, CH),
                          "-r", str(FPS), "-i", "-", "-i", wav,
                          "-vf", "scale=1080:1920:flags=neighbor",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for fr in range(N):
        p.stdin.write(kare(fr).tobytes())
    p.stdin.close()
    err = p.stderr.read().decode()[-600:]
    print("ffmpeg:", p.wait(), "" if p.returncode == 0 else err)
