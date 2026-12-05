"""Record completed manual review: PAGE_ID or form:FORM_ID. Does not translate."""
import argparse
import json
from pathlib import Path
from check_languages import digest, LANGUAGES

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('page_id')
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
path = root / 'docs/translation-status.json'
manifest = json.loads(path.read_text(encoding='utf-8'))
if args.page_id.startswith('form:'):
    record = next((p for p in manifest['issue_forms'] if p['id'] == args.page_id[5:]), None)
    if record is None:
        parser.error('Unknown form id')
    source_hash = digest(root/record['files']['en']['path'])
    for item in record['files'].values():
        item['sha256'] = digest(root/item['path'])
        item['source_sha256'] = source_hash
else:
    record = next((p for p in manifest['pages'] if p['id'] == args.page_id), None)
    if record is None:
        parser.error('Unknown page id')
    source_hash = digest(root/record['paths']['en'])
    record['review'] = {lang: {'content_sha256':digest(root/record['paths'][lang]), 'source_sha256':source_hash} for lang in LANGUAGES}
path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Recorded review for', args.page_id, '- run python tools/check_languages.py next.')
