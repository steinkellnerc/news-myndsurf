# Paddock Wire

A compact Formula 1 news page. Serve this folder with a static web server and open `index.html`. The page loads `data/news.json` when it contains a refreshed edition; otherwise it shows the bundled sample stories.

The layout is a bright, newspaper-style single edition: today's headlines only, no archive or reading history. Each headline expands in place to show a short summary, key points and a link to the source. The page is plain HTML/CSS with no external dependencies.

## Set up the daily refresh later

The scheduled workflow is already in `.github/workflows/update-news.yml`. When you are ready to enable it:

1. Push the repository to GitHub and enable Actions for the repository.
2. Run **Update F1 news** once from the Actions tab to create the first live edition.
3. Confirm the workflow can write repository contents. The workflow commits refreshed `data/news.json` each day at 05:15 UTC.
4. If you publish with GitHub Pages, make sure the published site includes `data/news.json`.

The updater reads BBC Sport's public Formula 1 RSS feed. Generated stories link back to BBC Sport. The workflow can also be started manually at any time.
