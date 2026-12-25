# Kubadabad Sarayı 3B modeli

- `Kubadabad_Sarayi.pdf`: 48 × 24 cm, 20 sayfa.
- `Kubadabad_Sarayi.glb`: gezilebilir katı model (Blender, Unity, Unreal, Godot, three.js açar).
- `site/`: three.js sayfası. Yerel açmak için bu klasörde `python3 -m http.server` çalıştırıp `localhost:8000` adresine gidin.
- `gezinti/`: sarayın içinde yürünen, telefonda da çalışan üç boyutlu site. Kendi sitenize yüklemek için klasörün içindeki `OKU.md` dosyasına bakın. Kitaptaki (Kubad Abad, 2018) düzeltmeler buradadır; PDF ve GLB daha eski sürümdür.
- `betikler/`: modeli, görüntüleri ve PDF'i üreten Python betikleri.

## Oyuna çevirirken
- Birim metredir. GLB'de Y yukarıdır. Blender'da X kuzey, −Y göl, Z yukarı.
- `carpisma: true` ek özelliği (glTF extras) taşıyan nesneler katıdır: duvar, zemin, merdiven, sur.
- `BASLANGIC_*` boş nesneleri oyuncunun başlayabileceği yerlerdir. Göz yüksekliği 1,7 m alınmıştır.
- Yürüme testi 1,70 m boy, 25 cm yarıçap ve en çok 0,55 m basamakla yapıldı: bütün odalara, locaya, dama ve kayıkhanenin iki gözüne ulaşılıyor.

## Kanıt düzeyi
Planlar, duvar malzemeleri, zemin türleri, çini düzeni ve alçı dolabın ölçüleri kazı yayınlarındandır.
Küçük Saray'ın planı, kotları, tonoz yükseklikleri ve arazinin eşyükseltileri Curtis Campaigne'in 1965–67 ölçümlerindendir (Otto-Dorn kazısı).
Öteki yükseklikler, damlar, kubbeler, pencere yerleri, yan yapıların üst kısımları, bitki örtüsü ve kayıklar tahmindir.
Küçük Saray'ın üst katı, taht, halı, kandil, havuz ve taçkapı bezemesi kanıt bulunmadığı için konmadı.

## Lisans
Yüzey dokuları ve gökyüzleri Poly Haven (CC0). Çini desenleri bu çalışma için çizildi.
