# Piksel Kalp Kutu

Hiç görsel dosyası kullanmayan, her şeyin kodla çizilen renkli piksellerden oluştuğu küçük bir etkileşimli sahne. Sahneler ASCII karakterlere dönüştürülerek gösterilir; çerçeve, yazı ve kolye gibi ince detaylar ise ASCII katmanının üstüne keskin piksel olarak çizilir.

Aynı proje iki sürüm olarak gelir:

| Dosya | Platform | Gereksinim |
|---|---|---|
| `advent_takvimi.py` | Masaüstü | Python 3 + [pygame](https://www.pygame.org/) |
| `piksel_kalp_kutu_mobil.html` | Telefon, tablet ve masaüstü tarayıcı | Sadece modern bir tarayıcı |

## Nasıl çalışır?

1. Kırmızı kalp kutuya tıkla / dokun: iki kapağı sağa ve sola açılır.
2. İçinden birleşince kalp olan üç kutu çıkar. Her kutunun fiyonk düğümünde küçük bir altın mühür ve numarası vardır.
3. Bir kutuyu seçince kutu aşağıda kalır, üstünde mavi çerçeveli bir ekran açılır ve sahne ekranın içinde oynar:

| Kutu | Sahne |
|---|---|
| 1 (mavi) | Kalp biçiminde, onlarca dilde "seni seviyorum" yazısı |
| 2 (mor) | Zarf çizilir, dağılıp bir güle dönüşür |
| 3 (yeşil) | Kalpli kolye: altın kasalı, elmas halkalı yakut pandantif |

## Masaüstü sürümü (Python)

```bash
pip install pygame
python advent_takvimi.py
```

Kontroller:

- **Sol tık:** kutuyu aç / kutu seç
- **Sağ tık veya ESC:** sahneden geri dön
- **ESC (kutu ekranında):** çıkış

Çok dilli yazı için Latin, Yunan ve Kiril harflerini destekleyen bir sistem fontu gerekir (DejaVu Sans, Segoe UI, Arial, Noto Sans vb. otomatik aranır).

## Mobil sürüm (HTML)

Tek dosyadır, kurulum gerekmez. İki yoldan biri:

- Dosyayı telefonda doğrudan tarayıcıda aç.
- GitHub Pages ile yayınla: depo ayarlarında *Settings → Pages* altından dalı seç, ardından `https://<kullanici>.github.io/<depo>/piksel_kalp_kutu_mobil.html` adresinden aç.

Kontroller:

- **Dokunma:** kutuyu aç / kutu seç
- **‹ Geri düğmesi:** sahneden geri dön (masaüstünde sağ tık ve ESC de çalışır)

Ekran dikey telefonlara sığacak şekilde kırpılır ve çizim çözünürlüğü cihaza göre otomatik ayarlanır.

## Teknik notlar

- Sahne 240×210 mantıksal piksellik bir tuvale çizilir, 4 kat büyütülerek 6×8'lik ASCII hücrelerine dönüştürülür.
- Çerçeve, yıldızlar, rakam mühürleri ve kolye "keskin katmanda" çizilir, böylece ASCII'ye dönüşmez.
- Kalpli yazı ekran çözünürlüğünde çizilir. Her satırda kelimeler kalp şeklinin içine kesilmeden sığdırılır.
- Kalp şekli parametrik bir eğriden üretilir; kutu, parçalar, kalp yazısı ve kolye aynı şekli kullanır.
- Harici görsel, ses veya font dosyası yoktur.
