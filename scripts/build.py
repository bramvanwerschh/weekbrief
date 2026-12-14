"""Bouwt editions/index.json, een leesbare .md per editie en README.md.

Gebruik: python3 scripts/build.py   (vanuit de hoofdmap van de repository)
"""
import json
import pathlib
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
OWNER, REPO = "bramvanwerschh", "weekbrief"
SITE = f"https://{OWNER}.github.io/{REPO}/"
THEMES = {"ai": "AI & werk", "duurzaam": "Duurzaamheid", "demo": "Demografie",
          "circulair": "Circulaire economie", "esg": "ESG-rapportage"}
ORDER = list(THEMES)


def load_editions():
    eds = []
    for p in sorted((ROOT / "editions").glob("*.json")):
        if p.name == "index.json":
            continue
        e = json.loads(p.read_text(encoding="utf-8"))
        e.setdefault("id", p.stem)
        eds.append(e)
    eds.sort(key=lambda e: e.get("date", ""), reverse=True)
    return eds


def score_link(e):
    lines = [f"- {i['id']} · {i['title']} · gelezen: ja/nee · relevantie: _ · kwaliteit: _ · notitie: "
             for i in e.get("items", [])]
    body = ("Vul per regel je scores in (1 tot 5) en druk op \"Submit new issue\". "
            "De maandagtaak verwerkt dit.\n\n" + "\n".join(lines))
    q = urllib.parse.urlencode({"title": f"Scores {e['id']}", "body": body})
    url = f"https://github.com/{OWNER}/{REPO}/issues/new?{q}"
    return url if len(url) < 7500 else f"https://github.com/{OWNER}/{REPO}/issues/new?title=Scores%20{e['id']}"


def edition_md(e):
    items = e.get("items", [])
    picks = [i for i in items if i.get("pick")]
    rest = sorted([i for i in items if not i.get("pick")],
                  key=lambda i: ORDER.index(i["theme"]) if i.get("theme") in ORDER else 99)
    out = [f"# {e.get('label', e['id'])} · {e.get('date', '')}", "", e.get("intro", ""), "",
           f"Liever de opgemaakte versie met scores? Open [de weekbrief-site]({SITE}). "
           f"Werkt die niet, [stuur je scores dan via een issue]({score_link(e)}).", ""]

    def item(i):
        lines = [f"### [{i['title']}]({i['url']})",
                 f"*{THEMES.get(i.get('theme'), i.get('theme', ''))} · {i.get('kind', '')}{' · jouw tip' if i.get('fromUser') else ''}*  ",
                 f"{i.get('authors', '')} · {i.get('source', '')} · {i.get('date', '')}  ", "",
                 i.get("summary", ""), ""]
        if i.get("why"):
            lines += [f"**Waarom relevant.** {i['why']}", ""]
        if i.get("idea"):
            lines += [f"**Idee voor Economic Research.** {i['idea']}", ""]
        lines += [f"`{i['id']}`", ""]
        return lines

    if picks:
        out += ["## Eerst lezen", ""]
        for i in picks:
            out += item(i)
    if rest:
        out += ["## Verder deze week", ""]
        for i in rest:
            out += item(i)
    return "\n".join(out).rstrip() + "\n"


def main():
    eds = load_editions()
    index = [{"id": e["id"], "date": e.get("date", ""), "label": e.get("label", e["id"]),
              "count": len(e.get("items", []))} for e in eds]
    (ROOT / "editions" / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for e in eds:
        (ROOT / "editions" / f"{e['id']}.md").write_text(edition_md(e), encoding="utf-8")
    latest = eds[0] if eds else None
    readme = ["# Economische weekbrief", "",
              "Elke maandagochtend 10 tot 15 nieuwe economische papers, rapporten en posts over duurzaamheid, "
              "demografie, AI en werk, circulaire economie en ESG-rapportage, kort samengevat.", "",
              f"**Lezen:** [{SITE}]({SITE})", ""]
    if latest:
        readme += [f"**Laatste editie als tekst:** [{latest.get('label', latest['id'])}](editions/{latest['id']}.md) "
                   "(voor als de site niet opent)", ""]
    readme += ["## Hoe het werkt", "",
               "- Op de site vink je items af als gelezen en geef je scores voor relevantie en kwaliteit. "
               "Zonder koppeling blijven ze in je browser tot je op **Scores insturen** drukt.",
               f"- Zelf een paper aandragen kan op de site of met [dit formulier](https://github.com/{OWNER}/{REPO}/issues/new?template=tip.yml). "
               "Het komt de maandag erna in de editie onder \"Jouw tip\".",
               "- Koppel je de site eenmalig met een GitHub-token (alleen Issues: Read and write op deze repository), dan worden scores bij elke klik opgeslagen.",
               "- Elke maandag leest een geplande Claude-taak de open issues, werkt `scores/history.json`, "
               "`config/topics.json` en `profile.json` bij, en zet een nieuwe editie in `editions/`.",
               "- De instructies voor die taak staan in [WEEKLY.md](WEEKLY.md).", "",
               "## Archief", ""]
    readme += [f"- [{e['label']}](editions/{e['id']}.md) · {e['date']} · {e['count']} items" for e in index]
    (ROOT / "README.md").write_text("\n".join(readme) + "\n", encoding="utf-8")
    print(f"{len(eds)} edities gebouwd")


if __name__ == "__main__":
    main()
