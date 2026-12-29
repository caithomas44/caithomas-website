"""Publishes queued articles whose date has come. Run each morning by .github/workflows/publish.yml:
    python .github/publish_due.py <queue folder> <site folder> [YYYY-MM-DD]
The queue is the `drafts` branch: insights/<slug>/index.html, one folder per article. An article is due when
the date in its article:published_time is today or earlier and the site has no insights/<slug>/ yet.
Each due article is copied in, then added to the articles page (insights/index.html), the home page's
Articles section (which keeps the newest three), sitemap.xml and llms.txt.
The card and the llms.txt line are read from the article's own og:title, article:section and og:description.
A queued folder may also hold links.json: edits to older articles, so they link to the new one on the day it goes out."""
import datetime
import html
import json
import pathlib
import re
import shutil
import sys

queue, site = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
today = sys.argv[3] if len(sys.argv) > 3 else datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d')
ICON = ('<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h7M9 17h7"/></svg>')


def meta(source, name):
    found = re.search(r'<meta (?:property|name)="%s" content="([^"]*)"' % re.escape(name), source)
    if not found:
        sys.exit(f'{name} is missing from a queued article')
    return found.group(1)


def edit(path, pattern, replacement):
    """Replaces exactly one match, keeping the file's own line endings; stops if the place is not found."""
    text = path.read_bytes().decode('utf-8')
    newline = '\r\n' if '\r\n' in text else '\n'
    text, count = re.subn(pattern, replacement, text.replace('\r\n', '\n'), count=1, flags=re.S)
    if count != 1:
        sys.exit(f'{path.name}: could not find where to add the article')
    path.write_bytes(text.replace('\n', newline).encode('utf-8'))


due = []
for page in sorted(queue.glob('insights/*/index.html')):
    source = page.read_text(encoding='utf-8')
    date = meta(source, 'article:published_time')[:10]
    if date <= today and not (site / 'insights' / page.parent.name).exists():
        due.append((date, page.parent.name, source))

for date, slug, source in sorted(due):
    url = f'https://www.caithomas.com/insights/{slug}/'
    if meta(source, 'og:url') != url:
        sys.exit(f'{slug}: og:url does not match its folder')
    title, badge, summary = meta(source, 'og:title'), meta(source, 'article:section'), meta(source, 'og:description')
    shutil.copytree(queue / 'insights' / slug, site / 'insights' / slug)
    # links.json is {page: [[old text, new text], ...]}. An edit that does not match exactly once is skipped,
    # so a page changed since the edit was written never stops the publish.
    links = site / 'insights' / slug / 'links.json'
    if links.exists():
        for page, pairs in json.loads(links.read_text(encoding='utf-8')).items():
            if not (site / page).is_file():
                print(f'{slug}: links.json names {page}, which is not on the site')
                continue
            text = (site / page).read_bytes().decode('utf-8')
            newline = '\r\n' if '\r\n' in text else '\n'  # as edit() does: match on LF, keep the file's own line endings
            text = text.replace('\r\n', '\n')
            for old, new in pairs:
                if text.count(old) == 1:
                    text = text.replace(old, new)
                else:
                    print(f'{slug}: skipped an edit to {page}: {old[:60]!r}')
            (site / page).write_bytes(text.replace('\n', newline).encode('utf-8'))
        links.unlink()
    def card(level):
        return (f'  <article class="glass project rise" aria-labelledby="a-{slug}">\n'
                f'   <div class="project-top"><span class="area-icon" aria-hidden="true">{ICON}</span><span class="badge">{badge}</span></div>\n'
                f'   <h{level} id="a-{slug}">{title}</h{level}>\n'
                f'   <p>{summary}</p>\n'
                f'   <a class="btn btn-glass" href="/insights/{slug}/">Read the article</a>\n'
                f'  </article>\n')
    # The articles page lists every article, newest first; the home page keeps only the newest three.
    edit(site / 'insights' / 'index.html', r'(<div class="grid projects">\n)', lambda m: m.group(1) + card(2))
    edit(site / 'index.html', r'(<section class="stage section" id="articles".*?<div class="grid projects">\n)(.*?)( </div>\n)',
         lambda m: m.group(1) + ''.join(([card(3)] + re.findall(r'  <article .*?</article>\n', m.group(2), re.S))[:3]) + m.group(3))
    edit(site / 'index.html', r'("dateModified": ")[^"]*', lambda m: m.group(1) + date + 'T09:00:00+00:00')
    for page in ('', 'insights/'):
        edit(site / 'sitemap.xml', r'(<loc>https://www\.caithomas\.com/%s</loc>\s*<lastmod>)[^<]*' % page, lambda m: m.group(1) + date)
    edit(site / 'sitemap.xml', r'</urlset>', lambda m: f'  <url>\n    <loc>{url}</loc>\n    <lastmod>{date}</lastmod>\n'
         '    <changefreq>yearly</changefreq>\n    <priority>0.7</priority>\n  </url>\n</urlset>')
    edit(site / 'llms.txt', r'(## Articles.*?)(\n\n## )',
         lambda m: f'{m.group(1)}\n- [{html.unescape(title)}]({url}): {html.unescape(summary)}{m.group(2)}')
    print(f'Published {slug} ({date})')

if not due:
    print('Nothing due')
