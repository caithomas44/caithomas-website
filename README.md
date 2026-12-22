# Article queue for www.caithomas.com

This branch is the queue of finished articles waiting to be published. GitHub Pages serves only `main`, so
nothing here is on the website, but the branch is public on GitHub.

- Each article is `insights/<slug>/index.html`, complete and ready to go live as it is.
- It goes live on the date in its own `article:published_time`, at about 9am UK time, through the
  Publish due articles workflow on `main` (`.github/workflows/publish.yml`, `.github/publish_due.py`).
- The home page card and the `llms.txt` line come from the article's `og:title`, `article:section` and
  `og:description`.
- To edit an article before it goes out, edit it here and push. Keep the FAQ structured data and the
  visible FAQ word for word the same, and update `wordCount` if the length changes.
- To hold an article, change its date or delete its folder here.
- Family history articles never name a person, give an address or link to the tree.
