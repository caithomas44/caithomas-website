"""Draws one original diagram per article as HTML, then renders each twice with headless Chrome:
wide (1600x900, desktop and share previews) and tall (900x1500, phones). Output: <out>/<slug>/<name>.png and <name>-tall.png.
Usage: python diagrams.py <out folder> [slug ...]"""
import pathlib, subprocess, sys
from PIL import Image

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
CSS = '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:100vw;height:100vh;overflow:hidden}
body{background:#0A0C17;color:#fff;font:500 36px/1.25 Geist,system-ui,sans-serif;padding:54px 64px 44px;display:flex;flex-direction:column;gap:30px}
h1{margin-top:14px;font-size:66px;font-weight:600;letter-spacing:-.03em;line-height:1.08}
h1 em{font-style:normal;color:#FFA273}
.kicker,.foot,.lab,.mono{font-family:"Geist Mono",ui-monospace,monospace;font-weight:500}
.kicker{font-size:26px;letter-spacing:.1em;text-transform:uppercase;color:rgba(255,255,255,.66)}
.main{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;gap:22px}
.row{display:flex;align-items:stretch;gap:18px}
.stack{flex:1;display:flex;flex-direction:column;gap:18px}
.box{flex:1;border-radius:26px;padding:26px 28px;background:rgba(255,255,255,.07);box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.15)}
.box b{display:block;font-size:40px;font-weight:600;letter-spacing:-.01em;margin-bottom:8px}
.box span{display:block;font-size:32px;color:rgba(255,255,255,.8)}
.hot{background:rgba(255,106,43,.17);box-shadow:inset 0 0 0 2px #FF6A2B}
.dim{background:transparent;box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.28);border-style:dashed}
.sm{flex:.5}
.arrow{flex:none;align-self:center;font-size:50px;line-height:1;color:#FFA273}
.n{display:grid;place-items:center;width:60px;height:60px;border-radius:50%;margin-bottom:16px;background:#FF6A2B;color:#0A0C17;font-size:33px;font-weight:700}
.lab{font-size:25px;letter-spacing:.09em;text-transform:uppercase;color:rgba(255,255,255,.66)}
.note{font-size:35px;color:rgba(255,255,255,.86)}
.note b{color:#FFA273;font-weight:600}
.segs{display:flex;flex-wrap:wrap;gap:14px}
.seg{flex:1 1 auto;text-align:center}
.seg .mono{display:block;padding:18px 16px;border-radius:18px;font-size:33px;white-space:nowrap;background:rgba(255,255,255,.08);box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.16)}
.seg.hot .mono{background:rgba(255,106,43,.17);box-shadow:inset 0 0 0 2px #FF6A2B}
.seg.hot{background:none;box-shadow:none}
.seg .lab{display:block;margin-top:12px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.foot{display:flex;justify-content:space-between;font-size:23px;letter-spacing:.06em;color:rgba(255,255,255,.5)}
@media (max-aspect-ratio:1/1){
 body{padding:52px 46px 40px;font-size:37px;gap:30px}
 h1{font-size:66px}
 .kicker{font-size:25px}.lab{font-size:24px}.foot{font-size:23px}
 .row{flex-direction:column;gap:16px}.stack{gap:16px}
 .arrow{transform:rotate(90deg);font-size:34px;margin:-4px 0}
 .box{padding:24px 28px}.box b{font-size:41px}.box span{font-size:34px}
 .n{float:left;margin:0 18px 0 0;width:54px;height:54px;font-size:30px}
 .note{font-size:36px}
 .seg{flex:1 1 40%}.seg .mono{font-size:33px}
 .grid{grid-template-columns:1fr 1fr;gap:16px}
 .wide-only{display:none}
}
@media (min-aspect-ratio:1/1){.tall-only{display:none}}
'''


def box(title, text='', cls='', n=None):
    return (f'<div class="box {cls}">' + (f'<div class="n">{n}</div>' if n else '') + f'<b>{title}</b>'
            + (f'<span>{text}</span>' if text else '') + '</div>')


def seg(value, label, cls=''):
    return f'<div class="seg {cls}"><span class="mono">{value}</span><span class="lab">{label}</span></div>'


ARROW = '<div class="arrow">&rarr;</div>'
D = {}  # slug -> (file name, kicker, title, main html, alt text, caption)

D['why-ad-platforms-under-count-sales'] = (
    'server-side-tracking-diagram', 'Tracking', 'Where your sales <em>go missing</em>',
    '<p class="lab">Browser only</p><div class="row">' + box('A sale', cls='sm wide-only') + '<div class="arrow wide-only">&rarr;</div>'
    + box('Browser tag', 'Stopped by ad blockers, Safari limits, iPhone prompts, declined cookies', 'dim') + ARROW
    + box('Meta and Google', 'see only some of the sales') + '</div>'
    '<p class="lab">Browser and server</p><div class="row">' + box('A sale', cls='sm wide-only') + '<div class="arrow wide-only">&rarr;</div>'
    + box('Tag + server event', 'The same event ID on both, sent with consent', 'hot') + ARROW
    + box('Meta and Google', 'count each sale once') + '</div>',
    'Diagram of two routes from a sale to Meta and Google. With browser tracking only, ad blockers, Safari limits, iPhone tracking prompts '
    'and declined cookies stop some sales arriving. With a browser tag plus a server event that share one event ID, sent with consent, the platforms count each sale once.',
    'Browser-only tracking loses sales on the way. A server event with the same event ID fills the gap.')

D['consent-first-analytics-ga4-meta-pixel-clarity'] = (
    'consent-first-loading-diagram', 'Consent', 'Nothing loads <em>until Accept</em>',
    '<div class="row">' + box('Visitor arrives', 'Consent set to denied. No Tag Manager in the page.') + ARROW
    + box('The notice', 'Accept all or Reject all. The choice stays in the browser.') + ARROW
    + '<div class="stack">' + box('Accept', 'Tag Manager loads: GA4, Meta Pixel, Clarity', 'hot')
    + box('Reject', 'Nothing loads. Tracker cookies are cleared.', 'dim') + '</div></div>',
    'Flow diagram of consent-first loading. A visitor arrives with consent set to denied and no Tag Manager in the page. The notice offers Accept all or Reject all. '
    'On Accept, Tag Manager loads with GA4, the Meta Pixel and Clarity. On Reject, nothing loads and tracker cookies are cleared.',
    'Tag Manager, and the three tags inside it, load only after a visitor presses Accept.')

D['campaign-naming-conventions-meta-google-linkedin'] = (
    'campaign-naming-convention-diagram', 'Paid media', 'One name, <em>the same fields</em> in the same order',
    '<div class="segs">' + seg('BRAND', 'Brand') + seg('META', 'Platform') + seg('WINTER SALE', 'Activity') + seg('SALES', 'Objective')
    + seg('PROSPECTING', 'Audience', 'hot') + seg('UK', 'Location') + seg('DEC 2026', 'Month set') + '</div>'
    '<p class="note">Joined by a spaced hyphen, in capitals. Filter on <b>PROSPECTING</b> and the same campaigns appear on Meta, Google and LinkedIn.</p>',
    'Diagram of a campaign name split into its seven fields in order: BRAND (brand), META (platform), WINTER SALE (activity), SALES (objective), '
    'PROSPECTING (audience), UK (location) and DEC 2026 (month set). The fields are joined by a spaced hyphen, in capitals.',
    'Every campaign name is built from the same fields in the same order, on every platform.')

D['weekly-paid-media-optimisation-check'] = (
    'weekly-paid-media-check-diagram', 'Paid media', 'The weekly check, <em>in this order</em>',
    '<div class="row">' + box('Trust the numbers', 'Is tracking recording, once, with real values?', n=1) + box('Budget', 'On pace? Money in the right place?', n=2)
    + box('Results', 'Each campaign against its target', n=3) + box('Inside', 'Search terms, products, audiences, ads', n=4)
    + box('Decisions', 'One line each: approve, deny or park', 'hot', n=5) + '</div>',
    'Diagram of the five steps of a weekly paid media check, in order: 1, trust the numbers; 2, budget; 3, results against target; '
    '4, inside each campaign (search terms, products, audiences, ads); 5, a list of decisions to approve, deny or park.',
    'Each step depends on the one before, so the order never changes.')

D['meta-catalogue-ads-fix-tracking-and-catalogue-first'] = (
    'meta-catalogue-ads-order-diagram', 'Ecommerce ads', 'Catalogue ads: <em>fix these first</em>, then test creative',
    '<div class="row">' + box('Tracking', 'The same product IDs in the feed, the pixel and the server. One event ID. Value and currency.', n=1) + ARROW
    + box('Catalogue', 'Match rate above 90%. Products approved and in stock. Every set counted.', n=2) + ARROW
    + box('Creative', 'Now a test measures the creative, not the tracking.', 'hot', n=3) + '</div>',
    'Diagram of the order of work for Meta catalogue ads. First tracking: the same product IDs in the feed, the pixel and the server events, one event ID, value and currency. '
    'Second the catalogue: match rate above 90%, products approved and in stock, every product set counted. Third creative, tested on clean data.',
    'Creative tests only mean something once tracking and the catalogue are clean.')

D['product-feed-fixes-shopping-performance-max'] = (
    'product-title-anatomy-diagram', 'Shopping', 'In Shopping, <em>the title is the ad</em>',
    '<div class="segs">' + seg('Acme', 'Brand') + seg('Men&rsquo;s Waterproof Hiking Jacket', 'Product type', 'hot') + seg('Navy, Large', 'Details') + '</div>'
    '<p class="note">Google allows <b>150 characters</b> and often shows about the first <b>70</b>, so the start does the work.</p>'
    '<div class="segs">' + seg('margin', 'custom_label_0') + seg('bestseller', 'custom_label_1') + seg('season', 'custom_label_2') + seg('price band', 'custom_label_3') + '</div>',
    'Diagram of a product title split into brand (Acme), product type (Men\'s Waterproof Hiking Jacket) and details (Navy, Large). '
    'Google allows 150 characters and often shows about the first 70. Below, four custom labels group products by margin, bestseller, season and price band.',
    'Lead the title with what people search, and use custom labels to group products by what drives profit.')

D['ai-ad-copy-at-scale'] = (
    'ai-ad-copy-process-diagram', 'AI in paid media', 'AI ad copy: <em>rules in, checks out</em>',
    '<div class="row">' + box('Brand rules', 'Voice, approved claims, words to avoid') + box('Results data', 'What worked, where and for whom') + '</div>'
    '<div class="row">' + box('AI writes', 'To each platform&rsquo;s limits', n=1) + ARROW + box('Automatic checks', 'Length, claims, banned words, repeats', n=2) + ARROW
    + box('A person signs off', 'Before anything reaches an ad account', 'hot', n=3) + '</div>',
    'Diagram of the AI ad copy process. Two inputs, brand rules and results data, feed three steps: the AI writes to each platform\'s limits, '
    'automatic checks test length, claims, banned words and repeats, and a person signs off before anything reaches an ad account.',
    'Brand rules and results data go in; every line is checked automatically, then signed off by a person.')

D['make-your-site-readable-by-ai-answer-engines'] = (
    'ai-readable-page-diagram', 'SEO and AI search', 'What a machine needs <em>to quote your page</em>',
    '<div class="row">' + box('Text in the HTML', 'Complete with scripts off', n=1) + box('Allowed in', 'Crawlers and snippets not blocked', n=2)
    + box('Structured data', 'Who and what, word for word with the page', n=3) + box('Change signals', 'Sitemap, Search Console, IndexNow', n=4) + '</div>'
    '<p class="note">There is <b>no special AI markup</b>. Answer engines start from pages they can fetch, read and trust.</p>',
    'Diagram of four things a page needs before a search engine or AI answer engine can quote it: text in the HTML, complete with scripts off; '
    'crawlers and snippets allowed; structured data that matches the page word for word; and change signals through the sitemap, Search Console and IndexNow.',
    'The basics that let search engines and AI answer engines fetch, read and quote a page.')

D['ai-agents-family-tree-research'] = (
    'ai-agent-proof-rule-diagram', 'Family history', 'The rule every agent <em>works to</em>',
    '<div class="row">' + box('Find the record', 'One made at the time', n=1) + box('Quote the proof', 'The person, plus a date, place or relative', n=2)
    + box('Log the change', 'With the text it replaced', n=3) + box('Save, read back', 'Reload and compare every fact', 'hot', n=4) + '</div>'
    '<p class="note">Can&rsquo;t tell which namesake? It is marked <b>uncertain</b>. A person decides what is removed.</p>',
    'Diagram of the four steps an AI agent follows before changing a family tree: find a record made at the time, quote the words that prove the fact, '
    'log the change with the text it replaced, then save, reload and read every fact back. Doubtful matches are marked uncertain and a person decides removals.',
    'Four steps before any change, and a person decides what is removed.')

D['why-i-removed-350-people-from-my-family-tree'] = (
    'detach-not-delete-diagram', 'Family history', 'Unproven? <em>Detach, don&rsquo;t delete</em>',
    '<div class="row">' + box('Warning sign', 'Impossible dates, no sources, a copied branch') + ARROW
    + box('Check the records', 'Baptism, census, register entry') + ARROW
    + '<div class="stack">' + box('Proven', 'Stays in the tree', 'dim') + box('Not proven', 'Detached and listed with the evidence. I decide.', 'hot') + '</div></div>',
    'Flow diagram for a suspect person in a family tree. A warning sign, such as impossible dates, no sources or a copied branch, leads to a check of the records. '
    'If proven, the person stays. If not proven, the person is detached and listed with the evidence, and the tree owner decides.',
    'Detaching can be undone; deleting cannot.')

D['which-genealogy-records-prove-what'] = (
    'what-records-prove-diagram', 'Family history', 'What each record <em>actually proves</em>',
    '<div class="grid">' + box('Census', 'A household on one night, and a rough age') + box('Parish register', 'A baptism, marriage or burial, not a birth date')
    + box('Civil registration', 'The event, and the quarter it was registered') + box('1939 Register', 'An exact date of birth, address and occupation')
    + box('Probate', 'A death, the executors and the estate') + box('Together', 'Several independent records that agree prove a person', 'hot') + '</div>',
    'Diagram of what five record types prove. A census: a household on one night and a rough age. A parish register: a baptism, marriage or burial, not a birth date. '
    'Civil registration: the event and the quarter it was registered. The 1939 Register: an exact date of birth, address and occupation. '
    'Probate: a death, the executors and the estate. Together, several independent records that agree prove a person.',
    'Each record is strong on what its writer knew. Proof comes from several that agree.')

D['same-name-different-person-genealogy'] = (
    'same-name-different-person-diagram', 'Family history', 'Same name. <em>Same person?</em>',
    '<p class="lab">Two records, compared</p><div class="row">' + box('Name', 'The same', 'dim') + box('Parish', 'The same', 'dim')
    + box('Parents', 'Different', 'hot') + box('Occupation', 'Different', 'hot') + '</div>'
    '<p class="note"><b>Two people, not one.</b> Compare parents, spouse, place, occupation and age. A name alone proves almost nothing.</p>',
    'Diagram comparing two records. The name and the parish are the same, but the parents and the occupation differ, so the records are two people, not one. '
    'Compare parents, spouse, place, occupation and age, not only the name.',
    'A shared name and parish are not enough. Parents and occupation separate these two.')


def page(kicker, title, main):
    return ('<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
            'family=Geist:wght@400..700&family=Geist+Mono:wght@500&display=swap"><style>' + CSS + '</style></head><body>'
            f'<div><p class="kicker">{kicker}</p><h1>{title}</h1></div><div class="main">{main}</div>'
            '<p class="foot"><span>caithomas.com</span><span>Cai Thomas</span></p></body></html>')


if __name__ == '__main__':
    out = pathlib.Path(sys.argv[1]).resolve()
    for slug in sys.argv[2:] or D:
        name, kicker, title, main, alt, caption = D[slug]
        folder = out / slug; folder.mkdir(parents=True, exist_ok=True)
        src = folder / '_diagram.html'; src.write_text(page(kicker, title, main), encoding='utf-8')
        for suffix, (w, h) in (('', (1600, 900)), ('-tall', (900, 1500))):
            png = folder / f'{name}{suffix}.png'
            subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1', f'--window-size={w},{h}',
                            '--virtual-time-budget=6000', f'--screenshot={png}', src.as_uri()], check=True, capture_output=True, timeout=90)
            im = Image.open(png); assert im.size == (w, h), (png, im.size)
            im.convert('RGB').quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(png, optimize=True)
            print(f'{slug[:40]:40} {png.name:48} {png.stat().st_size // 1024} KB')
        src.unlink()
