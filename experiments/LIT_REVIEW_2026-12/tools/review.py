"""Fetch zbMATH Open review/abstract text for given zbl identifiers. Usage: python3 -I review.py <tag> <zbl id>..."""
import json, sys, os, urllib.parse, urllib.request, time
UA = "lit-review-script"
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "raw")
tag = sys.argv[1]
for zid in sys.argv[2:]:
    url = "https://api.zbmath.org/v1/document/_search?" + urllib.parse.urlencode({"search_string": "an:" + zid, "results_per_page": 1})
    try:
        d = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60).read())
        r = d["result"][0]
        txt = " || ".join(e.get("text") or "" for e in r.get("editorial_contributions", []))
        ti = (r.get("title") or {}).get("title", "")
        refs = len(r.get("references", []))
        out = f"### zbl {zid}: {ti}\n{txt}\n(references listed: {refs})\n"
    except Exception as e:
        out = f"### zbl {zid}: ERROR {e!r}\n"
    with open(os.path.join(RAW, f"{tag}_zb_reviews.log"), "a") as f:
        f.write(out + "\n")
    print(out)
    time.sleep(1)
