"""Refresh public release/index snapshots; never changes application repositories."""
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OWNER = 'enesk4yh4n-lab'


def get(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'enesk4yh4n-lab-website', 'Accept': 'application/json'})
    with urllib.request.urlopen(request, timeout=40) as response:
        return json.load(response)


def main():
    projects = {}
    for key, repo, suffix in [
        ('android', 'Film-Merkezi-AndroidTV-GoogleTV', '.apk'),
        ('tizen', 'TizenTV-Film-Merkezi', '-public.wgt'),
        ('pdf', 'PDF-Otomasyon', '.exe'),
        ('xml', 'XMLtoEXCEL', '.exe'),
    ]:
        release = get(f'https://api.github.com/repos/{OWNER}/{repo}/releases/latest')
        asset = next(a for a in release['assets'] if a['name'].endswith(suffix))
        projects[key] = {
            'repo': repo, 'version': release['tag_name'].removeprefix('v'),
            'download': asset['browser_download_url'], 'filename': asset['name'],
            'release': release['html_url'], 'releases': f'https://github.com/{OWNER}/{repo}/releases',
            'source': f'https://github.com/{OWNER}/{repo}',
        }
    catalogs = {}
    for platform, repo, filename in [
        ('android', 'Film-Merkezi-AndroidTV-GoogleTV-Eklentiler', 'filmmerkezi-android-repository.json'),
        ('tizen', 'Film-Merkezi-Eklentiler', 'filmmerkezi-repository.json'),
    ]:
        url = f'https://raw.githubusercontent.com/{OWNER}/{repo}/main/{filename}'
        index = get(url)
        packages = []
        # Keep exact published package IDs and versions; do not merge platform namespaces.
        for package in index.get('packages', index.get('plugins', [])):
            packages.append({key: package[key] for key in (
                'id', 'name', 'type', 'version', 'minAppVersion', 'minAppVersionCode',
                'minCoreVersion', 'description',
            ) if key in package})
        if not packages:
            raise ValueError(f'Empty published index: {platform}')
        catalogs[platform] = {'source': f'https://github.com/{OWNER}/{repo}', 'index': url,
                              'revision': index.get('revision'), 'packages': packages}
    snapshot = {'checkedAt': datetime.now(timezone.utc).isoformat(), 'projects': projects, 'catalogs': catalogs}
    destination = ROOT / 'data' / 'published.json'
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Public release and catalog snapshot saved:', ', '.join(f'{p}: {len(c["packages"])} packages' for p, c in catalogs.items()))


if __name__ == '__main__':
    main()
