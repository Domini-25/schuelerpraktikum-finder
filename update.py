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
    "User-Agent": "Mozilla/5.0 (compatible; SchuelerpraktikumFinder/1.0)",
}

CITIES = ["München", "Tegernsee"]
KEYWORDS = [
    "Schülerpraktikum",
    "Schulpraktikum",
    "Berufsorientierungspraktikum",
    "Orientierungspraktikum",
    "Praktikum",
]
TITLE_FILTER = [
    "schülerprakt",
    "schuelerprakt",
    "schulprakt",
    "praktikum",
    "praktikant",
    "berufsorientier",
    "bors",
    "bogy",
]


def fetch(params):
    url = BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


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
                })
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
                print(f"Warning: failed for {city} / {kw} / page {page}: {exc}")
                continue

            raw_jobs = data.get("stellenangebote") or []
            matched_here = 0

            for job in raw_jobs:
                ref = job.get("refnr") or job.get("referenznummer")
                title = job.get("titel") or job.get("stellenangebotsTitel") or ""
                if not ref or not title:
                    continue

                title_lower = title.lower()
                if not any(t in title_lower for t in TITLE_FILTER):
                    continue

                place = job.get("arbeitsort") or {}
                if not isinstance(place, dict):
                    place = {}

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
                matched_here += 1

            print(f"{city} | '{kw}' | p.{page}: raw={len(raw_jobs)}, matched={matched_here}")

if not results:
    print("No matching results found; keeping previous internships.json unchanged.")
    raise SystemExit(0)

OUT.write_text(
    json.dumps({"updated": now, "jobs": list(results.values())}, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
print(f"Saved {len(results)} listings")
