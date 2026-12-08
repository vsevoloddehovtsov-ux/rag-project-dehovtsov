import json
import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

data = Path(__file__).resolve().parents[1] / "data"
data.mkdir(exist_ok=True)
path = data / "arxiv_raw.jsonl"

if not path.exists():
    papers = {}
    ns = {"a": "http://www.w3.org/2005/Atom"}

    for start in range(0, 1000, 100):
        params = urlencode({
            "search_query": "cat:cs.LG AND submittedDate:[202401010000 TO 202412312359]",
            "start": start,
            "max_results": 100,
            "sortBy": "submittedDate",
            "sortOrder": "ascending"
        })
        with urlopen("https://export.arxiv.org/api/query?" + params, timeout=120) as r:
            xml = ET.fromstring(r.read())

        for e in xml.findall("a:entry", ns):
            id = re.sub(r"v\d+$", "", e.findtext("a:id", "", ns).split("/abs/")[-1])
            papers[id] = {
                "id": id,
                "title": e.findtext("a:title", "", ns),
                "abstract": e.findtext("a:summary", "", ns),
                "published": e.findtext("a:published", "", ns),
                "categories": " ".join(c.get("term") for c in e.findall("a:category", ns))
            }

        print(len(papers), "/ 1000")
        time.sleep(3.1)

    if len(papers) != 1000:
        raise SystemExit("Отримано не 1000 документів")

    with path.open("w", encoding="utf-8") as f:
        for paper in papers.values():
            f.write(json.dumps(paper, ensure_ascii=False) + "\n")
else:
    print("arxiv_raw.jsonl already exists")
