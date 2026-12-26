import json
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from job_scout import JobScout

boards = {"greenhouse": ["stripe","cloudflare","airbnb","gitlab","datadog","mongodb","reddit","discord","figma","roblox","coinbase","asana"], "lever": ["palantir","spotify","zoox","netflix","wealthsimple","canonical","lalamove","binance"]}
report = []
for provider, names in boards.items():
    for board in names:
        row = {"provider": provider, "board": board}
        base = f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs" if provider == "greenhouse" else f"https://api.lever.co/v0/postings/{board}?mode=json"
        for label, url in [("raw",base), ("full",base+"?content=true")] if provider == "greenhouse" else [("raw",base)]:
            try:
                with urlopen(Request(url, headers={"User-Agent":"JobScout-validation/0.2"}), timeout=15) as response:
                    data = response.read(16*1024*1024+1)
                    if len(data)>16*1024*1024:
                        row[label]={"error":"diagnostic size limit"}
                        continue
                    payload=json.loads(data)
                    items=payload["jobs"] if provider=="greenhouse" else payload
                    row[label]={"status":response.status,"bytes":len(data),"count":len(items)}
            except HTTPError as exc:
                row[label]={"status":exc.code}
            except Exception as exc:
                row[label]={"error":type(exc).__name__}
        try:
            jobs=JobScout().search(source=provider,board=board,role="",limit=50)
            row["package"]={"count":len(jobs),"samples":[{"title":j.title,"url":j.url} for j in jobs[:3]]}
        except Exception as exc:
            row["package"]={"error":type(exc).__name__,"message":str(exc)}
        report.append(row)
        time.sleep(0.5)
print(json.dumps(report,indent=2))
