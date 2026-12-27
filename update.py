
import json
import urllib.request
import urllib.parse
import datetime
import pathlib

BASE = "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v6/jobs"
OUT = pathlib.Path("internships.json")

now = datetime.datetime.now(datetime.timezone.utc).isoformat()

headers = {
    "X-API-Key": "jobboerse-jobsuche",
    "User-Agent": "SchuelerpraktikumFinder/1.0",
    "Accept": "application/json"
}

def fetch(params):
    url = BASE + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers=headers)

    with urllib.request.urlopen(request, timeout=40) as response:
        return json.load(response)


results = {}

for city in ["München", "Tegernsee"]:
    for page in [1, 2]:
        print(f"Searching: {city}, page {page}")

        data = fetch({
            "was": "Schülerpraktikum",
            "wo": city,
            "umkreis": 25,
            "page": page,
            "size": 25,
            "angebotsart": 34
        })

        jobs = (
            data.get("ergebnisliste")
            or data.get("stellenangebote")
            or []
        )

        print(f"Received {len(jobs)} results")

        for job in jobs:
            ref = job.get("referenznummer") or job.get("refnr")

            title = (
                job.get("stellenangebotsTitel")
                or job.get("titel")
                or ""
            )

            if not ref or not title:
                continue

            if not any(term in title.lower() for term in [
                "schülerprakt",
                "schuelerprakt",
                "schulprakt",
                "praktikum"
            ]):
                continue

            employer = (
                job.get("firma")
                or job.get("arbeitgeber")
                or "Nicht angegeben"
            )

            place = job.get("arbeitsort") or {}

            if not isinstance(place, dict):
                place = {}

            results[ref] = {
                "id": ref,
                "title": title,
                "company": employer,
                "city": place.get("ort") or city,
                "url": (
                    "https://jobsuche.arbeitsagentur.de/"
                    "vamJB/stellenangeboteFinden.html?was="
                    + urllib.parse.quote(ref)
                ),
                "checked": now
            }

if not results:
    raise RuntimeError(
        "No matching internships found. "
        "Previous data has been preserved."
    )

OUT.write_text(
    json.dumps(
        {
            "updated": now,
            "jobs": list(results.values())
        },
        ensure_ascii=False,
        indent=2
    ),
    encoding="utf-8"
)

print(f"Successfully saved {len(results)} listings")
