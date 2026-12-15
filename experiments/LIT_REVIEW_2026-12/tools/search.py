"""Literature search helper: zbMATH Open API and arXiv API.
Usage: python3 -I search.py <tag> <zb|ax> <query> [n]
Appends the query and the hit list to ../raw/<tag>_<zb|ax>.log, and stores the raw
response in ../raw/json/. Only mathematical terms / published author names are sent.
"""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error, hashlib
import xml.etree.ElementTree as ET

UA = "lit-review-script"
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "raw")
os.makedirs(os.path.join(RAW, "json"), exist_ok=True)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def zb(q, n):
    url = ("https://api.zbmath.org/v1/document/_search?" +
           urllib.parse.urlencode({"search_string": q, "page": 0, "results_per_page": n}))
    data = get(url)
    d = json.loads(data)
    out = []
    for r in d.get("result", []):
        au = "; ".join(a["name"] for a in r.get("contributors", {}).get("authors", []))
        ti = (r.get("title") or {}).get("title", "")
        src = r.get("source", {}).get("source", "")
        links = [l.get("identifier") for l in r.get("links", []) if l.get("identifier")]
        out.append(f"zbl {r.get('identifier')} | {au} | {ti} | {src} | {', '.join(links)}")
    total = d.get("status", {}).get("nr_total_results")
    return url, data, out, total


def ax(q, n):
    url = ("http://export.arxiv.org/api/query?" +
           urllib.parse.urlencode({"search_query": q, "start": 0, "max_results": n,
                                   "sortBy": "relevance"}))
    data = get(url)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    root = ET.fromstring(data)
    out = []
    for e in root.findall("a:entry", ns):
        aid = e.find("a:id", ns).text.rsplit("/abs/", 1)[-1]
        ti = " ".join(e.find("a:title", ns).text.split())
        au = "; ".join(x.find("a:name", ns).text for x in e.findall("a:author", ns))
        pub = e.find("a:published", ns).text[:10]
        out.append(f"arXiv:{aid} | {pub} | {au} | {ti}")
    tot = root.find("{http://a9.com/-/spec/opensearch/1.1/}totalResults")
    return url, data, out, tot.text if tot is not None else None


def main():
    tag, eng, q = sys.argv[1], sys.argv[2], sys.argv[3]
    n = int(sys.argv[4]) if len(sys.argv) > 4 else 20
    fn = zb if eng == "zb" else ax
    try:
        url, data, out, total = fn(q, n)
    except urllib.error.HTTPError as e:  # zbMATH answers 404 when nothing matches
        url, data, total = q, b"", 0
        out = ["0 hits (HTTP 404: zbMATH returns 404 for an empty result)"] if e.code == 404 else [f"ERROR {e!r}"]
    except Exception as e:  # log failures too
        url, data, out, total = q, b"", [f"ERROR {e!r}"], None
    h = hashlib.sha1(url.encode()).hexdigest()[:10]
    with open(os.path.join(RAW, "json", f"{tag}_{eng}_{h}.raw"), "wb") as f:
        f.write(data)
    lines = [f"## {time.strftime('%Y-%m-%d %H:%M:%S')} [{eng}] query: {q}", f"url: {url}",
             f"total hits: {total}; shown: {len(out)}"] + ["  " + o for o in out] + [""]
    with open(os.path.join(RAW, f"{tag}_{eng}.log"), "a") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    time.sleep(1)


if __name__ == "__main__":
    main()
