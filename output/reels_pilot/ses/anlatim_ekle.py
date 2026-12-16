#!/usr/bin/env python3
"""ElevenLabs ile kullanıcının klon sesinden anlatım üretir ve videoya yerleştirir.

Gizli anahtar ASLA ekrana yazılmaz, koda gömülmez: ~/.elevenlabs_key dosyasından okunur
(dosyayı kullanıcı kendisi oluşturur). Ses kimliği gizli değildir: ~/.elevenlabs_voice_id.

Kullanım:
  python3 anlatim_ekle.py <ffmpeg> <video.mp4> <anlatim.txt> <çıktı.mp4>
anlatim.txt: her satır "başlangıç_saniyesi | metin"; '#' ile başlayan satırlar yorum.
"""
import json, os, subprocess, sys, urllib.request, urllib.error, uuid

FF, VIDEO, METIN, CIKTI = sys.argv[1:5]
ANAHTAR_DOSYA = os.path.expanduser("~/.elevenlabs_key")
SES_DOSYA = os.path.expanduser("~/.elevenlabs_voice_id")
if not os.path.exists(ANAHTAR_DOSYA) or not os.path.exists(SES_DOSYA):
    sys.exit("Eksik: ~/.elevenlabs_key ve/veya ~/.elevenlabs_voice_id")
ANAHTAR = open(ANAHTAR_DOSYA).read().strip()
SES = open(SES_DOSYA).read().strip()
IS = os.path.join(os.path.dirname(os.path.abspath(CIKTI)), "_anlatim_parcalar")
os.makedirs(IS, exist_ok=True)

satirlar = []
for l in open(METIN, encoding="utf-8"):
    l = l.strip()
    if not l or l.startswith("#"): continue
    bas, yazi = l.split("|", 1)
    satirlar.append((float(bas), yazi.strip()))

# YÖNTEM H (kullanıcı seçti, 2026-11-28): anadil anlatıcı ("Will", Amerikan) okur, ses rengi kullanıcının klonuna
# çevrilir (speech-to-speech). Telaffuz anadil gibi, ses kullanıcının.
KAYNAK_ADI = "Will"
def _istek(url, govde, tur="application/json"):
    req = urllib.request.Request(url, data=govde, method="POST", headers={"xi-api-key": ANAHTAR, "Content-Type": tur})
    try:
        with urllib.request.urlopen(req, timeout=180) as r: return r.read()
    except urllib.error.HTTPError as e:
        sys.exit("ElevenLabs hatası %d: %s" % (e.code, e.read().decode(errors="ignore")[:300]))
def _kaynak_ses():
    req = urllib.request.Request("https://api.elevenlabs.io/v1/voices", headers={"xi-api-key": ANAHTAR})
    for x in json.load(urllib.request.urlopen(req))["voices"]:
        if x["name"].split()[0] == KAYNAK_ADI and x.get("category") == "premade": return x["voice_id"]
    sys.exit("kaynak ses bulunamadı")
KAYNAK = None
def uret(i, yazi, onceki, sonraki):
    global KAYNAK
    yol = os.path.join(IS, "%02d.mp3" % i)
    if os.path.exists(yol): return yol                       # tekrar çalıştırmada kredi harcama
    KAYNAK = KAYNAK or _kaynak_ses()
    ham = _istek("https://api.elevenlabs.io/v1/text-to-speech/%s?output_format=mp3_44100_128" % KAYNAK,
                 json.dumps({"text": yazi, "model_id": "eleven_multilingual_v2", "previous_text": onceki, "next_text": sonraki,
                             "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}).encode())
    s = uuid.uuid4().hex
    govde = b"".join([("--%s\r\nContent-Disposition: form-data; name=\"model_id\"\r\n\r\neleven_multilingual_sts_v2\r\n" % s).encode(),
        ("--%s\r\nContent-Disposition: form-data; name=\"voice_settings\"\r\n\r\n%s\r\n" % (s, json.dumps({"stability": 0.5, "similarity_boost": 0.9}))).encode(),
        ("--%s\r\nContent-Disposition: form-data; name=\"audio\"; filename=\"k.mp3\"\r\nContent-Type: audio/mpeg\r\n\r\n" % s).encode(),
        ham, ("\r\n--%s--\r\n" % s).encode()])
    open(yol, "wb").write(_istek("https://api.elevenlabs.io/v1/speech-to-speech/%s?output_format=mp3_44100_128" % SES, govde,
                                 "multipart/form-data; boundary=%s" % s))
    return yol

parcalar = []
for i, (bas, yazi) in enumerate(satirlar):
    onceki = satirlar[i - 1][1] if i else ""
    sonraki = satirlar[i + 1][1] if i + 1 < len(satirlar) else ""
    parcalar.append((bas, uret(i, yazi, onceki, sonraki)))
    print("ses %d/%d hazır" % (i + 1, len(satirlar)), flush=True)

# miks: müzik anlatım sırasında kısılır (sidechain), anlatım başlangıç saniyelerine yerleşir
girdi = ["-i", VIDEO]
for _, y in parcalar: girdi += ["-i", y]
gecikmeli = ";".join("[%d:a]adelay=%d|%d,volume=1.0[a%d]" % (i + 1, int(b * 1000), int(b * 1000), i) for i, (b, _) in enumerate(parcalar))
anlatim = "".join("[a%d]" % i for i in range(len(parcalar))) + "amix=inputs=%d:normalize=0[ses]" % len(parcalar)
filtre = (gecikmeli + ";" + anlatim + ";[ses]asplit=2[ses1][ses2];"
          # müzik baştan alçak (-11 dB) ve konuşurken ayrıca kısılır (yavaş bırakma: ani ses değişimi olmasın);
          # anlatım +2 dB öne alınır. Kullanıcı: "efektler sesimi kapatıyor, ses anlık değişiyor" (2026-11-28)
          "[0:a]volume=0.28[m0];[m0][ses1]sidechaincompress=threshold=0.02:ratio=6:attack=60:release=900:makeup=1[muzik];"
          "[ses2]volume=1.25[ses3];[muzik][ses3]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[son]")
cmd = [FF, "-y", "-loglevel", "error"] + girdi + ["-filter_complex", filtre, "-map", "0:v", "-map", "[son]",
       "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", CIKTI]
subprocess.run(cmd, check=True)
print("tamam:", CIKTI)
