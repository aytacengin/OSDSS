"""Check five-language documentation before any project change or publication.

Checks presence, navigation, local documentation links and recorded review hashes.
Hashes detect edits; they do not judge translation quality or translate content.
"""
import hashlib
import json
from pathlib import Path
import re
import sys

LANGUAGES = {'en': 'English', 'tr': 'Türkçe', 'zh': '简体中文', 'hi': 'हिन्दी', 'ar': 'العربية'}
URL = 'https://github.com/aytacengin/OSDSS/blob/main/'


def digest(path):
    return hashlib.sha256(path.read_text(encoding='utf-8').replace('\r\n', '\n').encode('utf-8')).hexdigest()


def navigation(paths, language):
    return ' · '.join(f'**{label}**' if code == language else f'[{label}]({URL}{paths[code]})' for code, label in LANGUAGES.items())


def check(root):
    errors = []
    manifest = json.loads((root / 'docs/translation-status.json').read_text(encoding='utf-8'))
    known = set()
    for page in manifest['pages']:
        paths = page['paths']
        if set(paths) != set(LANGUAGES):
            errors.append(f"{page['id']}: all five language paths are required")
            continue
        if len(set(paths.values())) != 5:
            errors.append(f"{page['id']}: translations must have distinct files")
        source = root / paths['en']
        source_hash = digest(source) if source.is_file() else None
        for lang, path in paths.items():
            known.add(path)
            target = root / path
            if not target.is_file():
                errors.append(f'{path}: missing translation')
                continue
            text = target.read_text(encoding='utf-8')
            if navigation(paths, lang) not in '\n'.join(text.splitlines()[:12]):
                errors.append(f'{path}: missing or wrong five-language navigation near the top')
            state = page['review'].get(lang, {})
            if state.get('content_sha256') != digest(target):
                errors.append(f'{path}: content changed since the recorded translation review')
            if state.get('source_sha256') != source_hash:
                errors.append(f'{path}: translation review is stale relative to English')
            if len(text.splitlines()) < 6:
                errors.append(f'{path}: incomplete document')
            for image in re.findall(r'!\[[^\]]*\]\(([^)]+)\)', text):
                preview = re.search(r'(?:^|/)preview-([a-z_]+)\.png$', image)
                if preview:
                    if preview.group(1) != lang:
                        errors.append(f'{path}: screenshot language must be {lang}, found {preview.group(1)}')
                    if not re.match(r'[a-z]+:', image) and not (target.parent / image).is_file():
                        errors.append(f'{path}: missing screenshot {image}')
            for link in re.findall(r'(?<!!)\[[^\]]*\]\(([^)]+)\)', text):
                link = link.split('#')[0]
                if link.startswith(URL):
                    linked = root / link[len(URL):]
                elif link and not re.match(r'[a-z]+:', link):
                    linked = target.parent / link
                else:
                    continue
                if linked.suffix == '.md' and not linked.is_file():
                    errors.append(f'{path}: missing documentation link {link}')
    actual = {p.relative_to(root).as_posix() for p in root.glob('*.md')}
    actual |= {p.relative_to(root).as_posix() for p in (root/'docs').rglob('*.md')}
    actual |= {p.relative_to(root).as_posix() for p in (root/'.github').rglob('*.md')}
    actual |= {p.relative_to(root).as_posix() for p in (root/'assets').rglob('*.md')}
    actual |= {p.relative_to(root).as_posix() for p in (root/'examples').rglob('*.md')}
    for path in sorted(actual-known):
        errors.append(f'{path}: document has no five-language manifest entry')
    known_forms = set()
    for group in manifest['issue_forms']:
        english = group['files'].get('en', {})
        english_path = root / english.get('path', '__missing__')
        source_hash = digest(english_path) if english_path.is_file() else None
        for lang in LANGUAGES:
            record = group['files'].get(lang)
            if not record or not (root / record['path']).is_file():
                errors.append(f"{group['id']}/{lang}: missing issue form")
                continue
            p = root / record['path']
            known_forms.add(record['path'])
            content = p.read_text(encoding='utf-8')
            if record['sha256'] != digest(p):
                errors.append(f'{p.name}: issue-form translation review is stale')
            if record.get('source_sha256') != source_hash:
                errors.append(f'{p.name}: form review is stale relative to English')
            for code, label in LANGUAGES.items():
                if code != lang and f'template={Path(group["files"][code]["path"]).name}' not in content:
                    errors.append(f'{p.name}: missing {label} form switch')
    actual_forms = {p.relative_to(root).as_posix() for p in (root/'.github/ISSUE_TEMPLATE').glob('*.y*ml') if p.name not in {'config.yml', 'config.yaml'}}
    for path in sorted(actual_forms-known_forms):
        errors.append(f'{path}: issue form has no five-language manifest entry')
    return errors


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    try:
        errors = check(root)
    except (OSError, KeyError, ValueError) as exc:
        errors = [str(exc)]
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    print('Five-language documentation, navigation, issue forms and review records are current.')
