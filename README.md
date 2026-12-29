# caithomas.com

Cai Thomas's personal site, https://www.caithomas.com/. One static page (`index.html`, `style.css`,
`script.js`, `images/`) plus articles in `insights/`, hosted on GitHub Pages from the `main` branch of this repo. It replaced the
previous host in October 2026. GitHub Pages publishes every file in the repo, so keep nothing here
that should not be public: old pages and unused images live in git history only.

## Changing the site

Edit the files and push to `main`. GitHub Pages republishes within a minute or two.

The design dates from 18 December 2026: clear glass windows over a night scene (stars, moon, hills
and mist drawn in code, no images), a floating dock for navigation (along the bottom on phones, down
the left on desktop), Geist and Geist Mono type and one orange accent. Dark only. It was agreed from a
private mockup, https://claude.ai/artifact/JkVTFg8UHoK7idtMwUPaZg, and its copy from the Claude Doc
https://claude.ai/artifact/7Y7SykiU42tv6FDyxynrQU. The 23 October 2026 design is in git history.

- `index.html` is the whole page. The `<head>` repeats facts from the page for search engines, AI
  assistants and social previews: Open Graph and X tags, and a JSON-LD block (`ProfilePage`,
  `WebSite`, `ImageObject` and a `Person` with the job, employer, Bath, the
  LinkedIn and Instagram profiles, every role in the career timeline as an `EmployeeRole`, and the
  two volunteer roles as `OrganizationRole`s). When the page text changes a role, a date or a
  contact detail, change it there too, and update `dateModified`. Dates in the JSON-LD must be full
  ISO 8601 date-times with a time zone (`2026-10-23T10:04:10+01:00`), not plain dates: Google's
  Search Console flags a plain date in `dateCreated` or `dateModified` as invalid.
- Colours and sizes are tokens at the top of `style.css`. The accent is #FF6A2B, with `--accent-ink`
  (#FFA273) for small orange text. axe reported no WCAG 2.2 AA violations on any of the three pages
  on 18 December 2026; check contrast again if a colour changes.
- The FAQ answers in the JSON-LD (`FAQPage`) repeat the visible FAQ word for word. Change both together.
- `style.css` holds all the styling, including the privacy and 404 pages (they link `/style.css`
  and carry a lighter scene: stars, moon and glow). Windows rise into place with CSS scroll-driven
  animation only, so the page is complete without scripts; `prefers-reduced-motion` turns all motion off.
- `script.js` is loaded with `defer`, so nothing blocks rendering. It draws the stars, adds the
  mouse parallax and window glare, and runs the cookie notice, Google Tag Manager and its click
  events, and the email link. Only the home page has the cookie notice; once a visitor has accepted
  there, every page loads Tag Manager.
- **Consent.** Google Tag Manager is not in the HTML. `script.js` loads it only after the visitor
  presses "Accept all" (or on later visits once they have), with Google Consent Mode defaults set
  to denied before that. "Reject all" stores the refusal, deletes the trackers' first-party
  cookies and reloads the page if they were already running. "Cookie settings" in the footer
  reopens the notice. Click events reach the dataLayer only after consent. The notice is a glass panel
  above the dock on phones and at the bottom right on desktop and links to `privacy.html`, the privacy and cookies page.
- `privacy.html` describes exactly what the site loads. If a tag is added to or removed from Tag
  Manager, or a retention setting changes, change that page and the cookie notice's wording too.
- The Google and Bing verification tags are in the page's `<head>`, not in Tag Manager, so they
  work for verification crawlers whatever the cookie choice.
- **Email.** The address is not in the page source. The contact link carries it reversed in two
  data attributes and `script.js` builds the `mailto:` link; with scripts off it reads
  "mail [at] caithomas.com". It is deliberately left out of the structured data.
- `images/social-share-2026-12.jpg` (1200×630) is the picture shown when the site is shared on LinkedIn,
  WhatsApp, Facebook or X. After changing it, re-scrape the page in LinkedIn's Post Inspector and
  Facebook's Sharing Debugger so they stop showing the old one.
- The headshot is served as `images/cai-thomas-headshot-480.webp` (480 px, shown at up to 240 px).
  The 800 px `cai-thomas-headshot.jpg` is for the structured data and the sitemap. Replace both together.
- Analytics is Google Tag Manager container `GTM-KKZ54J` (account "Cai Thomas Online Marketing").
  Since version 14 (23 October 2026) it holds three tags: GA4 (G-VH8NCC8951), the Meta Pixel and
  Microsoft Clarity. Version 14 removed Google Optimize's anti-flicker snippet (it hid the whole
  page for four seconds waiting for Optimize, which Google shut down in 2023), a dead GoDaddy Site
  Apps script and four verification tags (now in the page's `<head>`). Version 13 has them all if
  anything needs restoring. `html.async-hide { opacity: 1 !important; }` stays at the end of
  `style.css` as a guard in case an anti-flicker snippet is ever added again.

## SEO and AI search

- The main headline (H1) starts with "Cai Thomas" so search engines and AI tools know whose page it is.
- Structured data: the home page's JSON-LD (`ProfilePage` with `dateCreated` 2026-02-18, the date the
  current site first went live, plus `WebSite`, `ImageObject` and `Person`); the privacy page has
  `WebPage` and `BreadcrumbList`. Links to Cai's own LinkedIn and Instagram carry `rel="me"`.
- `robots` meta allows large image previews and full-length snippets.
- The FAQ section ("Questions, answered", added 23 October 2026) has matching `FAQPage` structured
  data. Its answers use only facts from the page and repeat the name instead of pronouns, so AI
  answer engines can quote them on their own. Keep the visible answers and the JSON-LD identical.
- `llms.txt` is a plain summary for AI tools, linked from the `<head>`. It repeats facts from the
  page, so update it when roles, results or clients change. It deliberately leaves out the email.
- IndexNow: `.github/workflows/indexnow.yml` runs after every GitHub Pages build and tells IndexNow
  (Bing, which feeds Copilot, plus Naver, Seznam, Yandex and Yep; Google does not take part) that every page in the live
  `sitemap.xml`, plus `llms.txt`, changed. The key file at the site root proves ownership; keep it.
- `sitemap.xml` lists every page; add new pages to it and update `lastmod` when content changes.
- Articles (since 22 December 2026) live in `insights/<slug>/index.html`, each with `Article`, `FAQPage`,
  `BreadcrumbList` and `Person` JSON-LD. Each article also carries a visible breadcrumb, short jump links
  to its sections (every section `h2` has an `id`; the checks fail if a jump link has nowhere to land),
  a reading time (also `timeRequired` in the JSON-LD) and a Share on LinkedIn / Back to top row. To add one: copy an existing article, change the text and the
  JSON-LD together (the Checks workflow fails if the FAQ structured data and the page differ), then add it
  to `sitemap.xml` (IndexNow reads it), the Articles section of `index.html`, `llms.txt` and the other
  articles' "Read next" lists. Results follow Cai's rules: percentages only, no client names.
- What every article carries (since 29 December 2026), so a new one should too:
  - One diagram after the short answer, in two shapes in the article's own folder: `<name>.png`
    (1600 × 900, also the article's `og:image` and the Article `image`) and `<name>-tall.png`
    (900 × 1500, served to phones through `<picture>`). Give it real `alt` text and a caption.
    `.github/diagrams.py` draws them (HTML rendered by the installed Chrome; needs Pillow): add the
    article to its list, run `python .github/diagrams.py <out folder> <slug>`, and copy the two
    PNGs into the article's folder.
  - Links in the text to the related articles, not only in "Read next".
  - Each source linked where the claim is made, and listed again under Sources and in the JSON-LD
    `citation`. Use a figure only after reading it on the source's own page.
  - A table where the text compares things (the existing `table-wrap` markup).
  - The dates in `<time datetime>`. After a real change to a live article add
    `· Updated <time datetime="…">…</time>` to the byline and set `article:modified_time`,
    `dateModified` and the page's `lastmod` in `sitemap.xml` to the same day.
  - `wordCount` is every visible word inside `<article>`; the reading time is that divided by 220.
  - Family history articles never name a family member, but the authors of a cited study are named
    (Cai, 29 December 2026).
- Scheduled articles (since 22 December 2026): put the finished page on the `drafts` branch as
  `insights/<slug>/index.html`, with the day it should go live in its `article:published_time`. The
  Publish due articles workflow (`.github/workflows/publish.yml`, about 09:07 UTC each day; change the
  hour to 8 during British Summer Time) runs `.github/publish_due.py`, which copies in every article
  that is due and adds it to the articles page (`insights/index.html`, every article, newest first),
  the home page's Articles section (which keeps only the newest three), `sitemap.xml` and `llms.txt`. The home page card and the `llms.txt` line are the article's own `og:title`,
  `article:section` and `og:description`. It then runs the checks, pushes, waits for the page to be
  live and starts IndexNow. To hold an article, change its date or remove it from `drafts`; to edit
  one before it goes out, edit it on `drafts`. The `drafts` branch is public on GitHub, but GitHub
  Pages serves only `main`. Family history articles never name a person or give an address.
  Once an article is live, the copy on `main` is the one to edit. A live page must not link to an
  article that is still queued, so a queued folder can carry `links.json`
  (`{"insights/<older slug>/index.html": [["old text", "new text"], …]}`): on the day, the script
  makes those edits to the older articles, skips any that no longer match exactly once, and leaves
  `links.json` out of the live site. Each list also carries that page's new `wordCount`.
- Google Search Console: domain property `sc-domain:caithomas.com`. Bing Webmaster Tools: verified
  by the `msvalidate.01` meta tag.

## Checks before pushing

- `python .github/check_site.py`, which the Checks workflow also runs on every push: no page
  loads a tracker itself (only `script.js`, after consent), structured data is valid JSON, and every
  FAQ question and answer in the structured data is on the page word for word.
- Structured data: POST the page to https://validator.schema.org/validate (`html=` form field).
  It reported 0 errors and 0 warnings on 22 October 2026.
- HTML: https://validator.w3.org/nu/?out=json with the page as the request body.
- Layout: look at the page at 360, 375, 768, 1024 and 1366 px wide; there should be no horizontal
  scrolling and nothing hidden when scripts are off.
- Consent: on a first visit nothing from googletagmanager.com, google-analytics.com,
  facebook.net or clarity.ms may load before "Accept all" is pressed, and nothing after "Reject
  all".

## Hosting and DNS

- GitHub Pages, custom domain `www.caithomas.com` (the `CNAME` file), HTTPS enforced.
  `caithomas.com` redirects to `www`.
- `.nojekyll` tells GitHub Pages to publish the files as they are.
- The certificate is GitHub's (Let's Encrypt), first issued 22 October 2026 for both names and
  renewed by GitHub. It was only issued after the custom domain was cleared and set again once DNS
  pointed at GitHub; do the same if the certificate ever gets stuck.
- The domain's DNS is in Cloudflare (Cai's own account), reached
  through the Cloudflare dashboard. The web records are DNS-only (grey cloud) so that GitHub can
  issue the certificate. Mail records (Google Workspace MX, SPF, the `mail` CNAME) are untouched.

| Host | Type  | Value | Proxy |
|------|-------|-------|-------|
| @    | A     | 185.199.108.153 | DNS only |
| @    | A     | 185.199.109.153 | DNS only |
| @    | A     | 185.199.110.153 | DNS only |
| @    | A     | 185.199.111.153 | DNS only |
| www  | CNAME | caithomas44.github.io | DNS only |

## Before the move, and rollback

Until 22 October 2026 www.caithomas.com was a Workers custom domain on the Cloudflare Worker
`proud-flower-8fd3` (static assets, deployed 20 February 2026), in the same Cloudflare account. The
bare domain had no record at all. The Worker was detached from www, not deleted, and is still
reachable on its workers.dev address. To roll back: delete the `www` CNAME and the four `@` A
records in Cloudflare, then add `www.caithomas.com` back as a custom domain on that Worker
(Workers & Pages → proud-flower-8fd3 → Settings → Domains & Routes).

Removed from Cloudflare on 23 October 2026 (Cai's decision), recorded here so they can be recreated:

- DNS: `A *.caithomas.com → 192.0.2.1`, proxied. The address is a placeholder, so every
  subdomain without its own record showed a Cloudflare error page. Without it, unknown
  subdomains don't resolve. `tracking.caithomas.com` is a CNAME to `smtp.caithomas.com`, which
  has no record of its own; it only resolved through the wildcard, to that error page.
- Redirect rules (Rules → Redirect Rules), both 301 without the query string:
  - "Redirect from root to WWW [Template]": when `http.request.full_uri wildcard r"https://caithomas.com/*"`,
    go to `wildcard_replace(http.request.full_uri, r"https://caithomas.com/*", r"https://www.caithomas.com/${1}")`.
  - "Redirect from HTTP to HTTPS [Template]": when `http.request.full_uri wildcard r"http://*"`,
    go to `wildcard_replace(http.request.full_uri, r"http://*", r"https://${1}")`.
  Neither could fire once the web records became DNS only; GitHub Pages now does both redirects.

Email records changed on 23 October 2026 (Cai no longer uses SendGrid; his decision):

- SPF was `v=spf1 include:_spf.google.com include:sendgrid.net ~all`; it is now
  `v=spf1 include:_spf.google.com ~all`. The SendGrid include let mail from any SendGrid customer
  pass SPF as caithomas.com.
- Removed CNAMEs: `sendgrid` → `u1869093.wl.sendgrid.net`, `s1._domainkey` →
  `s1.domainkey.u1869093.wl.sendgrid.net`, `s2._domainkey` → `s2.domainkey.u1869093.wl.sendgrid.net`
  (SendGrid no longer published a key there), and `tracking` → `smtp.caithomas.com` (no such name).
- Added DMARC: `_dmarc` TXT `v=DMARC1; p=quarantine; rua=mailto:<id>@dmarc-reports.cloudflare.net`.
  Mail that fails both SPF and DKIM alignment goes to spam. The daily aggregate reports go to
  Cloudflare's DMARC Management (Email → DMARC Management in the dashboard), not to an inbox. Anything new that sends as @caithomas.com (a newsletter tool, a CRM) must
  be added to SPF or set up with DKIM first, or its mail will land in spam.

Mail and DNS hardening, 23 October 2026 (Cai's choices):

- MTA-STS: `mta-sts` CNAME → `caithomas44.github.io` serves the policy from the repo
  `caithomas44/caithomas-mta-sts`, and `_mta-sts` TXT `v=STSv1; id=20261023` announces it. The
  policy is in testing mode; that repo's README says how to move to enforcement.
- TLS reporting: `_smtp._tls` TXT `v=TLSRPTv1; rua=mailto:<Cai's address>`. Expect a few
  JSON reports a day.
- CAA on `caithomas.com`: `0 issue "letsencrypt.org"` (GitHub Pages) and
  `0 iodef "mailto:<Cai's address>"`. Cloudflare adds its own certificate authorities to the
  answers automatically while Universal SSL is on.
- Removed `start` CNAME → `ghs.googlehosted.com` (Google's discontinued start page, a 404) and
  two `_acme-challenge` TXT records left over from an old certificate check.

Not done (Cai's decisions): the domain is registered at GoDaddy and expires on 10 December 2026;
Cai is handling the renewal. DNSSEC is off. Google's DKIM key is 1024-bit.

Left as they were: the Google Workspace shortcuts (`calendar`, `docs`, `mail`, `sites`), the MX
records, Google's DKIM key (`google._domainkey`) and the Google verification TXT.

## Other files

- `privacy.html` is the privacy and cookies page.
- `404.html` is shown for any address that does not exist.
- `robots.txt`, `sitemap.xml` and `site.webmanifest` are what they say.
- `favicon.ico` sits at the root because browsers ask for it there; the other icons are in `images/`.
