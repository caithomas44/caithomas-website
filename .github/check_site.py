"""Site checks, run on every push by .github/workflows/checks.yml, and by hand before pushing:
    python .github/check_site.py
Fails if any page loads a tracker itself (only script.js may, after consent), if structured data
is not valid JSON, if a FAQ question or answer in the structured data is not on the page word for word,
or if a link to a place on the same page has nowhere to land."""
import html
import json
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent)
TRACKERS = re.compile(r'googletagmanager\.com|google-analytics\.com|connect\.facebook\.net|clarity\.ms')


def walk(node):
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk(value)


def flat(text):
    return ' '.join(text.split())


problems = []
pages = sorted(p for p in root.rglob('*.html') if '.git' not in p.parts)
for page in pages:
    name = page.relative_to(root).as_posix()
    source = page.read_text(encoding='utf-8')
    if TRACKERS.search(source):
        problems.append(f'{name}: loads a tracker directly; only script.js may, after consent')
    ids = set(re.findall(r'\bid="([^"]+)"', source))
    for target in re.findall(r'href="#([^"]+)"', source):
        if target != 'top' and target not in ids:  # browsers scroll to the top for #top without an id
            problems.append(f'{name}: link to #{target} has no matching id on the page')
    visible = flat(html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<script\b.*?</script>', ' ', source, flags=re.S))))
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', source, re.S):
        try:
            data = json.loads(block)
        except ValueError as error:
            problems.append(f'{name}: structured data is not valid JSON ({error})')
            continue
        for node in walk(data):
            if node.get('@type') != 'FAQPage':
                continue
            for question in node['mainEntity']:
                for words in (question['name'], question['acceptedAnswer']['text']):
                    if flat(words) not in visible:
                        problems.append(f'{name}: FAQ text not on the page: "{words[:70]}"')

if problems:
    print('\n'.join(problems))
    sys.exit(1)
print(f'OK: {len(pages)} pages checked')
