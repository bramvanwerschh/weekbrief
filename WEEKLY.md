# Instructies voor de maandagtaak

Deze repository is de "Economische weekbrief": een wekelijkse leesfeed voor een ESG-econoom bij een Nederlandse bank. Elke maandagochtend maakt een geplande Claude-taak een nieuwe editie. Schrijf alle tekst in het Nederlands. Er is niemand om vragen aan te stellen: werk zelfstandig.

## Doel

10 tot 15 nieuwe, de moeite waard zijnde economische papers, rapporten, columns en Substack-posts (vooral buitenlands), elk kort samengevat. Twee doelen: (1) bijblijven met de belangrijkste thema's, en (2) ideeën opdoen voor eigen onderzoek: studies waarvan de data of methode na te doen is met Nederlandse data, zoals CBS-microdata, betalings- en transactiedata van een bank, een leningportefeuille of CSRD-verslagen.

De repository is openbaar. Noem in de teksten daarom geen werkgever en geen interne plannen; formuleer ideeën neutraal ("met betalingsdata tussen bedrijven kun je ...").

## Bestanden

- `editions/JJJJ-wWW.json`: één editie (ISO-weeknummer, bijv. `2026-w52`). Velden: `id`, `date` ("JJJJ-MM-DD", de maandag van die week), `label` ("Week 52"), `intro` (2 à 3 zinnen met de rode draad), `items`.
- Elk item: `id` ("JJJJ-wWW-NN", oplopend vanaf 01), `theme` (precies één van `ai`, `duurzaam`, `demo`, `circulair`, `esg`), `pick` (true voor de 3 must-reads), `kind` ("Working paper", "Rapport", "Column", "Tijdschriftartikel", "Substack · opinie"), `title` (originele titel), `authors`, `source` (bijv. "NBER WP 35857"), `date` (publicatiedatum, in het Nederlands), `url` (https, de echte pagina), `summary` (3 à 5 zinnen: vraag, data, methode, kernresultaat met de belangrijkste cijfers), `why` (1 à 2 zinnen: waarom relevant), `idea` (1 à 2 zinnen: concreet idee voor eigen economisch onderzoek, getoond als "Idee voor Economic Research", of "" als er geen goed idee is; niets forceren).
- Optioneel item-veld `fromUser: true` voor papers die de lezer zelf heeft aangedragen (de site toont dan "Jouw tip").
- `config/tips.json`: door de lezer aangedragen papers. `pending` = nog op te nemen (`source` is een link, DOI of titel; plus `theme` en `note`), `done` = al opgenomen.
- `scores/history.json`: alle ingestuurde scores per item (`read`, `rel` 1-5, `qual` 1-5, `note`, plus `theme`, `source`, `kind`, `title`, `edition`).
- `config/topics.json`: welke thema's aan staan (`themes`) en `extra` (vrije tekst met extra onderwerpen of bronnen).
- `profile.json`: het voorkeursprofiel dat de taak bijhoudt: `updated` ("JJJJ-MM-DD"), `lines` (3 tot 6 korte zinnen die de lezer op de site ziet), en vrije velden voor je eigen geheugen (bijv. `themeWeights`, `sourceWeights`, `likes`, `dislikes`).
- `scripts/ingest.py` verwerkt de score-issues; `scripts/build.py` bouwt `editions/index.json`, de `.md`-versies en `README.md`.

## Stappen

1. Bepaal de datum van vandaag (Europe/Amsterdam) en het ISO-weeknummer. Bestaat `editions/<id>.json` al, stop dan en meld dat.
2. Verwerk ingestuurde scores, tips en onderwerpkeuzes (de site houdt per editie één open issue "Scores <editie>" bij; tips komen als "Tip: …"-issues):
   `gh issue list --repo bramvanwerschh/weekbrief --state open --limit 100 --json number,title,body,author | python3 scripts/ingest.py --owner bramvanwerschh`
   Sluit daarna elk geprint issuenummer met een korte opmerking: `gh issue close <nr> --repo bramvanwerschh/weekbrief --comment "Verwerkt in <id>."`. Laat andere issues met rust. Werkt `gh` niet, ga dan door zonder nieuwe scores en vermeld dat in je samenvatting.
3. Werk `profile.json` bij aan de hand van `scores/history.json`, de notities en de aangedragen tips (een tip telt als een sterk positief signaal, vergelijkbaar met relevantie 5, en de `note` zegt waarom): welke thema's, bronnen, soorten stukken (empirisch met nieuwe data, conceptueel, rapport, opinie) en onderwerpen scoren hoog en laag op relevantie en kwaliteit. Weeg recente scores zwaarder. Schrijf 3 tot 6 `lines` in gewone taal over wat je geleerd hebt en hoe je de selectie aanpast. Zijn er nog geen scores, schrijf dan dat de selectie nog op de beginbronnen draait.
4. Zoek nieuw materiaal van grofweg de afgelopen 7 tot 10 dagen met WebSearch en WebFetch, met aparte zoekopdrachten per bron en thema:
   - Curatoren: Best of Econtwitter (bestofecontwitter.com), NBER New This Week en NBER Digest, VoxEU/CEPR, Marginal Revolution, Conversable Economist.
   - AI en werk: Marcus on AI (garymarcus.substack.com; sceptisch, opinie), One Useful Thing (Mollick), Import AI, Understanding AI, Exponential View, Stanford Digital Economy Lab, het Anthropic Economic Index, Brookings, EIG Agglomerations, IZA-discussion papers.
   - Duurzaamheid en klimaat: NBER/CEPR-papers over klimaat, ECB, BIS, NGFS, IMF, OECD, Banque de France, Bundesbank, DNB, Grantham Institute (LSE), By the Numbers (Hannah Ritchie), The Climate Brink, Carbon Brief, Tol Tales.
   - Demografie: NBER/CEPR/IZA over vruchtbaarheid en vergrijzing, Lyman Stone, Our World in Data, Population and Development Review, NIDI.
   - Circulaire economie: Circle Economy, Ellen MacArthur Foundation, EEA, Journal of Industrial Ecology, Resources, Conservation & Recycling, Business Strategy and the Environment.
   - ESG-rapportage: onderzoek naar duurzaamheidsverslagen, CSRD/ESRS, greenwashing en tekstanalyse met NLP of LLM's (arXiv, SSRN, EFRAG, ESMA, ECB, de grote accountants), en hoe banken en onderzoekers verslagen analyseren.
   - Plus wat `config/topics.json` onder `extra` noemt.
   Open voor elk item dat je opneemt de bronpagina (abstract of samenvatting) met WebFetch en neem cijfers alleen daarvan over. Verzin nooit auteurs, cijfers, datums of URL's. Kan een pagina niet worden geopend, gebruik het item alleen als een andere betrouwbare bron dezelfde gegevens geeft; anders laat je het weg.
5. Neem eerst alle tips uit `config/tips.json` → `pending` op. Zoek per tip de echte openbare pagina (de `source` kan een link, DOI of alleen een titel zijn), lees die met WebFetch en schrijf een gewoon item met `fromUser: true`, ongeacht de publicatiedatum. Gebruik het thema van de tip, of bepaal het zelf als dat leeg is. Verplaats de tip daarna naar `done` met `edition` en `item`. Vind je de bron niet, laat hem dan in `pending` staan met `tries` + 1; na 2 pogingen gaat hij naar `done` met `notFound: true`. Tips tellen niet mee voor de 10 tot 15 items. Zoek daarnaast gericht naar recent werk dat lijkt op de tips (zelfde methode, data of vraag).
6. Selecteer 10 tot 15 items: alleen thema's die in `config/topics.json` aan staan, ruwweg gespreid over die thema's maar geschoven naar wat het profiel hoog waardeert. Hooguit één opiniestuk per week, tenzij het profiel anders zegt. Geen items die al in eerdere edities stonden (vergelijk url en titel met alle `editions/*.json`). Liever nieuw dan oud; een ouder stuk alleen als het sterk na te doen is, en dan met kind "Working paper · ouder, maar na te doen". Kies 3 must-reads (`pick: true`): het meeste nieuws, of de beste methode of data om na te doen.
7. Schrijf samenvattingen in je eigen woorden: geen zinnen overnemen, hooguit een citaat van minder dan 15 woorden. Helder, zakelijk Nederlands.
8. Schrijf `editions/<id>.json` en `config/tips.json`, draai `python3 scripts/build.py`, controleer dat alle JSON geldig is, en commit en push naar `main` met de boodschap "Weekbrief <id>".
9. Rond af met een samenvatting van 3 regels: het aantal items (en tips), de 3 must-reads, en wat er aan het profiel is veranderd. Verstuur die met SendUserMessage als die tool er is, en zet hem ook in je laatste antwoord.

Doe niets anders: geen andere repositories of bestanden buiten deze repository aanpassen, geen berichten aan derden.
