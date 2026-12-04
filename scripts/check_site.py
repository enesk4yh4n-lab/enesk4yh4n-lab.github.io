"""Check generated navigation, fragment targets, assets and public download URLs."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist'


class Document(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.refs = []
        self.images = []
        self.h1 = 0
        self.lang = None
        self.canonical = None
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'html':
            self.lang = a.get('lang')
        if tag == 'h1':
            self.h1 += 1
        if tag in ('a', 'link') and a.get('href'):
            self.refs.append(a['href'])
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonical = a.get('href')
        if tag in ('img', 'script') and a.get('src'):
            self.refs.append(a['src'])
        if tag == 'img':
            self.images.append(a)


def main():
    docs = {p.resolve(): Document(p.read_text(encoding='utf-8')) for p in OUT.rglob('*.html')}
    errors = []
    refs = 0
    for path, doc in docs.items():
        label = str(path.relative_to(OUT))
        if doc.lang != 'tr' or doc.h1 != 1 or not doc.canonical:
            errors.append(f'{label}: missing Turkish language, single h1 or canonical')
        duplicates = [name for name, count in Counter(doc.ids).items() if count > 1]
        if duplicates:
            errors.append(f'{label}: duplicate IDs {duplicates}')
        for image in doc.images:
            if 'alt' not in image:
                errors.append(f'{label}: image missing alt')
        for ref in doc.refs:
            refs += 1
            url = urlsplit(ref)
            if url.scheme or url.netloc:
                continue
            target = (OUT / unquote(url.path.lstrip('/'))) if url.path.startswith('/') else path.parent / unquote(url.path)
            if not url.path:
                target = path
            if target.is_dir():
                target /= 'index.html'
            target = target.resolve()
            if not target.is_relative_to(OUT.resolve()) or not target.is_file():
                errors.append(f'{label}: missing local target {ref}')
            elif url.fragment and target in docs and unquote(url.fragment) not in docs[target].ids:
                errors.append(f'{label}: missing fragment {ref}')
    snapshot = json.loads((ROOT / 'data/published.json').read_text(encoding='utf-8'))
    for platform, project in snapshot['projects'].items():
        if not project['download'].startswith('https://github.com/enesk4yh4n-lab/'):
            errors.append(f'{platform}: unexpected download host')
    for page in docs:
        text = page.read_text(encoding='utf-8')
        if 'Film Merkezi Windows' in text or 'Film Merkezi · Windows' in text:
            errors.append(f'{page}: cancelled Film Merkezi Windows project included')
    if errors:
        raise SystemExit('\n'.join(errors))
    print(f'PASS: {len(docs)} HTML pages; {refs} link/asset references; fragment targets, IDs, metadata and image alternatives checked.')


if __name__ == '__main__':
    main()
