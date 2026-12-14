"""Verwerkt open GitHub-issues met scores of onderwerpkeuzes.

Gebruik:
  gh issue list --repo bramvanwerschh/weekbrief --state open --limit 100 --json number,title,body,author \
    | python3 scripts/ingest.py --owner bramvanwerschh
Schrijft scores/history.json en config/topics.json bij en print de issuenummers die verwerkt zijn
(één per regel), zodat die daarna gesloten kunnen worden. Alleen issues van de eigenaar tellen mee.
Issues van de site bevatten een ```json-blok; handmatig ingevulde scoreregels
("- 2026-w51-03 · ... · gelezen: ja · relevantie: 4 · kwaliteit: 5 · notitie: ...") worden ook gelezen.
"""
import argparse
import json
import pathlib
import re
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
ID = re.compile(r"^\d{4}-w\d{2}-\d{2}$")
THEMES = {"ai", "duurzaam", "demo", "circulair", "esg"}


def read(p, default):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return default


def item_meta():
    meta = {}
    for p in (ROOT / "editions").glob("*.json"):
        if p.name == "index.json":
            continue
        e = read(p, {})
        for i in e.get("items", []):
            meta[i.get("id")] = {"theme": i.get("theme", ""), "source": i.get("source", ""),
                                 "kind": i.get("kind", ""), "title": i.get("title", ""), "edition": e.get("id", p.stem)}
    return meta


def clean_rating(r):
    out = {}
    if isinstance(r.get("read"), bool):
        out["read"] = r["read"]
    for k in ("rel", "qual"):
        v = r.get(k)
        if isinstance(v, int) and 1 <= v <= 5:
            out[k] = v
    if isinstance(r.get("note"), str) and r["note"].strip():
        out["note"] = r["note"].strip()[:400]
    return out


def manual_lines(body):
    found = {}
    for line in body.splitlines():
        m = re.match(r"\s*[-*]\s*(\d{4}-w\d{2}-\d{2})\b(.*)", line)
        if not m:
            continue
        rest = m.group(2).lower()
        r = {}
        if re.search(r"gelezen:\s*ja", rest):
            r["read"] = True
        for k, word in (("rel", "relevantie"), ("qual", "kwaliteit")):
            mm = re.search(word + r"[:\s]+([1-5])\b", rest)
            if mm:
                r[k] = int(mm.group(1))
        mm = re.search(r"notitie:\s*(.+)$", m.group(2), re.I)
        if mm and mm.group(1).strip():
            r["note"] = mm.group(1).strip()
        if r:
            found[m.group(1)] = r
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--owner", required=True)
    a = ap.parse_args()
    issues = json.load(sys.stdin)
    hist = read(ROOT / "scores" / "history.json", {"ratings": {}})
    hist.setdefault("ratings", {})
    topics = read(ROOT / "config" / "topics.json", {"themes": {t: True for t in THEMES}, "extra": ""})
    meta = item_meta()
    done = []
    for iss in sorted(issues, key=lambda i: i.get("number", 0)):
        if (iss.get("author") or {}).get("login", "").lower() != a.owner.lower():
            continue
        body = iss.get("body") or ""
        title = (iss.get("title") or "").strip().lower()
        blocks = re.findall(r"```json\s*(\{.*?\})\s*```", body, re.S)
        data = None
        for b in blocks:
            try:
                data = json.loads(b)
            except Exception:
                pass
        if title.startswith("onderwerpen") and data and data.get("type") == "topics":
            th = data.get("themes") or {}
            topics["themes"] = {t: bool(th.get(t, True)) for t in THEMES}
            topics["extra"] = str(data.get("extra", ""))[:500]
            topics["updated"] = time.strftime("%Y-%m-%d")
            done.append(iss["number"])
            continue
        if not title.startswith("scores"):
            continue
        ratings = (data or {}).get("ratings") if data and data.get("type") == "scores" else None
        if not isinstance(ratings, dict):
            ratings = manual_lines(body)
        n = 0
        for rid, r in ratings.items():
            if not ID.match(str(rid)) or not isinstance(r, dict):
                continue
            c = clean_rating(r)
            if not c:
                continue
            entry = {**hist["ratings"].get(rid, {}), **meta.get(rid, {}), **c, "issue": iss["number"],
                     "updated": time.strftime("%Y-%m-%d")}
            hist["ratings"][rid] = entry
            n += 1
        if n:
            done.append(iss["number"])
    (ROOT / "scores").mkdir(exist_ok=True)
    (ROOT / "scores" / "history.json").write_text(json.dumps(hist, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (ROOT / "config" / "topics.json").write_text(json.dumps(topics, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for n in done:
        print(n)


if __name__ == "__main__":
    main()
