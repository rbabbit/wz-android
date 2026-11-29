"""Generate offline Android/WebView dictionaries from the retained Warzone PO files.

No native build or network service. Fuzzy/empty translations retain gettext's
English fallback. Do not modify gameplay catalog names or component identifiers.
"""
from pathlib import Path
import ast, csv, json, re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'translations/warzone-upstream'
OUTPUT = ROOT / 'app/src/main/assets/warzone/ui/locales'

def messages(path):
    entry, field, fuzzy = {}, None, False
    for line in path.read_text(encoding='utf-8-sig').splitlines() + ['']:
        if not line.strip():
            if entry.get('msgid') and not entry.get('msgctxt') and not fuzzy:
                value = entry.get('msgstr') or entry.get('msgstr[0]')
                if value:
                    yield entry['msgid'], value
            entry, field, fuzzy = {}, None, False
        elif line.startswith('#,'):
            fuzzy |= 'fuzzy' in line
        elif line.startswith('#'):
            continue
        elif line.startswith('"') and field:
            entry[field] += ast.literal_eval(line)
        else:
            match = re.match(r'(msgid|msgid_plural|msgctxt|msgstr(?:\[\d+\])?)\s+(".*")$', line)
            if match:
                field = match[1]
                entry[field] = ast.literal_eval(match[2])

def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with (ROOT / 'translations/mobile-labels.tsv').open(encoding='utf-8', newline='') as stream:
        supplements = {row.pop('locale'): row for row in csv.DictReader(stream, delimiter='|')}
    with (ROOT / 'translations/mobile-navigation.tsv').open(encoding='utf-8', newline='') as stream:
        for row in csv.DictReader(stream, delimiter='|'):
            supplements[row.pop('locale')].update(row)
    locales = []
    for source in sorted(SOURCE.glob('*.po')):
        catalog = dict(messages(source))
        guide = ROOT / 'translations/warzone-upstream-guide' / source.name
        if guide.exists():
            for key, value in messages(guide):
                catalog.setdefault(key, value)
        catalog.update(supplements.get(source.stem, {}))
        (OUTPUT / (source.stem + '.json')).write_text(json.dumps(catalog, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
        locales.append({'code': source.stem, 'messages': len(catalog)})
    native = json.loads((ROOT / 'translations/warzone-languages.json').read_text(encoding='utf-8'))
    for row in native:
        if row['catalog'] == 'sr_RS':
            row['catalog'] = 'sr_CS'  # Retained Warzone catalog filename.
    (OUTPUT / 'index.json').write_text(json.dumps({'schema': 1, 'locales': locales, 'nativeLanguages': native}, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'locales': len(locales), 'messages': sum(row['messages'] for row in locales)}))

if __name__ == '__main__':
    main()
