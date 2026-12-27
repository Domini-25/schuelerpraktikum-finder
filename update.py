import json, urllib.request, urllib.parse, datetime, pathlib
BASE='https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v6/jobs'
OUT=pathlib.Path('internships.json')
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
headers={'X-API-Key':'jobboerse-jobsuche','User-Agent':'SchuelerpraktikumFinder/1.0'}

def fetch(params):
    url=BASE+'?'+urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=40) as r:
        return json.load(r)

# Search is intentionally limited to the first two pages per city.
# Only publish short factual fields; link back to the original search result.
results={}
for city in ['München','Tegernsee']:
    for page in [1,2]:
        data=fetch({'was':'Schülerpraktikum','wo':city,'umkreis':25,'page':page,'size':25,'angebotsart':1})
        for job in data.get('stellenangebote',[]):
            ref=job.get('refnr') or job.get('referenznummer')
            title=job.get('titel') or job.get('stellenangebotsTitel') or ''
            if not ref or not title: continue
            place=job.get('arbeitsort') or {}
            if not isinstance(place,dict): place={}
            # Search results may include other internship types; do not claim eligibility.
            if not any(t in title.lower() for t in ['schülerprakt','schuelerprakt','schulprakt','praktikum']): continue
            employer=job.get('arbeitgeber') or 'Nicht angegeben'
            results[ref]={'id':ref,'title':title,'company':employer,'city':place.get('ort') or city,'url':'https://jobsuche.arbeitsagentur.de/vamJB/stellenangeboteFinden.html?was='+urllib.parse.quote(ref),'checked':now}
if not results:
    raise RuntimeError('No matching results; keeping previous data for review.')
OUT.write_text(json.dumps({'updated':now,'jobs':list(results.values())},ensure_ascii=False,indent=2),encoding='utf-8')
print('Saved',len(results),'listings')
