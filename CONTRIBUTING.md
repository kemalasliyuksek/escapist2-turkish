# Katkı rehberi

Çeviri hatası, daha doğal bir ifade önerisi ya da oyunda taşan bir yazı için bir issue
açman yeterli; ekran görüntüsü varsa ekle. Değişikliği kendin yapmak istersen aşağıdaki
adımlar seni pull request'e kadar götürür.

## Hazırlık

Oyunun Steam'de kurulu olması gerekir, çünkü İngilizce metin repoda değil, senin oyun
dosyalarından okunur.

```sh
uv run python -m tools.extract
```

Bu komut:

- yamalanacak orijinal dosyaları `work/original/` içine kopyalar,
- oyunun metin tablolarını `work/source/` içine çıkarır,
- her tablo için İngilizce ve Türkçeyi yan yana gösteren `work/review/<Tablo>.tsv`
  dosyalarını yazar. Bunlar yalnızca okumak için; değişiklik bu dosyalara yapılmaz.

`work/` ve `dist/` git'e girmez. Oyunun orijinal metnini repoya ekleme.

## Çeviri dosyaları

`translations/<Tablo>.tsv` dosyalarında her satır şu sütunlardan oluşur:

| Sütun | Anlamı |
|---|---|
| `row` | Satırın oyunun tablosundaki sırası |
| `id` | Oyunun metin anahtarı |
| `en_sha` | İngilizce metnin kısa hash'i (metnin kendisi değil) |
| `tr` | Türkçe çeviri |

Yalnızca `tr` sütununu değiştir. `en_sha`, oyun güncellenip İngilizce metin değişirse
eski çevirinin sessizce yanlış satıra yazılmasını önler.

Birçok satırı birden düzeltirken, her satırı `satır<TAB>metin` biçiminde yazdığın bir
dosyayı tabloya işleyebilirsin:

```sh
uv run python -m tools.apply LocalizationSpeech duzeltmeler.txt
```

## Kurallar

- Terimler için [docs/glossary.md](docs/glossary.md), üslup için
  [docs/style-guide.md](docs/style-guide.md).
- Oyuncuya "sen" diye hitap edilir. Gardiyanlar sert ve kısa, mahkûmlar sokak ağzıyla
  konuşur.
- Argo ve hakaretler orijinalin sertliğinde olur: yumuşatma yok, orijinalde olmayan ağır
  küfür de yok.
- `$ItemToGet`, `$name` gibi yer tutucuların yerine oyun çalışırken bir ad gelir. Bu adın
  sonuna gelecek eki bilemeyiz; o yüzden yer tutucu yalın halde kalır ve ona ek
  bitiştirilmez (`$ItemToGet eşyasını`, `$name adlı mahkûm`). `$ItemToGet'ı` gibi kesme
  işaretli ekler de kullanılmaz.
- `[IN=...]`, `[TICON=...]`, `[User]`, `<color=...>` ve `\n` olduğu gibi kalır.
- `&` ile başlayan aynı id'li satırlar aynı repliğin rastgele seçilen çeşitleridir;
  birbirinden farklı tutulur.
- Bazı cümleleri oyun parça parça birleştirir (ör. "Sıkıyönetim ilan edildi" + "çünkü…").
  Bu parçalar birleştiğinde doğal okunmalı.

## Kontrol ve deneme

```sh
uv run python -m tools.check              # hatalar
uv run python -m tools.check --warnings   # uyarılar da
uv run pytest
uv run python -m tools.setup              # derle ve oyuna kur
```

`check`; yer tutucu, motor işaretleri, Türk alfabesi dışında kalan harfler ve oyunun
okuyamayacağı hücreler gibi hataları yakalar. Pull request açmadan önce hata
kalmamalı.

## Oyun güncellemesinden sonra

```sh
uv run python -m tools.extract --sync
```

Çeviri dosyaları oyunun yeni tablolarına göre yeniden yazılır. Satırı ve İngilizce
metni değişmeyen çeviriler korunur; değişenler uyarıyla listelenir ve yeniden çevrilmesi
gerekir.
