"""Build the static GitHub Pages site using Python's standard library."""
import html
import json
import re
import shutil
import struct
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'dist'
BASE = 'https://enesk4yh4n-lab.github.io'
GITHUB = 'https://github.com/enesk4yh4n-lab'
DATA = json.loads((ROOT / 'data/published.json').read_text(encoding='utf-8'))
PROJECTS = DATA['projects']
PAGES = []
MONTHS = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık']
CHECKED = datetime.fromisoformat(DATA['checkedAt'])
DATE = f'{CHECKED.day} {MONTHS[CHECKED.month - 1]} {CHECKED.year}'
IMAGE_NOTES = json.loads((ROOT / 'data/image-sources.json').read_text(encoding='utf-8'))


def e(value):
    return html.escape(str(value), quote=True)


def icon(kind):
    shapes = {
        'download': '<path d="M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5"/>',
        'book': '<path d="M12 5v16M3 4c4-1 6-1 9 1 3-2 5-2 9-1v15c-4-1-6-1-9 1-3-2-5-2-9-1z"/>',
        'plugin': '<path d="M8 3v5m8-5v5M6 8h12v5a6 6 0 0 1-12 0zM12 19v3"/>',
        'tv': '<rect x="2" y="4" width="20" height="14" rx="2"/><path d="M8 22h8m-4-4v4"/>',
        'file': '<path d="M14 2H5v20h14V7zM14 2v6h5M8 13h8m-8 4h6"/>',
        'search': '<circle cx="10" cy="10" r="6"/><path d="m15 15 6 6"/>',
    }
    return f'<span class="line-icon" aria-hidden="true"><svg viewBox="0 0 24 24">{shapes[kind]}</svg></span>'


def button(url, text, primary=False, small=False):
    return f'<a class="button{" primary" if primary else ""}{" small" if small else ""}" href="{e(url)}">{e(text)}</a>'


def shot(src, title, description='', eager=False):
    with (ROOT / src.lstrip('/')).open('rb') as image_file:
        dimensions = struct.unpack('>II', image_file.read(24)[16:24])
    return f'''<figure class="shot"><a href="{e(src)}" data-lightbox aria-label="{e(title)} — büyük görüntüyü aç"><img src="{e(src)}" alt="{e(title)}" loading="{'eager' if eager else 'lazy'}" width="{dimensions[0]}" height="{dimensions[1]}"></a><figcaption><strong>{e(title)}</strong>{e(description)}</figcaption></figure>'''


def crumbs(items):
    links = ['<a href="/">Ana sayfa</a>']
    for label, url in items:
        links.append(f'<a href="{e(url)}">{e(label)}</a>' if url else f'<span aria-current="page">{e(label)}</span>')
    return '<nav class="breadcrumb" aria-label="İçerik yolu">' + '<span aria-hidden="true">/</span>'.join(links) + '</nav>'


def header(active):
    def nav(url, title, key):
        return f'<a href="{url}"{(" aria-current=\"page\"" if active == key else "")}>{title}</a>'
    return f'''<a class="skip" href="#content">İçeriğe geç</a>
<header class="site-header"><div class="container header-inner">
<a class="brand" href="/" aria-label="enesk4yh4n-lab ana sayfa"><span class="brand-mark" aria-hidden="true">ek.</span><span>enesk4yh4n<span style="color:var(--muted)">-lab</span></span></a>
<button class="menu-toggle" data-menu aria-expanded="false" aria-controls="main-nav">Menü</button>
<nav class="main-nav" id="main-nav" aria-label="Ana gezinme">{nav('/', 'Ana Sayfa', 'home')}{nav('/film-merkezi/', 'Film Merkezi', 'film')}{nav('/pdf-otomasyon/', 'PDF Otomasyon', 'pdf')}{nav('/xmltoexcel/', 'XMLtoEXCEL', 'xml')}{nav('/hakkinda/', 'Hakkında', 'about')}{nav('/destek/', 'Destek', 'support')}<a class="nav-github" href="{GITHUB}">GitHub</a></nav>
</div></header>'''


def page(path, title, description, body, active='', noindex=False):
    destination = OUT / (path.strip('/') + '/index.html' if path != '/' else 'index.html')
    if path == '/404.html':
        destination = OUT / '404.html'
    destination.parent.mkdir(parents=True, exist_ok=True)
    project_nav = ''
    if path == '/':
        active = 'home'
    if path.startswith('/film-merkezi/'):
        active = 'film'
        links = [('/film-merkezi/', 'Tanıtım'), ('/film-merkezi/android/', 'Android kurulumu'), ('/film-merkezi/tizen/', 'Tizen kurulumu'), ('/film-merkezi/eklentiler/', 'Eklentiler'), ('/destek/#android', 'Yardım')]
    elif path.startswith('/pdf-otomasyon/'):
        active = 'pdf'
        links = [('/pdf-otomasyon/', 'Tanıtım ve indirme'), ('/pdf-otomasyon/#kurulum', 'Kurulum'), ('/pdf-otomasyon/kilavuz/', 'Kullanım kılavuzu'), ('/destek/#pdf', 'Yardım')]
    elif path.startswith('/xmltoexcel/'):
        active = 'xml'
        links = [('/xmltoexcel/', 'Tanıtım ve indirme'), ('/xmltoexcel/#kurulum', 'Kurulum'), ('/xmltoexcel/#kullanim', 'Kullanım kılavuzu'), ('/xmltoexcel/#raporlar', 'Raporlar'), ('/destek/#xml', 'Yardım')]
    else:
        links = []
    if links:
        project_nav = '<nav class="project-nav container" aria-label="Proje menüsü">' + ''.join(f'<a href="{url}"' + (' aria-current="page"' if url == path else '') + f'>{label}</a>' for url, label in links) + '</nav>'
    support_footer = (f'<aside class="container support-footer" aria-label="Destek olun">'
                      f'<div><h2>Destek olmak ister misiniz?</h2>{film_support_button()}</div>'
                      f'<a href="{e(FILM_SUPPORT_URL)}" target="_blank" rel="noopener noreferrer">'
                      '<img src="/assets/images/destekfilmmerkezi-qr.png" width="160" height="160" '
                      'alt="destekfilmmerkezi Buy Me a Coffee QR kodu" loading="lazy"></a></aside>') if not noindex else ''
    text = f'''<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} | enesk4yh4n-lab</title><meta name="description" content="{e(description)}">
<meta name="theme-color" content="#f8f9fc"><link rel="canonical" href="{BASE}{path}">
<meta property="og:title" content="{e(title)} | enesk4yh4n-lab"><meta property="og:description" content="{e(description)}"><meta property="og:type" content="website"><meta property="og:locale" content="tr_TR"><meta property="og:url" content="{BASE}{path}"><meta property="og:image" content="{BASE}/assets/social.png"><meta property="og:image:alt" content="enesk4yh4n-lab — Film Merkezi, PDF Otomasyon ve XMLtoEXCEL"><meta name="twitter:card" content="summary_large_image">
{'<meta name="robots" content="noindex">' if noindex else ''}
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/site.css"><script src="/assets/site.js" defer></script>
</head><body>{header(active)}{project_nav}<main id="content">{body}</main>{support_footer}
<footer class="site-footer"><div class="container footer-inner"><div><a class="footer-brand" href="/">enesk4yh4n-lab</a><p>Projeler, indirmeler ve kullanım rehberleri.</p><p>© {CHECKED.year} enesk4yh4n-lab</p></div><nav class="footer-links" aria-label="Alt gezinme"><a href="/film-merkezi/">Film Merkezi</a><a href="/pdf-otomasyon/">PDF Otomasyon</a><a href="/xmltoexcel/">XMLtoEXCEL</a><a href="/destek/">Destek</a><a href="/gizlilik/">Gizlilik</a><a href="{GITHUB}">GitHub</a></nav></div></footer>
<dialog id="lightbox" class="lightbox" aria-label="Ekran görüntüsü"><button type="button" autofocus>Kapat</button><figure><img alt=""><figcaption></figcaption></figure></dialog>
</body></html>'''
    destination.write_text(text, encoding='utf-8')
    if not noindex:
        PAGES.append(path)


def feature(kind, title, description):
    return f'<article class="feature">{icon(kind)}<h3>{e(title)}</h3><p>{e(description)}</p></article>'


def home_downloads():
    cards = ''
    for key, title, platform, url in [
        ('android', 'Film Merkezi', 'Android TV, Google TV ve telefon', '/film-merkezi/android/'),
        ('tizen', 'Film Merkezi', 'Samsung Tizen TV', '/film-merkezi/tizen/'),
        ('pdf', 'PDF Otomasyon', 'Windows 10 / 11 · 64 bit', '/pdf-otomasyon/'),
        ('xml', 'XMLtoEXCEL', 'Windows · 64 bit', '/xmltoexcel/'),
    ]:
        project = PROJECTS[key]
        label = {'android': 'Android için indir', 'tizen': 'Tizen için indir', 'pdf': 'Windows için indir', 'xml': 'Windows için indir'}[key]
        cards += f'<article class="download-card"><p class="eyebrow">{platform}</p><h3>{title}</h3><p class="meta">Sürüm {e(project["version"])} · {e(Path(project["filename"]).suffix.upper().lstrip("."))}</p>{button(project["download"], label, True)}<a class="text-link" href="{url}#kurulum">Kurulum kılavuzu</a><a class="coffee-link" href="{e(FILM_SUPPORT_URL)}" aria-label="{e(title)} için destek ol — Buy Me a Coffee">☕ Buy Me a Coffee</a></article>'
    return '<section class="section quick-downloads"><div class="container"><div class="section-heading"><h2>Uygulamanızı indirin</h2><p>Cihazınıza uygun sürümü seçin.</p></div><div class="download-grid">' + cards + '</div></div></section>'


def home():
    body = '''<section class="hero"><div class="container"><p class="eyebrow">enesk4yh4n-lab</p><div class="hero-top"><div><h1>Uygulamalar<br><em>ve projeler.</em></h1><p class="lead">Farklı alanlar ve platformlar için geliştirdiğimiz projeleri keşfedin. Her projenin indirme bağlantılarına, kurulum adımlarına ve kullanım rehberine kendi sayfasından ulaşın.</p></div><aside class="hero-aside"><strong>Projenizi seçin.</strong>Özellikler, ekran görüntüleri ve rehberler her projenin kendi sayfasında.</aside></div></div></section>
<section class="section" id="projeler"><div class="container"><div class="section-heading"><h2>Projelerimiz</h2><p>Size uygun uygulamayı seçin. Gerisini adım adım anlatalım.</p></div><div class="projects">
<article class="project-card"><div class="project-preview"><a href="/film-merkezi/" aria-label="Film Merkezi’ni keşfet"><img src="/assets/images/android-home.png" alt="Film Merkezi Android 2.1.0 katalog görünümü" width="1280" height="720" fetchpriority="high"></a></div><div class="project-info"><div class="project-top"><img class="app-icon" src="/assets/images/film-icon.png" alt="" width="48" height="48"><div><h3>Film Merkezi</h3><p class="subtle">Sinema evinizde.</p></div></div><p>Film ve dizi kataloglarını tek yerde keşfedin. Listelerinizi oluşturun, kaldığınız yerden devam edin ve kumanda veya dokunmatik ekranla gezinin.</p><div class="tags"><span class="tag">Android TV, Google TV ve telefon</span><span class="tag">Samsung Tizen</span></div><div class="actions">''' + button('/film-merkezi/', 'Projeyi keşfet', True) + button('/film-merkezi/eklentiler/', 'Eklentiler') + '''</div></div></article>
<article class="project-card"><div class="project-preview pdf-preview"><a href="/pdf-otomasyon/" aria-label="PDF Otomasyon’u keşfet"><img src="/assets/images/pdf/01_rename_preview.png" alt="PDF Otomasyon’da örnek belge ve dosya adı önizlemesi" width="1600" height="980" fetchpriority="high"></a></div><div class="project-info"><div class="project-top"><img class="app-icon" src="/assets/images/pdf/app-icon.png" alt="" width="48" height="48"><div><h3>PDF Otomasyon</h3><p class="subtle">Daha düzenli belgeler, daha az tekrar.</p></div></div><p>Belgenin içinden dosya adı üretin. PDF’lerinizi bölün, birleştirin ve ortak metne göre gruplayın. İşlemden önce sonucu görün.</p><div class="tags"><span class="tag">Windows 10 / 11</span><span class="tag">64 bit</span><span class="tag">Yerel belge işleme</span></div><div class="actions">''' + button('/pdf-otomasyon/', 'Projeyi keşfet', True) + button('/pdf-otomasyon/kilavuz/', 'Kullanım rehberi') + '''</div></div></article>
</div><p class="screenshot-note">Görüntüler uygulamalardan alınmıştır. Android görseli 2.1.0 sürümündendir. Tizen görsellerinin sürüm bilgileri kendi sayfasında yer alır.</p></div></section>
<section class="section"><div class="container"><div class="section-heading"><h2>Nereden başlamalı?</h2><a class="text-link" href="/rehberler/">Tüm rehberler</a></div><div class="guide-grid">'''
    for kind, title, text, url in [
        ('tv', 'TV’nize kurun', 'Android TV, Google TV veya Samsung Tizen. TV’nize uygun adımlarla başlayın.', '/film-merkezi/#platformlar'),
        ('plugin', 'Eklentileri keşfedin', 'Platformunuza uygun eklentileri bulun; depo eklemeyi ve güncellemeyi öğrenin.', '/film-merkezi/eklentiler/'),
        ('file', 'İlk PDF’nizi düzenleyin', 'Dosyalarınızı ekleyin, kuralınızı belirleyin ve önizlemeyle sonucu kontrol edin.', '/pdf-otomasyon/kilavuz/'),
    ]:
        body += f'<a class="guide-card" href="{url}">{icon(kind)}<h3>{title}</h3><p>{text}</p></a>'
    body += '''</div></div></section><section class="section"><div class="container"><div class="about-strip"><div><p class="eyebrow">enesk4yh4n-lab</p><h2>Fikirden uygulamaya.<br>Birlikte, adım adım.</h2></div><div><p>Bu sayfa, geliştirdiğimiz uygulamaların ortak buluşma noktası. Projeleri tanımak, kurulumunu yapmak ve kullanırken yardım almak için buradasınız.</p><a class="text-link" href="/hakkinda/">Projelerin arkasında</a><span aria-hidden="true"> · </span><a class="text-link" href="/destek/">Bir sorunuz mu var?</a></div></div></div></section>'''
    body = body.replace('<section class="section" id="projeler">', home_downloads() + '<section class="section" id="projeler">', 1)
    body = body.replace('</div><p class="screenshot-note">', xml_project_card() + '</div><p class="screenshot-note">', 1)
    page('/', 'Uygulamalar & projeler', 'Film Merkezi, PDF Otomasyon ve XMLtoEXCEL: uygulamalar, indirme bağlantıları, ekran görüntüleri ve adım adım kurulum rehberleri.', body, 'projects')


FILM_SUPPORT_URL = 'https://www.buymeacoffee.com/destekfilmmerkezi'
FILM_SUPPORT_IMAGE = 'https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png'


def film_support_button():
    return (f'<a href="{e(FILM_SUPPORT_URL)}" target="_blank" rel="noopener noreferrer">'
            f'<img src="{e(FILM_SUPPORT_IMAGE)}" alt="Buy Me a Coffee — destekfilmmerkezi" width="217" height="60">'
            '</a>')


def film():
    body = f'''<section class="page-hero"><div class="container">{crumbs([('Film Merkezi', None)])}<p class="eyebrow">Sinema evinizde</p><h1>TV’nizde keşfedin.<br><em>Kaldığınız yerden devam edin.</em></h1><p class="lead">Ortak film ve dizi araması, Listem ve izleme takibi. Film Merkezi’ni TV’nizin platformuna göre kurun; eklentileri kendiniz seçin.</p><div class="actions">{button('#platformlar', 'TV’niz için sürüm seçin', True)}{button('/film-merkezi/eklentiler/', 'Eklentileri keşfedin')}{film_support_button()}</div></div></section>
<section class="section" id="platformlar"><div class="container"><div class="section-heading"><h2>TV’nize uygun sürüm</h2><p>Her platformun indirme ve kurulum adımları kendi rehberinde.</p></div><div class="platform-grid">'''
    for key, title, desc, req in [
        ('android', 'Android TV, Google TV ve telefon', 'Kumanda ve dokunmatik kullanım, ortak arama, CANLI/IPTV ve eklenti yönetimi.', 'Android 6.0 ve üzeri · APK'),
        ('tizen', 'Samsung Tizen', 'Samsung TV’nizde katalog, arama ve izleme takibi. Public WGT ile kurulum.', 'Tizen 3.0 hedefli · WGT'),
    ]:
        p = PROJECTS[key]
        body += f'<article class="platform-card">{icon("tv")}<h3>{e(title)}</h3><p>{e(desc)}</p><p class="meta">{e(req)} · Sürüm {e(p["version"])}</p><div class="actions">{button(f"/film-merkezi/{key}/", "İndir ve kurulumu öğren", True)}{button(f"/film-merkezi/{key}/#kullanim", "Nasıl kullanılır?")}</div></article>'
    body += '</div></div></section><section class="section"><div class="container"><h2>İzleme düzeniniz bir arada.</h2><div class="feature-grid">'
    body += feature('search', 'Ortak arama', 'Eklediğiniz kaynakların kataloglarında film ve dizi arayın; içerik ayrıntılarını inceleyin.')
    body += feature('book', 'Listem ve izleme takibi', 'İzlemek istediklerinizi kaydedin. Geçmişinizi ve kaldığınız yeri uygulamada takip edin.')
    body += feature('plugin', 'Seçtiğiniz eklentiler', 'Platformunuza uygun depoları ekleyin, platformunuza uygun eklentileri yönetin.')
    body += f'''</div><div class="notice">Görünen katalog ve oynatma seçenekleri, eklediğiniz depolara ve kaynakların erişilebilirliğine bağlıdır. Tizen public WGT hazır site veya önceden seçili depo içermez.</div></div></section>
<section class="section"><div class="container"><h2>Uygulamaya yakından bakın.</h2><div class="gallery">{shot('/assets/images/android-home.png', 'Android TV · ana ekran', IMAGE_NOTES['android'])}{shot('/assets/images/tizen/anasayfa.png', 'Samsung Tizen · ana ekran', IMAGE_NOTES['tizen'])}</div></div></section>'''
    page('/film-merkezi/', 'Film Merkezi', 'Android TV, Google TV ve Samsung Tizen için Film Merkezi. İndirme, kurulum, kullanım rehberleri ve eklentiler.', body, 'projects')


def platform(key):
    p = PROJECTS[key]
    android = key == 'android'
    label = 'Android TV, Google TV ve telefon' if android else 'Samsung Tizen'
    image = '/assets/images/android-home.png' if android else '/assets/images/tizen/anasayfa.png'
    body = f'''<section class="page-hero split"><div class="container">{crumbs([('Film Merkezi', '/film-merkezi/'), (label, None)])}<div><p class="eyebrow">Film Merkezi · {e(label)}</p><h1>İndirin. Kurun.<br><em>Keşfetmeye başlayın.</em></h1><p class="lead">{'Android TV ve Google TV’de kumandayla, Android telefonlarda dokunmatik ekranla kullanın. APK’yı indirin veya TV’de Downloader ile kurun.' if android else 'Samsung Tizen TV’nize public WGT dosyasını kurun. İlk açılışı tamamlayıp tercih ettiğiniz eklentileri ekleyin.'}</p><div class="actions">{button(p['download'], 'APK indir' if android else 'Public WGT indir', True)}{button('#kurulum', 'Kurulum adımları')}{film_support_button() if android else ''}</div><p class="meta">Sürüm {e(p['version'])} · {'Android 6.0+ (API 23)' if android else 'Tizen 3.0 hedefli; uyumluluk modele ve kaynağa bağlıdır.'}</p></div><div class="hero-shot">{shot(image, label + ' · ana ekran', IMAGE_NOTES['android' if android else 'tizen'], True)}</div></div></section>'''
    content = '<nav class="section-nav" aria-label="Bu sayfada"><a href="#kurulum">Kurulum</a><a href="#ilk-acilis">İlk açılış</a><a href="#kullanim">Kullanım</a><a href="#guncelleme">Güncelleme</a><a href="#sorun-giderme">Sorun giderme</a></nav>'
    if android:
        content += f'''<h2 id="kurulum">TV’ye nasıl kurulur?</h2><h3>Downloader ile kurulum</h3><ol><li>TV mağazasından <a href="https://play.google.com/store/apps/details?id=com.esaba.downloader">Downloader by AFTVnews</a> uygulamasını yükleyin.</li><li>Downloader’a <strong>8177790</strong> kodunu yazıp <strong>Go</strong> seçeneğine basın. Güncel sürüm sayfası açılır.</li><li><strong>Assets</strong> bölümünden <code>Film-Merkezi-Android-TV</code> ile başlayan <code>.apk</code> dosyasını seçin.</li><li>Android izin isterse Downloader’a uygulama yükleme izni verin. Kurulum ekranında <strong>Yükle</strong> seçeneğini onaylayın.</li></ol><h3>APK’yı aktararak kurulum</h3><p><a href="{e(p['download'])}">APK dosyasını indirin</a>, TV’nize aktarın ve dosya yöneticisinden açın. Android’in kurulum ve izin ekranlarını tamamlayın.</p><h2 id="ilk-acilis">İlk açılış ve eklentiler</h2><p>Önce dili ve Kumanda / Dokunmatik / Otomatik kullanım biçimini seçin. Bu tercih daha sonra Seçenekler → Kumanda → Kullanım biçimi yolundan değiştirilebilir.</p><ol><li>Kurulum sihirbazı eklenti depolarını arar. Listeden Film Merkezi eklenti deposunu seçin.</li><li>Gösterilen yayıncıyı doğrulayın ve katalog tercihlerinizi belirleyin.</li><li><strong>Yükle</strong> seçeneğiyle seçili uyumlu paketleri kurun. Paketler doğrulandıktan sonra Yeniden başlat seçeneğini kullanın.</li></ol><p>Depo eklemeyi atlarsanız <strong>Seçenekler → Güncelleme Merkezi</strong> üzerinden daha sonra ekleyebilirsiniz. <a href="/film-merkezi/eklentiler/#android">Android eklenti rehberine bakın.</a></p>'''
    else:
        content += f'''<h2 id="kurulum">Samsung TV’ye nasıl kurulur?</h2><ol><li><a href="{e(p['download'])}">Public WGT dosyasını indirin.</a> Kaynak ZIP’ini veya geliştirici test paketini seçmeyin.</li><li>TV ve kurulumu yapacağınız telefon/bilgisayar aynı yerel ağda olsun.</li><li>TV’de <strong>Apps</strong> ekranını açıp <strong>12345</strong> girerek Developer Mode’u etkinleştirin. Host IP alanına TV’ye bağlanacak cihazın yerel IP adresini yazın ve TV’yi yeniden başlatın. Modele göre farklılık varsa Apps2Samsung yönergelerini izleyin.</li><li><a href="https://github.com/Apps2Samsung/Apps2Samsung">Apps2Samsung</a> uygulamasında TV’nizi seçin. Kendi WGT dosyanızı yükleme seçeneğiyle indirdiğiniz public WGT’yi seçin.</li><li>Sertifika veya Samsung oturumu istenirse uygulamanın yönlendirmelerini tamamlayın. Kurulum bitince TV’nin Apps ekranından Film Merkezi’ni açın.</li></ol><p>Bağlantı ayrıntıları için <a href="https://github.com/Apps2Samsung/Apps2Samsung/wiki/FAQ">Apps2Samsung yardımını</a> inceleyin. Kullanım sırasında bilgisayar veya yerel sunucu gerekmez.</p><h2 id="ilk-acilis">İlk açılışı tamamlayın</h2><ol><li>Yeni çekirdek bulunursa indirme ve doğrulamanın bitmesini bekleyin; sürüm notları sonrasında <strong>Yeniden başlat</strong> seçeneğiyle devam edin.</li><li>Dili seçin ve kullanım bilgilendirmesini okuyun.</li><li>Tercih ettiğiniz depoyu ekleyin veya bu adımı atlayın. WGT hazır site ya da seçili depo içermez.</li><li>Birleştirme ve arama tercihlerinizi ayarlayın; seçtiğiniz depodan uyumlu eklentileri kurun.</li></ol><p><a href="/film-merkezi/eklentiler/#tizen">Tizen depo ve eklenti rehberiyle devam edin.</a></p>{shot('/assets/images/tizen/ilk-kurulum.png', 'Tizen · ilk kurulumda dil seçimi', IMAGE_NOTES['tizenGuide'])}'''
    content += '''<h2 id="kullanim">Nasıl kullanılır?</h2><h3>İçerik bulun</h3><p>Ana sayfa, Filmler veya Diziler bölümlerinde kumandanın yön tuşlarıyla gezinin. Arama alanına bir film ya da dizi adı yazın; sonuçlardan istediğiniz içeriği seçip ayrıntılarını açın.</p><h3>Oynatma ve takip</h3><p>İçerik ayrıntılarında sunulan kaynak ve dil seçeneklerini inceleyin. Oynatmayı başlatın; kaynağın desteklediği kalite, ses ve altyazı seçeneklerini oynatıcıdan yönetin. İzlemek istediklerinizi <strong>Listem</strong> bölümüne ekleyin; izleme geçmişi ve kaldığınız yerden devam seçeneklerini kullanın.</p><div class="notice">Her kaynak aynı dil, kalite veya altyazı seçeneklerini sunmayabilir. Kullanılabilirlik kaynak sağlayıcısına ve TV’nize bağlıdır.</div><h2 id="guncelleme">Uygulama ve eklenti güncellemeleri</h2>'''
    if not android:
        content += '<div class="notice">WGT 3.0.0, çekirdek 2.2.0 için gereklidir. Eski WGT 2.0.3, uyumlu son çekirdek 2.1.27 ile devam eder. Güncel kurulum paketini kullanın.</div>'
    content += '<p><strong>Güncelleme Merkezi</strong> yeni APK ve eklenti sürümlerini gösterir. APK kurulumu Android’in onay ekranında tamamlanır. Mevcut kurulumunuz eski deneme imzasını kullanıyorsa <a href="https://github.com/enesk4yh4n-lab/Film-Merkezi-AndroidTV-GoogleTV/blob/main/docs/android-signing-migration.md">kayıt aktarımı kılavuzunu</a> izleyin.</p>' if android else '<p><strong>Güncelleme Merkezi → Kontrol et</strong> ile çekirdek ve etkin depoların eklenti güncellemelerini denetleyin. Paketleri inceleyip yükleyin. Daha yeni WGT gerekiyorsa Güncelleme Merkezi’ndeki kurulum açıklamasını izleyin. WGT, çekirdek ve eklenti sürümleri birbirinden ayrıdır.</p>'
    content += '<h2 id="sorun-giderme">Kurulum veya kullanım takılırsa</h2>'
    faqs = [
        ('İçerik görünmüyor.', 'Önce platformunuza uygun depo ve site paketinin kurulu olduğundan emin olun. Depo eklemek ile eklentiyi kurmak ayrı adımlardır.'),
        ('Bir kaynak oynatmıyor.', 'Uygulamayı ve eklentileri güncelleyin. İçerikte sunuluyorsa diğer kaynak seçeneğini deneyin. Sorunu bildirirken uygulama sürümünü, TV modelini ve eklenti adını ekleyin.'),
    ]
    if android:
        faqs.insert(0, ('APK kurulmuyor.', 'Android TV/Google TV sürümünüzün Android 6.0 veya üzeri olduğunu kontrol edin. APK’yı resmî sürüm bağlantısından yeniden indirin; yüklemeyi başlatan uygulamanın kurulum iznini kontrol edin.'))
    else:
        faqs.insert(0, ('TV bulunamıyor veya sertifika hatası çıkıyor.', 'Aynı ağı, Developer Mode’u ve Host IP’yi kontrol edin. Sertifika hatasında Apps2Samsung yönlendirmesini izleyin. Uygulamayı kaldırmak yerel verileri silebilir; kaldırmayı ilk çözüm olarak uygulamayın.'))
    content += faq(faqs)
    sidebar = f'''<aside class="sidebar"><h2>İndirme bilgileri</h2><p>{e(p['filename'])}</p><a href="{e(p['release'])}">Bu sürümün notları</a><a href="{e(p['releases'])}">Tüm sürümler</a><a href="/film-merkezi/eklentiler/#{key}">Uyumlu eklentiler</a><a href="{e(p['source'])}/issues">Sorun bildir</a><p>Yayın bilgileri {DATE} tarihinde kontrol edildi.</p></aside>'''
    body += f'<section class="section"><div class="container article-layout"><article class="prose">{content}</article>{sidebar}</div></section>'
    page(f'/film-merkezi/{key}/', f'Film Merkezi · {label}', f'{label} için Film Merkezi indirme, kurulum, kullanım ve güncelleme rehberi.', body, 'projects')


def faq(items):
    return '<div class="faq">' + ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in items) + '</div>'


def catalog():
    body = f'''<section class="page-hero"><div class="container">{crumbs([('Film Merkezi', '/film-merkezi/'), ('Eklentiler', None)])}<p class="eyebrow">Film Merkezi · eklenti kataloğu</p><h1>Kaynaklarınızı<br><em>kendiniz seçin.</em></h1><p class="lead">TV’nizin platformunu seçin, eklentileri inceleyin ve uygulamanın Güncelleme Merkezi üzerinden kurun.</p></div></section><section class="section"><div class="container"><div class="catalog-controls"><div class="tablist" role="tablist" aria-label="Eklenti platformu" hidden><button id="tab-android" role="tab" aria-selected="true" aria-controls="catalog-android" type="button">Android / Google TV</button><button id="tab-tizen" role="tab" aria-selected="false" aria-controls="catalog-tizen" tabindex="-1" type="button">Samsung Tizen</button></div><div class="search-field"><label for="addon-search">Eklenti ara</label><input id="addon-search" type="search" placeholder="Eklenti adı veya P / R kodu" autocomplete="off" aria-describedby="catalog-status"></div></div><p id="catalog-status" class="catalog-status" role="status" aria-live="polite">Platform listelerinde yayımlanmış paketleri inceleyebilirsiniz.</p>'''
    for key, label in [('android', 'Android TV, Google TV ve telefon'), ('tizen', 'Samsung Tizen')]:
        c = DATA['catalogs'][key]
        body += f'''<section class="catalog-panel" data-catalog="{key}" id="catalog-{key}" role="tabpanel" aria-labelledby="tab-{key}"><h2>{e(label)} eklentileri</h2><p class="subtle">Yayımlanmış depo listesi · {DATE}. Paketler uyumlu sürüm koşullarına göre uygulama tarafından seçilir.</p><div class="copy-box"><label for="repo-{key}">Uygulamaya eklenecek depo adresi</label><input id="repo-{key}" readonly value="{e(c['source'])}" spellcheck="false">{f'<button class="button small" data-copy="repo-{key}" type="button">Adresi kopyala</button>'}<p role="status" aria-live="polite"></p></div><div class="actions">{button(f'#kurulum-{key}', 'Eklenti nasıl kurulur?', True, True)}{button(c['source'], 'GitHub deposu', small=True)}</div><div class="addon-grid">'''
        body = body.replace(f'<h2>{e(label)} eklentileri</h2>', f'<h2 id="{key}">{e(label)} eklentileri</h2>')
        # Keep compatibility variants together, without duplicating catalog cards.
        groups = {}
        for package in c['packages']:
            groups.setdefault(package['id'], []).append(package)
        packages = []
        for variants in groups.values():
            variants.sort(key=lambda item: tuple(int(part) for part in item['version'].split('.')), reverse=True)
            packages.append(variants)
        packages.sort(key=lambda variants: (variants[0].get('type') != 'site', variants[0]['id']))
        for variants in packages:
            p = variants[0]
            name = p.get('name', p['id'].upper())
            package_type = 'Site eklentisi' if p.get('type') == 'site' else 'Çözümleyici'
            older = ''
            if len(variants) > 1:
                older = '<details><summary>Diğer uyumlu sürümler</summary>' + ''.join(f'<p>Sürüm {e(v["version"])}<br>{e(package_requirements(v))}</p>' for v in variants[1:]) + '</details>'
            body += f'<article class="addon-card" data-addon><span class="package-type">{package_type}</span><h3>{e(name)}</h3><p>{e(p["id"].upper())} · Sürüm {e(p["version"])}</p><p>{e(package_requirements(p))}</p>{older}</article>'
        body += '</div></section>'
    body += '''<div class="notice">Android’de her site tek P paketiyle dağıtılır; eski P/R paketleri kullanımdan kaldırılmıştır. Güncel uygulama ve P paketlerini kullanın. Tizen’de site ve çözümleyici paketleri ayrı kalır; bağımlılıkları uygulama kurulum planına ekler. Android ve Tizen paketleri birbirinin yerine kullanılamaz. Burada listelenmesi, her kaynağın her an erişilebilir olduğunu göstermez.</div><div class="article-layout"><article class="prose"><h2 id="kurulum-android">Android’de depo ve eklenti kurma</h2><ol><li>Güncel Film Merkezi APK’sını kurup uygulamayı açın.</li><li><strong>Seçenekler → Güncelleme Merkezi → Depo ekle</strong> yolunu izleyin. Yukarıdaki Android depo adresini girin veya ilk kurulumda bulunan depoyu seçin.</li><li>Yayıncıyı doğrulayın ve istediğiniz uyumlu site eklentilerini seçin.</li><li>Kurulumu tamamlayın. Güncel Android eklentileri tek P paketi olarak kurulur. İşlem tamamlanınca Yeniden başlat seçeneğini kullanın.</li></ol><p><a href="/film-merkezi/android/">Android uygulama kurulumuna dönün.</a></p><h2 id="kurulum-tizen">Tizen’de depo ve eklenti kurma</h2><ol><li><strong>Seçenekler → Güncelleme Merkezi → Depolarım → Depo ekle</strong> yolunu açın.</li><li><strong>GitHub’da depo ara</strong> üzerinden <strong>Film-Merkezi</strong> arayın. Sonuçtan doğru depoyu seçin. Bulunamazsa <strong>Adresle depo ekle</strong> üzerinden yukarıdaki Tizen depo adresini girin.</li><li>Gösterilen yayıncı ve adresi inceleyip <strong>Ekle</strong> seçeneğini onaylayın.</li><li><strong>Yeni eklenti ekle</strong> ekranında site paketlerini seçip <strong>Seçilenleri yükle</strong> deyin. Gereken çözümleyiciler kurulum planına eklenir.</li><li>İndirme ve doğrulama tamamlandığında <strong>Uygula ve yeniden aç</strong> seçeneğine basın.</li></ol>'''
    body += '<div class="gallery">' + shot('/assets/images/tizen/guncelleme-merkezi.png', 'Tizen · Güncelleme Merkezi', IMAGE_NOTES['tizenGuide']) + shot('/assets/images/tizen/depo-arama.png', 'Tizen · depo arama', 'Görsel önceki 2.0.0 arayüzünden; güncel işlem adları metinde belirtilmiştir.') + '</div>'
    body += '''<h2 id="eklenti-guncelleme">Güncelleme ve uyumluluk</h2><p>Güncelleme Merkezi’nden güncellemeleri kontrol edin. Daha yeni uygulama veya çekirdek gerektiren bir paket varsa önce gereken güncellemeyi tamamlayın. Bir platformdaki P/R kodunu diğer platformun paket kimliği olarak kullanmayın.</p></article><aside class="sidebar"><h2>İlk kez mi kuruyorsunuz?</h2><a href="/film-merkezi/android/">Android TV kurulumu</a><a href="/film-merkezi/tizen/">Samsung Tizen kurulumu</a><a href="/destek/">Yardım ve sorun giderme</a></aside></div></div></section>'''
    page('/film-merkezi/eklentiler/', 'Film Merkezi eklentileri', 'Android ve Tizen için Film Merkezi eklenti kataloğu. Depo adresleri, arama, uyumluluk ve adım adım kurulum.', body, 'projects')


def package_requirements(package):
    requirements = []
    if package.get('minAppVersion'):
        requirements.append('Uygulama ' + package['minAppVersion'] + '+')
    if package.get('minAppVersionCode'):
        requirements.append('Uygulama sürüm kodu ' + str(package['minAppVersionCode']) + '+')
    if package.get('minCoreVersion'):
        requirements.append('Çekirdek ' + package['minCoreVersion'] + '+')
    return ' · '.join(requirements) or 'Uyumluluk uygulamada denetlenir.'


def pdf():
    p = PROJECTS['pdf']
    body = f'''<section class="page-hero split"><div class="container">{crumbs([('PDF Otomasyon', None)])}<div><p class="eyebrow">Windows için belge otomasyonu</p><h1>PDF’ler düzenli.<br><em>İşiniz daha kolay.</em></h1><p class="lead">Dosya adlarını belgenin içinden üretin. PDF’leri bölün, birleştirin ve ortak metne göre gruplayın. Tekrar eden işleri tek uygulamada yönetin.</p><div class="actions">{button(p['download'], 'Windows için indir', True)}{button('/pdf-otomasyon/kilavuz/', 'Kullanım rehberi')}</div><p class="meta">Sürüm {e(p['version'])} · Windows 10 / 11 · 64 bit · Ücretsiz kullanım</p></div><div class="hero-shot">{shot('/assets/images/pdf/01_rename_preview.png', 'İşlemden önce sonucu görün.', 'Örnek belgelerle hazırlanmış uygulama ekranı.', True)}</div></div></section>
<section class="section"><div class="container"><h2>Üç işlem. Daha düzenli belgeler.</h2><div class="feature-grid">'''
    body += feature('file', 'Yeniden adlandırın', 'Anahtar kelime, düzenli ifade veya seçili alanla metin alın. Dosya adlarını ön ek, son ek ve şablonlarla oluşturun.')
    body += feature('book', 'Bölün', 'Uzun PDF’leri sayfa sayısı, belirli aralıklar veya metin kurallarıyla ayrı dosyalara dönüştürün.')
    body += feature('plugin', 'Birleştirin', 'Belgeleri istediğiniz sırayla birleştirin veya aynı metne sahip dosyaları gruplar halinde bir araya getirin.')
    body += '''</div><div class="notice">Metin kuralları için PDF’de seçilebilir bir metin katmanı gerekir. Uygulamada yerleşik OCR bulunmaz. Tarama veya fotoğraf belgelerine önce harici bir OCR aracıyla metin katmanı ekleyin.</div></div></section>
<section class="section"><div class="container article-layout"><article class="prose"><h2 id="kurulum">İndirme ve kurulum</h2><ol><li>Windows 10/11 64 bit bilgisayarınıza kurulum dosyasını indirin.</li><li>Kurulum dosyasını çalıştırın ve sihirbazı tamamlayın. Uygulamayı kullanmak için ayrıca Python yüklemeniz gerekmez.</li><li>PDF Otomasyon’u açın. Yeniden Adlandır, Böl veya Birleştir sekmesinden bir işlem seçin.</li><li>İlk denemede örnek belgeler kullanın; çıktı klasörünü seçip önizleme sonuçlarını kontrol edin.</li></ol><p>Kurulum dosyası dijital olarak imzalanmamıştır; Windows güvenlik uyarısı gösterebilir. İndirme kaynağını ve sürüm dosyasını kontrol edin.</p><h2 id="kullanim">İlk işleminiz</h2><p>Örneğin bir faturadaki <strong>SAYIN</strong> kelimesinden sonraki firma adını alarak dosya adına dönüştürebilirsiniz. <strong>Önizleme Oluştur</strong> ile bulunan metni ve yeni adı görün, ardından işlemi uygulayın.</p>'''
    body += button('/pdf-otomasyon/kilavuz/', 'Adım adım kullanım rehberi', True)
    body += f'''</article><aside class="sidebar"><h2>İndirme bilgileri</h2><p>{e(p['filename'])}</p><a href="{e(p['release'])}">Sürüm notları</a><a href="{e(p['releases'])}">Tüm sürümler</a><a href="/pdf-otomasyon/gizlilik/">Uygulama gizliliği</a><a href="/pdf-otomasyon/lisans/">Ücretsiz kullanım lisansı</a><a href="/destek/#pdf">Destek</a><p>Yayın bilgileri {DATE} tarihinde kontrol edildi.</p></aside></div></section><section class="section"><div class="container"><h2>Uygulamadan görüntüler</h2><p class="subtle">Örnek belgelerle hazırlanmıştır. Görüntülere tıklayarak büyütebilirsiniz.</p><div class="gallery">'''
    for filename, title, desc in [
        ('02_split_preview.png', 'Tek PDF, düzenli parçalar', 'Sayfa sınırlarını ve çıktı adlarını işlemden önce inceleyin.'),
        ('03_group_merge_preview.png', 'Aynı metne sahip belgeler bir arada', 'Ortak metne göre gruplandırıp her grup için ayrı çıktı oluşturun.'),
        ('04_help_and_shortcuts.png', 'Uygulama içinden yardım', 'Kullanım bilgilerine ve klavye kısayollarına ulaşın.'),
        ('05_settings_and_language.png', 'Çalışma düzeninize uygun ayarlar', 'Dil, çıktı klasörü ve dosya adı çakışması tercihlerini yönetin.'),
    ]:
        body += shot('/assets/images/pdf/' + filename, title, desc)
    body += '</div></div></section>'
    page('/pdf-otomasyon/', 'PDF Otomasyon', 'Windows için PDF yeniden adlandırma, bölme ve birleştirme. İndirme, kurulum, örnekler ve ekran görüntüleri.', body, 'projects')


def pdf_documents():
    for name, slug, title, desc in [
        ('guide', 'kilavuz', 'PDF Otomasyon kullanım kılavuzu', 'Kurulumdan profillere: yeniden adlandırma, bölme ve birleştirme adımları.'),
        ('privacy', 'gizlilik', 'PDF Otomasyon gizlilik politikası', 'PDF Otomasyon için mevcut veri işleme ve gizlilik bilgileri.'),
        ('license', 'lisans', 'PDF Otomasyon kullanım lisansı', 'PDF Otomasyon ücretsiz kullanım lisansı ve koşulları.'),
    ]:
        source = (ROOT / f'data/pdf-{name}.html').read_text(encoding='utf-8')
        content = re.search(r'<article[^>]*>(.*?)</article>', source, re.S).group(1)
        replacements = {'support.html': '/destek/#pdf', 'privacy.html': '/pdf-otomasyon/gizlilik/', 'license.html': '/pdf-otomasyon/lisans/', 'index.html': '/pdf-otomasyon/', 'guide.html': '/pdf-otomasyon/kilavuz/'}
        for old, new in replacements.items():
            content = content.replace(f'href="{old}"', f'href="{new}"')
        content = content.replace('"assets/', '"/assets/images/pdf/')
        content = re.sub(r'(<a href="/assets/images/pdf/[^\"]+")', r'\1 data-lightbox', content)
        body = f'<section class="page-hero"><div class="container">{crumbs([("PDF Otomasyon", "/pdf-otomasyon/"), (title, None)])}<p class="eyebrow">PDF Otomasyon</p><h1>{title}</h1><p class="lead">{desc}</p></div></section><section class="section"><div class="container article-layout"><article class="prose">{content}</article><aside class="sidebar"><h2>PDF Otomasyon</h2><a href="/pdf-otomasyon/">Tanıtım ve indirme</a><a href="/pdf-otomasyon/kilavuz/">Kullanım kılavuzu</a><a href="/pdf-otomasyon/gizlilik/">Gizlilik</a><a href="/pdf-otomasyon/lisans/">Lisans</a><a href="/destek/#pdf">Yardım alın</a></aside></div></section>'
        page(f'/pdf-otomasyon/{slug}/', title, desc, body, 'guides' if name == 'guide' else 'projects')


def guides():
    body = f'<section class="page-hero"><div class="container">{crumbs([("Rehberler", None)])}<p class="eyebrow">Adım adım</p><h1>İlk adımdan<br><em>günlük kullanıma.</em></h1><p class="lead">Uygulamanızı seçin. İndirme, kurulum ve kullanım adımlarını kendi hızınızda takip edin.</p></div></section><section class="section"><div class="container"><div class="guide-grid">'
    for kind, title, desc, url in [
        ('tv', 'Android TV, Google TV ve telefon', 'Downloader kodu, APK kurulumu, ilk açılış ve güncellemeler.', '/film-merkezi/android/'),
        ('tv', 'Samsung Tizen', 'Public WGT, Apps2Samsung ile kurulum ve ilk açılış.', '/film-merkezi/tizen/'),
        ('plugin', 'Film Merkezi eklentileri', 'Platform seçimi, depo ekleme, eklenti kurulumu ve uyumluluk.', '/film-merkezi/eklentiler/'),
        ('file', 'PDF Otomasyon kurulumu', 'Windows kurulum dosyası, gereksinimler ve ilk işlem.', '/pdf-otomasyon/#kurulum'),
        ('book', 'PDF Otomasyon kullanımı', 'Yeniden adlandırma, bölme, birleştirme, profiller ve kısayollar.', '/pdf-otomasyon/kilavuz/'),
        ('file', 'XMLtoEXCEL kullanımı', 'XML klasörü seçimi, filtreler, Excel ve CSV raporları.', '/xmltoexcel/#kullanim'),
        ('search', 'Yardım ve sorun giderme', 'Sık sorulan sorular ve projelere göre destek bağlantıları.', '/destek/'),
    ]:
        body += f'<a class="guide-card" href="{url}">{icon(kind)}<h2 style="font-size:1.2rem">{title}</h2><p>{desc}</p></a>'
    page('/rehberler/', 'Kurulum ve kullanım rehberleri', 'Film Merkezi ve PDF Otomasyon için adım adım indirme, kurulum, kullanım ve eklenti rehberleri.', body + '</div></div></section>', 'guides')


def about():
    body = f'''<section class="page-hero"><div class="container">{crumbs([('Hakkında', None)])}<p class="eyebrow">enesk4yh4n-lab</p><h1>İhtiyaçtan doğan<br><em>projeler.</em></h1><p class="lead">TV’de içerik keşfetmekten bilgisayarda belgeleri düzenlemeye: geliştirdiğimiz uygulamaları tek yerde topluyoruz.</p></div></section><section class="section"><div class="container article-layout"><article class="prose"><h2>Bu sitede neler var?</h2><p>Film Merkezi, PDF Otomasyon ve XMLtoEXCEL’in tanıtımlarını, uygulamalardan alınmış ekran görüntülerini, yayımlanmış indirmelerini ve kullanım rehberlerini burada bulabilirsiniz.</p><p><strong>Film Merkezi</strong>, Android TV/Google TV ve Samsung Tizen için katalog ve oynatma uygulamasıdır. <strong>PDF Otomasyon</strong>, Windows’ta tekrar eden PDF işlemlerini düzenlemeyi amaçlar. <strong>XMLtoEXCEL</strong>, e-Fatura ve e-İrsaliye XML dosyalarını Excel raporlarına dönüştürür.</p><h2>Geri bildirimle gelişir.</h2><p>Bir sorunla karşılaşırsanız ilgili projenin destek bağlantısını kullanabilirsiniz. Uygulama sürümü ve sorunu tekrar etme adımları, geri bildiriminizi anlamayı kolaylaştırır.</p><div class="actions">{button('/#projeler', 'Projeleri keşfedin', True)}{button('/destek/', 'Geri bildirim paylaşın')}</div><h2>Kaynaklar ve lisanslar</h2><p>Her projenin kullanım ve lisans koşulları kendi deposunda veya lisans sayfasında yer alır. Sitedeki tüm uygulamaların aynı lisansa sahip olduğu varsayılmamalıdır.</p><p><a href="{GITHUB}">GitHub projelerini inceleyin</a> · <a href="/pdf-otomasyon/lisans/">PDF Otomasyon lisansı</a></p></article><aside class="sidebar"><h2>Hızlı bağlantılar</h2><a href="/film-merkezi/">Film Merkezi</a><a href="/pdf-otomasyon/">PDF Otomasyon</a><a href="/rehberler/">Rehberler</a></aside></div></section>'''
    page('/hakkinda/', 'Hakkında', 'enesk4yh4n-lab projeleri: Film Merkezi ve PDF Otomasyon hakkında.', body, 'about')


def support():
    body = f'''<section class="page-hero"><div class="container">{crumbs([('Destek', None)])}<p class="eyebrow">Yardım &amp; geri bildirim</p><h1>Birlikte<br><em>çözelim.</em></h1><p class="lead">Önce kısa yanıtları inceleyin. Sorun devam ederse ilgili projenin GitHub sayfasından bildirebilirsiniz.</p></div></section><section class="section"><div class="container"><div class="support-grid">'''
    for key, label, ident in [('android', 'Film Merkezi · Android', 'android'), ('tizen', 'Film Merkezi · Tizen', 'tizen'), ('pdf', 'PDF Otomasyon', 'pdf'), ('xml', 'XMLtoEXCEL', 'xml')]:
        p = PROJECTS[key]
        body += f'<article class="feature" id="{ident}"><h2 style="font-size:1.25rem">{label}</h2><p>Kurulum ve kullanım için rehbere bakın; hata veya öneriler için proje sayfasını kullanın.</p><a href="{e(p["source"])}/issues">Sorun bildir / öneri paylaş</a><br><a href="{e(p["releases"])}">Sürümler ve yenilikler</a></article>'
    body += '''</div><div class="prose"><h2>Sık sorulan sorular</h2>'''
    body += faq([
        ('TV’m için hangi Film Merkezi sürümünü seçmeliyim?', 'Android TV veya Google TV kullanıyorsanız APK sürümünü, Samsung Tizen kullanıyorsanız public WGT sürümünü seçin. Dosyalar farklı platformlara yöneliktir.'),
        ('Eklentiyi ekledim ama katalog boş.', 'Depo eklemek ile site paketini kurmak ayrı işlemlerdir. Güncelleme Merkezi’nden uyumlu site paketlerini seçip kurun; işlem sonrasında uygulamayı yeniden açın.'),
        ('Her filmde aynı kalite veya altyazı var mı?', 'Hayır. Kalite, ses, altyazı ve erişilebilirlik kaynak sağlayıcısına, eklentiye ve cihazınıza bağlıdır.'),
        ('PDF Otomasyon için Python kurmalı mıyım?', 'Hayır. Windows kurulum dosyasından yüklediğiniz uygulamayı kullanmak için ayrıca Python kurmanız gerekmez.'),
        ('Taranmış PDF’den dosya adı üretebilir miyim?', 'Metin kuralları için seçilebilir metin katmanı gerekir. PDF Otomasyon’da yerleşik OCR bulunmaz; önce harici bir OCR aracıyla metin katmanı ekleyin.'),
        ('PDF dosyalarım internete yüklenir mi?', 'PDF Otomasyon’un belge işleme akışı bilgisayarınızda çalışır. Ayrıntılar PDF Otomasyon gizlilik sayfasında yer alır.'),
    ])
    body += '''<h2>Bildirimde ne yazmalı?</h2><p>Uygulama sürümünü, işletim sistemi veya TV modelini, sorunun oluştuğu adımları ve beklediğiniz sonucu belirtin. Film Merkezi için ilgili eklentinin adını da ekleyin. Ekran görüntüsü paylaşacaksanız kişisel bilgileri gizleyin; özel belgeleri veya hesap bilgilerini herkese açık hata bildirimine yüklemeyin.</p><p>GitHub üzerinden bildirim yapmak için GitHub hesabı gerekir. Kurulum adımları için <a href="/rehberler/">rehberlere dönün</a>.</p></div></div></section>'''
    page('/destek/', 'Destek ve sık sorulan sorular', 'Film Merkezi ve PDF Otomasyon için yardım, sorun giderme, sürüm notları ve geri bildirim bağlantıları.', body, 'support')


def privacy():
    body = f'''<section class="page-hero"><div class="container">{crumbs([('Site gizliliği', None)])}<h1>Site gizliliği</h1><p class="lead">Bu proje sitesinin çalışma biçimi.</p></div></section><section class="section"><article class="container prose"><h2>Basit bir tanıtım sitesi</h2><p>Bu sitede üyelik, iletişim formu, reklam, analitik betiği veya üçüncü taraf yazı tipi bulunmaz. Eklenti araması tarayıcınızda çalışır; arama metniniz sunucuya gönderilmez. Site uygulama belgelerinizi işlemez.</p><h2>Barındırma ve dış bağlantılar</h2><p>Yayın hedefi GitHub Pages’tir. İndirme ve destek bağlantıları GitHub’a; bazı kurulum bağlantıları ilgili hizmetlere gider. GitHub, barındırma ve indirme işlemlerinde teknik erişim bilgilerini kendi <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">gizlilik bildirimi</a> kapsamında işleyebilir.</p><h2>Uygulamaların gizliliği</h2><p>Bu sayfa web sitesini açıklar. <a href="/pdf-otomasyon/gizlilik/">PDF Otomasyon’un mevcut gizlilik politikasını</a> ayrıca inceleyebilirsiniz. Film Merkezi hakkında güncel bilgiler ilgili proje deposunda bulunur.</p></article></section>'''
    page('/gizlilik/', 'Site gizliliği', 'enesk4yh4n-lab proje sitesi için gizlilik ve dış bağlantı bilgileri.', body)


def xml_project_card():
    return '<article class="project-card"><div class="xml-preview"><img src="/assets/images/xmltoexcel-icon.png" alt="" width="110" height="110"><span>XML to EXCEL</span><p>e-Fatura · e-İrsaliye · Excel / CSV</p></div><div class="project-info"><div class="project-top"><img class="app-icon" src="/assets/images/xmltoexcel-icon.png" alt="" width="48" height="48"><h3>XMLtoEXCEL</h3></div><p>GİB UBL biçimindeki fatura ve irsaliyeleri önizleyin, filtreleyin ve seçtiğiniz sütunlarla Excel raporlarına dönüştürün.</p><div class="tags"><span class="tag">Windows 64 bit</span><span class="tag">Excel / CSV</span></div><div class="actions">' + button('/xmltoexcel/', 'Projeyi keşfet', True) + button('/xmltoexcel/#kullanim', 'Kullanım kılavuzu') + '</div></div></article>'


def xml_page():
    project = PROJECTS['xml']
    body = f'''<section class="page-hero"><div class="container">{crumbs([('XMLtoEXCEL', None)])}<p class="eyebrow">Windows için XML raporlama</p><h1>XML belgeleriniz,<br><em>Excel raporlarınız.</em></h1><p class="lead">GİB UBL biçimindeki e-Fatura ve e-İrsaliye dosyalarını önizleyin, filtreleyin ve Excel raporlarına dönüştürün. Belge türü otomatik algılanır.</p><div class="actions">{button(project['download'], 'Windows için indir', True)}{button('#kullanim', 'Kullanım kılavuzu')}</div><p class="meta">Sürüm {e(project['version'])} · Windows 64 bit · EXE · Python kurulumu gerekmez</p></div></section><section class="section"><div class="container"><div class="feature-grid">'''
    body += feature('search', 'Önce inceleyin', 'Dosya ve satır önizlemesiyle verileri kontrol edin; arama ve tarih filtrelerini uygulayın.')
    body += feature('file', 'Raporunuzu seçin', 'Rapora girecek sütunları belirleyin. Excel raporu veya CSV tablosu oluşturun.')
    body += feature('book', 'Ayrıntılar ve özetler', 'Fatura, gün, müşteri, ürün veya araç bazındaki raporlarla belgelerinizi inceleyin.')
    body += f'''</div></div></section><section class="section"><div class="container article-layout"><article class="prose"><h2 id="kurulum">İndirme ve kurulum</h2><ol><li><a href="{e(project['download'])}">XMLtoExcel.exe dosyasını indirin.</a></li><li>Dosyayı yazma izniniz olan bir klasöre kaydedin.</li><li>Çift tıklayarak uygulamayı açın. Ayrı bir Python kurulumu gerekmez.</li></ol><h2 id="kullanim">Nasıl kullanılır?</h2><ol><li><strong>XML Klasörü → Gözat</strong> ile belge klasörünü seçin. Gerekiyorsa <strong>Alt klasörleri de tara</strong> seçeneğini açın.</li><li><strong>Tara</strong> düğmesine basın. Önizleme listesinden istemediğiniz dosyaların işaretini kaldırın; arama veya tarih filtresi uygulayın.</li><li><strong>Çıktı</strong> bölümünden Excel dosyasının konumunu seçin. <strong>Sütunlar</strong> ile raporda yer alacak alanları belirleyin.</li><li>Var olan raporu güncellemek için <strong>Mevcut dosyaya ekle</strong>, yeni dönem raporu için <strong>Tarihli yeni dosya</strong> seçeneğini kullanın.</li><li><strong>Excel’e Aktar</strong> düğmesine basın; işlem bitince <strong>Aç</strong> ile raporu açın. Düz metin tablo için <strong>CSV Aktar</strong> seçeneğini kullanın.</li></ol><h3>Fatura ve irsaliye aynı klasördeyse</h3><p><strong>Dosya → Her İki Belge Türünü Aktar</strong> komutunu seçip hedef klasörü gösterin. Faturalar için <code>faturalar.xlsx</code>, irsaliyeler için <code>sevkiyatlar.xlsx</code> oluşturulur. Arama ve tarih filtreleri iki rapora da uygulanır; önizlemedeki dosya işaretleri tek tür aktarımında geçerlidir.</p><h2 id="raporlar">Raporlarda neler var?</h2><h3>e-Fatura</h3><p>Ürün, miktar, birim fiyat, tutar, KDV ve stopaj (tevkifat); fatura, gün, müşteri ve ürün bazında özetler.</p><h3>e-İrsaliye</h3><p>Ürün, sevk tarihi, araç plakası, teslim bilgileri ve kg cinsinden ağırlık; gün, araç ve ürün bazında özetler. Kilogram, ton ve gram kg’a çevrilir; diğer veya eksik birimler kg toplamına alınmaz.</p><div class="notice">Fatura Özeti’ndeki Fark, XML’deki Belge Ödenecek tutarından aktarılan kalemlerin Satır Toplamı çıkarılarak hesaplanır. Ek bedel, indirim veya filtrelenen kalemler nedeniyle bu tutarlar farklı olabilir.</div><h2 id="yardim">Uyarılar ve güncelleme</h2><p>Okuma sorunlarını ve veri uyarılarını <strong>Uyarılar ve Hatalar</strong> panelinde veya rapordaki <strong>Hatalı XML</strong> sayfasında inceleyin.</p><p><strong>Yardım → Güncellemeleri Denetle</strong> ile kararlı sürümü sorgulayın. Yeni sürüm varsa onayınızla GitHub sürüm sayfası açılır. Uygulamayı kapatıp yeni EXE dosyasıyla değiştirin.</p><p>XML okuma ve rapor oluşturma bilgisayarınızda yapılır. Güncelleme kontrolünde GitHub’dan sürüm bilgisi sorgulanır.</p></article><aside class="sidebar"><h2>XMLtoEXCEL</h2><a href="{e(project['release'])}">Sürüm notları</a><a href="{e(project['source'])}">Proje sayfası</a><a href="{e(project['source'])}/issues">Sorun bildir</a><p>Destek talebine gerçek fatura, irsaliye veya kişisel bilgi içeren görüntüler eklemeyin.</p><p>Yayın bilgileri {DATE} tarihinde kontrol edildi.</p></aside></div></section>'''
    page('/xmltoexcel/', 'XMLtoEXCEL · XML’den Excel’e', 'e-Fatura ve e-İrsaliye XML dosyalarını Windows’ta Excel ve CSV raporlarına dönüştürün. İndirme, kurulum ve kullanım kılavuzu.', body, 'xml')


def main():
    OUT.mkdir(exist_ok=True)
    shutil.copytree(ROOT / 'assets', OUT / 'assets', dirs_exist_ok=True)
    home()
    film()
    platform('android')
    platform('tizen')
    catalog()
    pdf()
    pdf_documents()
    xml_page()
    guides()
    about()
    support()
    privacy()
    page('/404.html', 'Sayfa bulunamadı', 'Aradığınız sayfa bulunamadı.', '<section class="error-page"><div class="container"><p class="eyebrow">404 · Sayfa bulunamadı</p><h1>Burada bir sayfa yok.</h1><p class="lead">Bağlantı değişmiş olabilir. Projelere veya rehberlere dönerek devam edebilirsiniz.</p><div class="actions">' + button('/', 'Ana sayfaya dön', True) + button('/rehberler/', 'Rehberler') + '</div></div></section>', noindex=True)
    (OUT / '.nojekyll').write_text('', encoding='utf-8')
    (OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n', encoding='utf-8')
    (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{BASE}{path}</loc></url>' for path in PAGES) + '</urlset>\n', encoding='utf-8')
    print(f'Built {len(PAGES)} pages + 404 in {OUT}')


if __name__ == '__main__':
    main()
