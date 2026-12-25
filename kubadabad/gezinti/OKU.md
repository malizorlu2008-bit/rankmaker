# Kubadabad gezintisi: siteye yükleme

## Yükleme
1. Bu klasörün içindekileri olduğu gibi, alt klasörleriyle birlikte sitenize yükleyin. Örnek: `siteniz.com/kubadabad/`.
2. Adresi açın: `https://siteniz.com/kubadabad/`. Sondaki eğik çizgi gerekli. Yoksa sunucu dosyaları bir üst klasörde arar.
3. Dosya ve klasör adlarını değiştirmeyin. Büyük küçük harf de aynı kalmalı.

Kurulum, veritabanı, PHP ya da derleme adımı yok. Bütün yollar göreli olduğu için klasör sitenin herhangi bir yerinde durabilir. Dışarıdan dosya çekilmez.

Yalnız bu dosyayı (`OKU.md`) yüklemeniz gerekmez.

## Dosyaya çift tıklayınca neden açılmaz
Tarayıcı, diskten açılan sayfaların parça dosyaları okumasına izin vermez. Bilgisayarınızda denemek için bu klasörde şu komutu çalıştırın:

    python3 -m http.server 8000

Sonra `http://localhost:8000` adresini açın. Aynı ağdaki telefondan denemek için `localhost` yerine bilgisayarın yerel ağ adresini yazın.

## Dosya türleri (MIME)
Çoğu sunucu bunları bilir. Sayfa yükleme ekranında kalırsa ilk bakılacak yer burası, özellikle `.js`.

| Uzantı | Tür |
|---|---|
| .js | text/javascript |
| .json | application/json |
| .glb | model/gltf-binary |
| .bin | application/octet-stream |
| .webp | image/webp |
| .jpg | image/jpeg |
| .svg | image/svg+xml |
| .woff2 | font/woff2 |

Apache kullanan bir sunucuda eksik tür varsa aynı klasöre `.htaccess` adıyla şunu koyun:

    AddType text/javascript .js
    AddType model/gltf-binary .glb
    AddType application/octet-stream .bin
    AddType image/webp .webp
    AddType font/woff2 .woff2
    AddOutputFilterByType DEFLATE text/javascript application/json text/css application/octet-stream model/gltf-binary

IIS kullanan sunucularda `.glb`, `.webp` ve `.woff2` türlerini `web.config` içinde `staticContent` altına ekleyin. IIS bilmediği türe 404 verir.

## Önbellek
Bir dosyayı yenilediğinizde ziyaretçinin tarayıcısı bir süre eskisini gösterebilir. En güvenlisi yeni sürümü yeni bir klasöre yüklemek (`kubadabad2/` gibi).

## Başka bir sayfanın içine koymak
    <iframe src="/kubadabad/" allow="fullscreen" style="width:100%;height:80vh;border:0" title="Kubadabad gezintisi"></iframe>
Telefonda ayrı sayfa olarak açmak daha rahattır.

## Gereken tarayıcı
WebGL2 destekleyen güncel Chrome, Edge, Safari ya da Firefox. iPhone ve iPad’de iOS 16.4 ve üstü.

## Metinleri değiştirmek
- Bilgi kartları: `data/bilgi.json`. `duzey` şunlardan biri olmalı: `kazi`, `cini`, `donem`, `tahmin`.
- Gidilecek yerler ve oda adları: `data/yerler.json`.
- Açılış yazısı ve “Neye dayanıyor?” sayfası: `index.html`.
- Renkler: `css/arayuz.css` dosyasının başındaki `--` ile başlayan satırlar.

## Lisanslar
three.js (MIT) ve three-mesh-bvh (MIT) lisansları `vendor/` içinde. Alegreya ve Alegreya Sans yazı karakterleri SIL Open Font License ile; lisans metinleri `font/` içinde, onları da yükleyin.
