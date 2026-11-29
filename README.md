# Pixel Heart Box

🇬🇧 English | [🇹🇷 Türkçe](#piksel-kalp-kutu)

A small interactive scene with **no image files at all**: everything is drawn in code from coloured pixels. Scenes are rendered as ASCII characters, while fine details (the frame, the text, the necklace) are drawn crisply on top of the ASCII layer.

The project comes in two versions:

| File | Platform | Requirements |
|---|---|---|
| `advent_takvimi.py` | Desktop | Python 3 + [pygame](https://www.pygame.org/) |
| `piksel_kalp_kutu_mobil.html` | Phone, tablet and desktop browser | Any modern browser |

## How it works

1. Click / tap the red heart box: its two lids swing open to the left and right.
2. Three boxes appear inside that form a heart when put together. Each has a small gold seal with its number on the bow knot.
3. Pick a box. It stays below, a blue-framed screen opens above it and the scene plays inside:

| Box | Scene |
|---|---|
| 1 (blue) | A heart-shaped cloud of "I love you" in dozens of languages |
| 2 (purple) | An envelope is drawn, then scatters and turns into a rose |
| 3 (green) | A heart necklace: gold-set ruby pendant with a diamond halo |

## Desktop version (Python)

```bash
pip install pygame
python advent_takvimi.py
```

Controls:

- **Left click:** open the box / pick a box
- **Right click or ESC:** go back from a scene
- **ESC (on the box screen):** quit

The multilingual text needs a system font that covers Latin, Greek and Cyrillic (DejaVu Sans, Segoe UI, Arial, Noto Sans, etc. are searched automatically).

## Mobile version (HTML)

A single file, no installation. Either:

- Open the file directly in your phone's browser, or
- Publish it with GitHub Pages: under *Settings → Pages* choose the branch, then open `https://<username>.github.io/<repo>/piksel_kalp_kutu_mobil.html`.

Controls:

- **Tap:** open the box / pick a box
- **‹ Geri (Back) button:** leave a scene (right click and ESC also work on desktop)

The view is cropped to fit portrait phones and the drawing resolution adapts to the device automatically.

## Technical notes

- Scenes are drawn on a 240×210 logical canvas, scaled up 4× and converted into 6×8 ASCII cells.
- The frame, stars, number seals and the necklace are drawn on a crisp layer so they are not turned into ASCII.
- The heart text is drawn at screen resolution. Each line fits whole words inside the heart shape without cutting them.
- The heart shape comes from one parametric curve, shared by the box, the pieces, the text heart and the necklace.
- No external images, sounds or font files.

---

# Piksel Kalp Kutu

[🇬🇧 English](#pixel-heart-box) | 🇹🇷 Türkçe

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
