# Seedance 2.5 ile futbolcu videosu: kesintisiz plan

Kullanıcının istekleri: tüm video Seedance ile üretilecek, kesintisiz olacak, oyuncu/forma her sahnede aynı kalacak, prompt ve referans buna göre verilecek.
Üretim ücretsiz hakla, Chrome'daki claude.ai sohbetinden (Higgsfield) yapılır; Claude Code'da ücretsiz hak kapalı.

## Karakter sabitleri (her prompta aynen girer)
- KURBAN: kel, ten rengi 3D manken oyuncu; BORDO/koyu kırmızı forma (#7C2A2C), LACİVERT şort, bordo tozluk, siyah krampon.
- RAKİP: BEYAZ forma, KOYU YEŞİL şort, beyaz tozluk, siyah krampon.
- Ortam: gece, ışıklı stadyum, şeritli çim.

## Adımlar
1. Yazısız referans render: ref/yazisiz.mp4 (YAZISIZ=1 futbolcu3.py; rakip beyaz/yeşil).
2. Parça 1 (0–29 sn): omni_reference, start_image = yazısız 0.5 sn karesi, video_references = yazısız 0–14.5 ve 14.5–29, image_references = karakter kareleri.
3. Parça 1 bitince: son karesi çıkarılır, Parça 2'nin start_image'ı olur (dikiş yeri birebir aynı).
4. Parça 2 (29–58 sn): omni_reference, start_image = Parça 1 son karesi, video_references = yazısız 29–43.5 ve 43.5–58.
5. Birleştirme: iki parça uç uca + yazı katmanı (futbolcu3.py yazi_katmani) + kapanış kartı + ElevenLabs anlatım (anlatim_ekle.py).

## Eski işler (yanlış forma rengi; yeşil yazıldı): kullanılmayacak
7a3974f1, 85291e89, e864c42a, 6ac43cd8 ve metinli referanslı 2'li batch.

## Durum (2026-11-29 21:10)
- Bilgisayar yeniden başladı, /tmp scratchpad (model3d, venv) silindi. Yazısız render yarıda kaldı ama ref/yazisiz.mp4'ün 0–26.6 sn'si sağlam.
- Parça 1 gönderildi: job 2a1ad844-59f7-462d-b1f6-970102a5287d (27 sn, omni_reference, ref2/p1_*).
- Parça 2 için yazısız render yok: eski futbolcu3_sessiz.mp4 26.6–55 sn, yazılar delogo ile silinecek; start_image = Parça 1'in son karesi.
- Dikkat: eski iş 7a3974f1 nsfw ile reddedildi; sohbet darbe sahnesini yumuşattı (b5145bda). Kırık sahnesi filtreye takılabilir.
- Parça 2 görselleri yüklendi (ref2/p2_e*, yazısız kırpılmış iyileşme evreleri): pıhtı 83e9c094-e7f2-4625-b1b9-f9b20cc0b061, yumuşak kallus a882bb32-d7e0-49b0-a2fd-b15e8f241e70, sert kallus 7d93bf6b-4ec7-4856-a226-c638b0c87443, yeniden şekillenme d1646457-73c9-40b8-8e7a-3740ab2e391b, çivi kalır 0578b363-7417-482e-ae5a-0ea962438d30; oyuncu kimliği 8d8909ac-a0dc-4327-9185-d29712e781cd.
- Parça 2: video referansı yok (delogo kemiği bozdu). start_image = Parça 1 son karesi (yüklenecek), süre 28.

## 2026-11-29 21:20: Higgsfield yolu BIRAKILDI (kullanıcı: "koddan devam"). Kuyrukta kalan 2a1ad844 ücretsiz, beklenmiyor.
