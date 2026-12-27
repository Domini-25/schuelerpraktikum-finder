import datetime
import json
import pathlib
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v6/jobs"
OUT = pathlib.Path("internships.json")
now = datetime.datetime.now(datetime.timezone.utc).isoformat()
headers = {
    "X-API-Key": "jobboerse-jobsuche",
    "User-Agent": "SchuelerpraktikumFinder/1.0",
}

CITIES = ["München", "Tegernsee"]
KEYWORDS = [
    "Schülerpraktikum",
    "Schulpraktikum",
    "Berufsorientierungspraktikum",
    "Orientierungspraktikum",
]
TITLE_FILTER = ["schülerprakt", "schuelerprakt", "schulprakt", "praktikum", "berufsorientier"]


def fetch(params):
    url = BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


# Search is intentionally limited to the first two pages per city & keyword.
# Only publish short factual fields; link back to the original search result.
results = {}
for city in CITIES:
    for kw in KEYWORDS:
        for page in [1, 2]:
            try:
                data = fetch({
                    "was": kw,
                    "wo": city,
                    "umkreis": 25,
                    "page": page,
                    "size": 25,
                    "angebotsart": 1,
                })
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
                print(f"Warning: failed for {city} / {kw} / page {page}: {exc}")
                continue

            for job in data.get("stellenangebote", []):
                ref = job.get("refnr") or job.get("referenznummer")
                title = job.get("titel") or job.get("stellenangebotsTitel") or ""
                if not ref or not title:
                    continue

                place = job.get("arbeitsort") or {}
                if not isinstance(place, dict):
                    place = {}

                if not any(t in title.lower() for t in TITLE_FILTER):
                    continue

                employer = job.get("arbeitgeber") or "Nicht angegeben"
                results[ref] = {
                    "id": ref,
                    "title": title,
                    "company": employer,
                    "city": place.get("ort") or city,
                    "source": "Bundesagentur für Arbeit",
                    "url": "https://www.arbeitsagentur.de/jobsuche/suche?was=" + urllib.parse.quote(ref),
                    "checked": now,
                }

if not results:
    raise RuntimeError("No matching results; keeping previous data for review.")

OUT.write_text(
    json.dumps({"updated": now, "jobs": list(results.values())}, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
print(f"Saved {len(results)} listings")
