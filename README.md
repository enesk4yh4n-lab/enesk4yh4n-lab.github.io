# enesk4yh4n-lab

Film Merkezi (Android TV/Google TV ve Samsung Tizen), PDF Otomasyon ve XMLtoEXCEL için Türkçe tanıtım ve rehber sitesi.

Hedef: **https://enesk4yh4n-lab.github.io/**. Yayın deposu: `enesk4yh4n-lab/enesk4yh4n-lab.github.io`.

## Yerelde çalıştırma

Python 3.12+ yeterlidir; siteyi derlemek için ek paket gerekmez.

```powershell
python -X utf8 build.py
python -X utf8 scripts/check_site.py
python -m http.server 4173 --bind 127.0.0.1 --directory dist
```

Tarayıcıda `http://127.0.0.1:4173/` açın. Site kök adresine göre bağlantılar kullanır; HTML dosyasına çift tıklamak yerine yerel sunucuyu kullanın.

Windows’ta **`Onizlemeyi-Ac.cmd`** dosyasına çift tıklamak derleme ve denetimi çalıştırır, gizli bir yerel sunucu açar ve siteyi tarayıcıda gösterir. Sunucuyu kapatmak için `powershell -NoProfile -ExecutionPolicy Bypass -File preview.ps1 -Stop` kullanın.

## İçeriği güncelleme

- Sayfa içeriği ve ortak şablonlar `build.py` içinde; görünüm ve etkileşimler `assets/` altında.
- Yayımlanmış sürüm ve eklenti verileri `data/published.json` içinde tutulur. Güncellemek için `python -X utf8 scripts/sync_content.py`, ardından derleme ve kontrolleri çalıştırın. Bu komut yalnızca herkese açık GitHub uç noktalarını okur; uygulama depolarını veya imzalı indeksleri değiştirmez. Ağ/API hatasında eski veri dosyasını değiştirmez.
- GitHub Pages sunumu GitHub API’sine bağlı değildir. Yenileme yapılmadıkça veriler kayıtlı kontrol tarihine ait kalır; tarihler sitede gösterilir.
- `data/pdf-*.html`, mevcut PDF Otomasyon sitesindeki kılavuz, gizlilik ve lisans metinlerinin kopyalarıdır. Güncel metni değiştirmeden yeni tasarım içinde sunarlar.
- Görsel kaynakları ve sürüm sınırlamaları `data/image-sources.json` içindedir. `scripts/import_assets.py` yalnız ilk yerel aktarım için kullanıldı; normal derleme D: sürücüsündeki uygulama projelerine ihtiyaç duymaz.
- Eklenti kimlikleri platformlar arasında eşleştirilmez. Aynı kimliğe ait sürümler tek kartta gruplanır; en yeni sürüm ve gereksinimleri önde, eski uyumluluk sürümleri açılır ayrıntıda gösterilir. Uyumlu seçimi uygulama yapar.

## Yayın

1. Üretilen siteyi yerelde inceleyin; `scripts/check_site.py` başarılı olmalı.
2. Hedef deponun varlığını ve varsa mevcut içeriğini inceleyin. Bu kaynakları `main` dalına aktarın.
3. GitHub deposunda **Settings → Pages → Source: GitHub Actions** seçin. `.github/workflows/pages.yml` siteyi derleyip denetler ve `dist/` çıktısını Pages’e yükler.
4. İş akışının verdiği URL’yi ve canlı sayfa bağlantılarını doğrulayın.

GitHub’a aktarım ve Pages ayarı bu yerel hazırlıktan ayrı yayın adımlarıdır. Bu proje Sites barındırması yerine kullanıcının seçtiği GitHub Pages’i kullanır.

## Eski PDF adresi

`packaging/legacy-pdf-index.html`, eski `/PDF-Otomasyon/` ana sayfasından yeni `/pdf-otomasyon/` sayfasına yönlendirme için hazırlanmıştır. Ana site yayına alınıp doğrulandıktan sonra eski deponun `index.html` dosyası olarak uygulanabilir. Mevcut `guide.html`, `privacy.html`, `license.html` ve `support.html` bağlantıları korunmalı; uygulamadaki eski bağlantıların çalışması engellenmemelidir.

## Doğrulama

`scripts/check_site.py` yerel bağlantıları, görselleri, bölüm hedeflerini, yinelenen kimlikleri ve temel meta verilerini denetler. Tarayıcıda ayrıca mobil menü, eklenti arama ve sekmeleri, kopyalama, görsel büyütme ve Escape ile kapatma kontrol edilmelidir. Yayın iş akışını çalıştırmak kamuya açık yayına neden olur.
