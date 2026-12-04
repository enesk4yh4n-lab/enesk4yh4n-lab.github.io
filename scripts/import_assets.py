"""One-time local import. The build uses only the committed copies, never these paths."""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = Path('D:/Projelerim')
PDF = PROJECTS / 'PDFOtomasyon/kaynakkod/packaging/store_submission/web'
TIZEN = PROJECTS / 'Film Merkezi/Tizen/kaynakkod'
ANDROID = PROJECTS / 'Film Merkezi/Android'


def main():
    copies = {}
    for file in (PDF / 'assets').glob('*.png'):
        copies[f'assets/images/pdf/{file.name}'] = file
    copies['assets/images/film-icon.png'] = ANDROID / 'icon.png'
    copies['assets/images/android-home.png'] = ANDROID / 'reports/classic-090/screenshots/release-home.png'
    for name in ['anasayfa', 'filmler', 'diziler', 'guncelleme-merkezi', 'depo-arama', 'depo-adres', 'ilk-kurulum', 'ilk-depo']:
        copies[f'assets/images/tizen/{name}.png'] = TIZEN / f'docs/gorseller/{name}.png'
    for name in ['guide', 'privacy', 'license']:
        copies[f'data/pdf-{name}.html'] = PDF / f'{name}.html'
    for destination, source in copies.items():
        target = ROOT / destination
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    provenance = {
        'pdf': 'PDF Otomasyon 1.19.0; mevcut tanıtım sayfasından; örnek belgeler.',
        'android': 'Önceki Android 0.9.0 sürümü. Güncel görünüm farklılık gösterebilir.',
        'tizen': 'Tizen 3 emülatöründen alınmıştır; WGT 2.0.0 / çekirdek 2.1.5. Önceki sürüm görünümüdür.',
        'tizenGuide': 'Önceki 2.0.0 arayüzünün tarayıcıda görüntülenmiş örnek kurulum ekranı. Güncel adımlar metinde anlatılır.',
    }
    (ROOT / 'data/image-sources.json').write_text(json.dumps(provenance, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'{len(copies)} assets and documents imported.')


if __name__ == '__main__':
    main()
