# Octagon Archive — UFC Fight Library

A responsive web app for searching UFC fighters, viewing UFCStats fight histories, filtering bouts, and opening official fight-stat pages. It does **not** host, copy, rip, or bypass access controls for fight video.

## Features
- Search the UFCStats fighter directory by name.
- Fighter profile with UFCStats record and available profile metadata.
- Chronological fight history and per-bout statistics.
- Filters for wins, losses, KO/TKO, submissions, and title bouts.
- Individual fight detail view with the original UFCStats source.
- Official video destinations: UFC Fight Pass and (where available in the user's region) Paramount+.
- Responsive layout for phones, tablets, and desktop.

## Run locally
Requires Python 3.10+.

```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate

pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Deploy
This project includes `render.yaml` for Render:
1. Create a GitHub repository and upload these project files.
2. In Render, choose **New → Blueprint** and connect the repository.
3. Render reads `render.yaml` and deploys the Flask app.
4. Open the generated `onrender.com` URL.

You can also deploy to any Python host that supports Flask/Gunicorn.

## Data and video rights
- Fight metadata is read from UFCStats (`http://ufcstats.com`). The app links back to UFCStats for source details.
- UFCStats is a third-party public statistics site, not an official UFC API. Its layout, access rules, or availability can change; if it blocks automated requests, the app will show a temporary-source error rather than invent results.
- Fight footage is not included. UFC Fight Pass is the official UFC streaming destination; catalog availability, subscriptions, and regional restrictions vary. See https://www.ufc.com/fightpass and https://ufcfightpass.com/.
- Paramount+ has announced a UFC archive offering in some markets. Availability varies by country and catalog; see https://www.ufc.com/news/paramount-launches-ufc-archive-library-ahead-live-event-debut-saturday-january-24.
- No video is embedded unless the rights holder/provider supplies an authorized embed URL. This starter intentionally does not scrape video streams or bypass DRM/paywalls.

## Important
This is a deployable starter app, not a hosted service. To make it publicly accessible, deploy it using the steps above. For a commercial/public launch, obtain permission for data use and comply with the source site's terms, rate limits, and applicable copyright/trademark rules.
