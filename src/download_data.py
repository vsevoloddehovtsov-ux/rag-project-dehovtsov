import json
import re
import time
import xml.etree.ElementTree as ET
from urllib.parse import urlencode
from urllib.request import urlopen
from urllib.error import URLError
from prepare_data import main, data, source

def download():
    data.mkdir(exist_ok=True)
    rows = {}
    ns = {"a": "http://www.w3.org/2005/Atom"}

    for start in range(0, 1000, 100):
        params = urlencode({
            "search_query": "cat:cs.LG AND submittedDate:[202401010000 TO 202412312359]",
            "start": start,
            "max_results": 100,
            "sortBy": "submittedDate",
            "sortOrder": "ascending"
        })
        url = "https://export.arxiv.org/api/query?" + params

        for attempt in range(4):
            try:
                with urlopen(url, timeout=120) as response:
                    feed = ET.fromstring(response.read())
                break
            except (URLError, TimeoutError, ET.ParseError):
                if attempt == 3:
                    raise
                time.sleep(15 * (attempt + 1))

        for entry in feed.findall("a:entry", ns):
            paper_id = re.sub(r"v\d+$", "", entry.findtext("a:id", "", ns).split("/abs/")[-1])
            categories = " ".join(c.attrib["term"] for c in entry.findall("a:category", ns))
            published = entry.findtext("a:published", "", ns)
            if "cs.LG" not in categories.split() or not published.startswith("2024"):
                continue
            rows[paper_id] = {
                "id": paper_id,
                "title": entry.findtext("a:title", "", ns),
                "abstract": entry.findtext("a:summary", "", ns),
                "categories": categories,
                "published": published
            }

        print(f"Downloaded: {len(rows)}/1000", flush=True)
        time.sleep(3.1)

    if len(rows) != 1000:
        raise SystemExit(f"Expected 1000 unique documents, received {len(rows)}")

    with source.open("w", encoding="utf-8") as f:
        for item in rows.values():
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    if not source.exists():
        download()
    main()
