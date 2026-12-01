# The Escapists 2 Türkçe Yama

The Escapists 2'nin bütün metinlerinin Türkçe çevirisi: ana oyun, beş DLC, eğitim, iyilik
görevleri, gardiyan ve mahkûm konuşmaları ve hapishane editörü. Toplam 7.334 satır.

Makine çevirisi değildir. Her satır bağlamına göre (kim konuşuyor, ne oluyor, espri ne)
tek tek yazıldı. Oyun terimleri tutarlıdır: sayım, tecrit, sıkıyönetim, kaçak eşya, şüphe…
Kelime oyunları ve şakalar Türkçede yeniden kuruldu. Argo ve hakaretler orijinaldeki
sertlikte, sansürsüz.

## Nasıl çalışır?

- Türkçe metin oyunun **Almanca** dil yuvasına yazılır. İngilizceye dokunulmaz; dilediğin
  an İngilizceye dönebilirsin.
- Oyunun fontu küçük **ı** harfini bozuk çizer. Yama bu harfi de düzeltir.
- Bu repoda oyuna ait hiçbir dosya ya da orijinal metin yok. Yama, senin bilgisayarında,
  senin oyun dosyalarından üretilir. Bu yüzden oyunun Steam'de kurulu olması gerekir.

## Kurulum

Gerekenler: Steam'de kurulu The Escapists 2 (Linux ya da Windows) ve
[uv](https://docs.astral.sh/uv/). uv, gereken Python sürümünü kendisi indirir; ayrıca
Python kurmana gerek yok.

**1. uv'yi kur** (bir kez yeterli)

Windows, PowerShell:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Linux:

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Kurulumdan sonra terminali kapatıp yeniden aç.

**2. Yamayı indir**

Bu sayfada **Code → Download ZIP** ile indirip bir klasöre çıkar ya da:

```sh
git clone https://github.com/kemalasliyuksek/escapist2-turkish.git
```

**3. Yamayı kur**

Oyun kapalıyken, yamanın klasöründe bir terminal aç ve çalıştır:

```sh
uv run python -m tools.setup
```

Komut oyunu Steam kütüphanelerinde kendisi bulur. Bulamazsa oyun klasörünü ver:

```sh
uv run python -m tools.setup "D:\SteamLibrary\steamapps\common\The Escapists 2"
```

**4. Oyunun dilini değiştir**

Steam'de: The Escapists 2 → Özellikler → Genel → Dil → **Deutsch**. Oyun artık Türkçe açılır.

## Kaldırma

Orijinal dosyaları geri koymak için:

```sh
uv run python -m tools.setup --restore
```

Sonra Steam'de dili İngilizceye çevir. Ya da Steam'de Özellikler → Yüklü Dosyalar → "Oyun
dosyalarının bütünlüğünü doğrula" de; Steam orijinal dosyaları kendisi indirir.

## Oyun güncellenirse

Steam bir güncellemede oyun dosyalarını değiştirirse oyun yeniden İngilizce ya da Almanca
görünebilir. Yamanın klasöründeki `work` ve `dist` klasörlerini sil, kurulum komutunu
yeniden çalıştır. Güncellemeyle değişen ya da yeni eklenen satırlar, çevrilene kadar
İngilizce görünür.

## Durum

- Linux'ta Steam sürümüyle (build 5292929) kuruldu ve denendi.
- Windows: araçlar Windows'u destekliyor, ama henüz bir Windows bilgisayarda denenmedi.
  Denersen sonucu yazarsan çok iyi olur.
- macOS desteklenmiyor.
- Oyun içi testler sürüyor. Taşan, kesilen ya da tuhaf duran bir yazı görürsen ekran
  görüntüsüyle bir [issue](https://github.com/kemalasliyuksek/escapist2-turkish/issues) aç.
- Hapishane, DLC ve karakter adları İngilizce bırakıldı (Center Perks, Fort Tundra…).

## Katkı

Çeviriyi düzeltmek ya da araçları geliştirmek istersen [CONTRIBUTING.md](CONTRIBUTING.md)'ye bak.

## Lisans

- Araçlar (`tools/`, `tests/`): [MIT](LICENSE)
- Türkçe çeviri metinleri (`translations/`, `docs/`):
  [CC BY-NC-SA 4.0](translations/LICENSE). Kaynak göstererek, ticari olmayan amaçla ve
  aynı lisansla paylaşabilir, değiştirebilirsin.

Bu resmi bir çeviri değildir; oyunun geliştiricisi ya da yayıncısıyla bir bağlantısı
yoktur. The Escapists 2 ve oyunun bütün içeriği hak sahiplerine (Team17) aittir. Yamayı
kullanmak için oyunun yasal bir kopyasına sahip olman gerekir.
