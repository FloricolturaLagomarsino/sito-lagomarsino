#!/usr/bin/env python3
"""Genera le pagine per zona (fiorista-nervi/, fiorista-albaro/, fiorista-recco/).

Le pagine riusano stile, dati (CONFIG: orari, telefoni, foto, giorni speciali) e codice
delle schede negozio della pagina principale, quindi restano sempre allineate.
Da rilanciare dopo ogni modifica a index.html:  python3 tools/pagine_zone.py
"""
import json, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITO = "https://floricolturalagomarsino.it/"

ZONE = [
    {
        "slug": "fiorista-nervi",
        "negozi": ["nervi", "azienda"],
        "titolo": "Fiorista e vivaio a Genova Nervi – Floricoltura Lagomarsino",
        "h1": "Fiorista e vivaio a Genova Nervi",
        "kicker": "Genova Nervi",
        "meta": "Fiorista a Genova Nervi in via Oberdan e Vivaio in via dei Floricoltori: piante coltivate da noi, fiori freschi, composizioni floreali e consegne a domicilio. Orari, telefono e WhatsApp.",
        "intro": "A Nervi trovi il nostro Vivaio, sulle alture di Sant'Ilario, dove da tre generazioni coltiviamo le piante nelle nostre serre (e da cui si vede il mare), e il negozio di via Oberdan, tra Quinto e Nervi, che grazie allo spazio esterno ha un vasto assortimento di piante e fiori. Piante da interno e da esterno, fiori freschi e finti, accessori e cestini, mazzi e composizioni floreali, consegne a domicilio.",
    },
    {
        "slug": "fiorista-albaro",
        "negozi": ["albaro"],
        "titolo": "Fiorista a Genova Albaro – Floricoltura Lagomarsino",
        "h1": "Fiorista a Genova Albaro",
        "kicker": "Genova Albaro · via Albaro 16r",
        "meta": "Fiorista a Genova Albaro in via Albaro 16r: fiori freschi, piante del nostro Vivaio di Nervi, composizioni floreali e consegne a domicilio. Orari, telefono e WhatsApp.",
        "intro": "La nostra nuova apertura in via Albaro 16r: un negozio molto grande, con lo spazio esterno sul retro pieno di piante da appartamento e da esterno, molte coltivate nel nostro Vivaio di Nervi. La specialità di Albaro sono le composizioni, i mazzi e i fiori per cerimonie, con consegna rapida a domicilio a Genova.",
    },
    {
        "slug": "fiorista-recco",
        "negozi": ["recco", "recco-chiosco"],
        "titolo": "Fiorista a Recco – Floricoltura Lagomarsino",
        "h1": "Fiorista a Recco",
        "kicker": "Recco · via Roma e Mercato comunale",
        "meta": "Fiorista a Recco: il negozio di via Roma 142 e il chiosco al Mercato comunale di via XX Settembre. Fiori freschi, piante, composizioni floreali e consegne a domicilio. Orari, telefono e WhatsApp.",
        "intro": "A Recco ci trovi in due punti: il negozio di via Roma 142 e il chiosco al Mercato comunale di via XX Settembre. Fiori freschi, mazzi e composizioni floreali, piante del nostro Vivaio di Nervi e consegne a domicilio.",
    },
]


def tra(src, inizio, fine, includi_fine=False):
    i = src.index(inizio)
    j = src.index(fine, i + len(inizio))
    return src[i:j + (len(fine) if includi_fine else 0)]


def main():
    src = (ROOT / "index.html").read_text(encoding="utf-8")

    # stile della pagina principale (font + stile), con i percorsi resi assoluti
    stili = "".join(re.findall(r"<style>.*?</style>", src, re.S)).replace("url(media/", "url(/media/")
    # dati e schede negozio
    core = tra(src, "const CONFIG = {", "/* ---- Orari live da Google Maps")
    video = tra(src, "/* Video del negozio", "</script>")
    visore = tra(src, "/* ---- Visore foto", "</script>")
    gc = tra(src, "/* Statistiche visite con GoatCounter", "</script>")
    logo = re.search(r'<img class="logo"[^>]*>', src).group(0)

    # dati strutturati dei negozi (dalla pagina principale)
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', src, re.S).group(1))
    nodi = ld.get("@graph", [ld])

    altre = lambda z: " · ".join(
        f'<a href="/{x["slug"]}/">{x["h1"]}</a>' for x in ZONE if x is not z)

    for z in ZONE:
        url = f"{SITO}{z['slug']}/"
        miei = []
        for nodo in nodi:
            u = nodo.get("url", "")
            if any(u.endswith("#negozio-" + i) for i in z["negozi"]):
                n = dict(nodo); n["url"] = url
                miei.append(n)
        org = next((n for n in nodi if n.get("@type") == "Organization"), None)
        grafo = {"@context": "https://schema.org", "@graph": ([org] if org else []) + miei + [{
            "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Floricoltura Lagomarsino", "item": SITO},
                {"@type": "ListItem", "position": 2, "name": z["h1"], "item": url}]}]}
        for n in grafo["@graph"]:
            n.pop("@context", None)

        pagina = f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<base href="/">
<title>{z['titolo']}</title>
<meta name="description" content="{z['meta']}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/media/favicon.png">
<meta property="og:title" content="{z['titolo']}">
<meta property="og:description" content="{z['meta']}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#1f3d2b">
<script type="application/ld+json">{json.dumps(grafo, ensure_ascii=False)}</script>
{stili}
<style>
.zona-hero{{padding:48px 0 8px}}
.zona-hero h1{{font-family:"DM Serif Display",serif;font-weight:400;font-size:clamp(32px,6vw,52px);line-height:1.1;margin:6px 0 14px;color:var(--ink)}}
.zona-hero p{{max-width:62ch;color:var(--muted);font-size:17px;line-height:1.6;margin:0}}
.zona-nav{{display:flex;flex-wrap:wrap;gap:10px;margin:26px 0 8px}}
.zona-altre{{margin-top:34px;color:var(--muted);font-size:15px;line-height:1.8}}
.zona-altre a{{color:var(--ink)}}
.top .wrap{{justify-content:space-between}}
.top .torna{{font-size:clamp(17px,2.4vw,20px);font-weight:600;color:inherit;text-decoration:none;white-space:nowrap;padding:9px 18px;border:1px solid var(--line);border-radius:999px;background:var(--surface)}}
.top .torna:hover{{border-color:var(--leaf);color:var(--leaf)}}
#storeJump{{display:none}}
</style>
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="brand" href="/" aria-label="Floricoltura Lagomarsino, vai alla pagina principale">{logo}</a>
    <a class="torna" href="/">← Tutto il sito</a>
  </div>
</header>
<main>
<section class="zona-hero">
  <div class="wrap">
    <div class="kicker">{z['kicker']}</div>
    <h1>{z['h1']}</h1>
    <p>{z['intro']}</p>
  </div>
</section>
<section id="negozi" style="padding-top:28px">
  <div class="wrap">
    <nav class="store-jump" id="storeJump" aria-hidden="true"></nav>
    <div class="stores" id="stores"></div>
    <div class="zona-nav">
      <a class="btn btn-wa" href="/#ordina">Scrivici su WhatsApp</a>
      <a class="btn btn-line" href="/">Scopri tutta la Floricoltura Lagomarsino</a>
    </div>
    <p class="zona-altre">Ci trovi anche qui: {altre(z)}</p>
  </div>
</section>
</main>
<footer id="contatti">
  <div class="wrap">
    <p class="legal">© Floricoltura Lagomarsino Nicolò di Lagomarsino Giulia · Via dei Floricoltori 23r, 16167 Genova Nervi · P.IVA 02706290992 · <a href="/privacy.html">Privacy e cookie</a></p>
  </div>
</footer>
<script>
{core}
CONFIG.negozi = {json.dumps(z['negozi'])}.map(id => CONFIG.negozi.find(n => n.id === id)).filter(Boolean);
renderStores();
const apriTutti = () => document.querySelectorAll("#stores [data-toggle]").forEach(b => {{ if (b.getAttribute("aria-expanded") !== "true") b.click(); }});
apriTutti();
{video.replace("if(cambiati) renderStores();", "if(cambiati){ renderStores(); apriTutti(); }")}
</script>
<script>
{visore}
</script>
<script>
{gc}
</script>
</body>
</html>
"""
        cartella = ROOT / z["slug"]
        cartella.mkdir(exist_ok=True)
        (cartella / "index.html").write_text(pagina, encoding="utf-8")
        print("Scritto", z["slug"] + "/index.html")


if __name__ == "__main__":
    main()
