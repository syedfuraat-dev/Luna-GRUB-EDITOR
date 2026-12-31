"""Rebuild the offline editor with Python 3, without network access."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent
src = root / 'src'
assets = json.loads((src / 'assets.json').read_text(encoding='utf-8'))
for key, filename in [('setup', 'setup.py'), ('guide', 'guide.txt'), ('credits', 'CREDITS.txt')]:
    assets[key] = (src / filename).read_text(encoding='utf-8')
assets['logos'] = json.loads((src / 'presets.json').read_text(encoding='utf-8'))
assets['notices'] = (src / 'PRESET-LICENSES.txt').read_text(encoding='utf-8')
assets['credits'] += '\n' + assets['notices']
data = json.dumps(assets, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
template = (src / 'index.html').read_text(encoding='utf-8')
(root / 'Luna-Studio.html').write_text(template.replace('ASSET_OBJECT', data), encoding='utf-8')
