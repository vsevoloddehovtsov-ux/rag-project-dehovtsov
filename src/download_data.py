import json
import re
import time
import xml.etree.ElementTree as ET
from urllib.parse import urlencode
from urllib.request import urlopen
from prepare_data import main, data, source

if not source.exists():
    data.mkdir(exist_ok=True)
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

        with urlopen("https://export.arxiv.org/api/query?" + params, timeout=120) as response:
            xml = ET.fromstring(response.read())

        for entry in xml.findall("a:entry", ns):
            id = entry.findtext("a:id", "", ns).split("/abs/")[-1]
            id = re.sub(r"v\d+$", "", id)
            papers[id] = {
                "id": id,
                "title": entry.findtext("a:title", "", ns),
                "abstract": entry.findtext("a:summary", "", ns),
                "published": entry.findtext("a:published", "", ns),
                "categories": " ".join(c.get("term") for c in entry.findall("a:category", ns))
            }

        print("Downloaded:", len(papers), "/ 1000")
        time.sleep(3.1)

    if len(papers) != 1000:
        raise SystemExit("Expected 1000 articles")

    with source.open("w", encoding="utf-8") as f:
        for paper in papers.values():
            f.write(json.dumps(paper, ensure_ascii=False) + "\n")

main()
