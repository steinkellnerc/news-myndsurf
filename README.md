# Myndsurf News

A compact daily news page covering business, tech, motorsport and sport. Serve this folder with a static web server and open `index.html`. The page loads `data/news.json` when it contains a refreshed edition; otherwise it shows the bundled sample stories.

The layout is a bright, newspaper-style single edition: today's headlines only, no archive or reading history. Each headline expands in place to show a short summary and a link to the full story. The page is plain HTML/CSS; its only external script is the Cloudflare Web Analytics beacon (see below).

## Analytics

Page views are measured with Cloudflare Web Analytics (cookieless). The beacon snippet sits just before `</body>` in `index.html`, and the site token in `data-cf-beacon` is a public site token, not a secret. To disable analytics, remove the snippet between the `Cloudflare Web Analytics` comments.

## Discoverability

The site is published at `https://news.myndsurf.com/` and should be served from the domain root so the following resolve:

- `robots.txt` allows all crawlers and points to the sitemap.
- `sitemap.xml` lists the page with a daily change frequency.
- `index.html` has a canonical URL, Open Graph/Twitter preview tags, an inline favicon and schema.org `WebSite` data.

After deploying, submit `https://news.myndsurf.com/sitemap.xml` in Google Search Console and Bing Webmaster Tools (both free). If the domain changes, update the URLs in all three files.

## Daily refresh

The scheduled workflow is in `.github/workflows/update-news.yml`. It runs `scripts/update_news.py` each day at 05:15 UTC and commits the refreshed `data/news.json`.

1. Push the repository to GitHub and enable Actions for the repository.
2. Run the update workflow once from the Actions tab to create the first live edition.
3. Confirm the workflow can write repository contents.
4. If you publish with GitHub Pages, make sure the published site includes `data/news.json`.

The updater reads a list of public RSS/Atom feeds, defined in `FEEDS` at the top of `scripts/update_news.py`, from several publishers. It covers four categories:

- Business
- Tech
- Motorsport
- Sport

What the updater does with those feeds:

- **Broken feeds:** A feed that fails is skipped with a warning. The previous edition is only kept if every feed fails.
- **Selection:** Stories are de-duplicated, capped at 8 per category and sorted newest first.
- **Links:** Each story links to the original article.

To add or remove a feed, edit the `FEEDS` list.
