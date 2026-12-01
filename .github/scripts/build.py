"""Genera le pagine statiche del Radar a partire da data/issues.json.

Produce: index.html (ultimo numero), numeri/<id>.html (ogni numero),
sitemap.xml, robots.txt e inserisce i meta SEO in chi-sono, privacy e 404.
Uscita deterministica: se i dati non cambiano, i file non cambiano.
"""
import html
import json
import os
import re

SITE = "https://emilianodevenuti.it"
NAME = "Radar · Vino Cibo Olio"
AUTHOR = "Emiliano De Venuti"
ROOT = os.path.abspath(os.getcwd())
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
        "agosto", "settembre", "ottobre", "novembre", "dicembre"]
KEYWORDS = ("mercato del vino, consumi di vino in Italia, export vino italiano, "
            "prezzo olio extravergine, mercato olio d'oliva, consumi alimentari, "
            "agroalimentare italiano, turismo enogastronomico, enoturismo, "
            "turismo del gusto, Gen Z e vino, consumi per generazione, "
            "ristorazione e consumi fuori casa, tendenze di consumo, comportamento del consumatore")
DESC_SITE = ("Ogni lunedì i numeri del mercato del vino, dell'agroalimentare, dell'olio d'oliva "
             "e del turismo del gusto in Italia, con la lettura di come cambiano i consumatori, "
             "generazione per generazione. Ogni dato con fonte e link. A cura di Emiliano De Venuti.")
# Anni di nascita: definizione standard Pew Research Center.
GENS = {"gen z": (1997, 2012), "millennial": (1981, 1996), "gen x": (1965, 1980), "boomer": (1946, 1964)}
GEN_NOTE = ("Anni di nascita secondo la definizione standard (Pew Research Center); età calcolate sull'anno del numero, "
            "solo maggiorenni. Le fonti possono usare fasce d'età diverse: se succede è indicato nella nota.")


def gen_years(name, year):
    key = (name or "").lower().replace("millennials", "millennial").replace("baby boomer", "boomer").replace("boomers", "boomer")
    span = GENS.get(key.strip())
    if not span:
        return ""
    a, b = span
    lo, hi = max(18, year - b), year - a
    return f"nati {a}–{b} · {lo}–{hi} anni"


DRAFT = ""  # pubblicazione automatica firmata, senza etichetta bozza - 18/11/2026
ICON = ("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 32 32%27%3E"
        "%3Crect width=%2732%27 height=%2732%27 rx=%276%27 fill=%27%23fb3910%27/%3E%3Ctext x=%2716%27 "
        "y=%2723%27 font-family=%27Arial%27 font-weight=%27900%27 font-size=%2720%27 fill=%27white%27 "
        "text-anchor=%27middle%27%3ER%3C/text%3E%3C/svg%3E")


def e(s):
    return html.escape("" if s is None else str(s), quote=True)


def fmt(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MESI[int(m) - 1]} {y}"


def no(i):
    s = f"{i + 1:02d}"
    return f"{s[0]} {s[1]}"


def link(url, text):
    if url:
        return f'<a href="{e(url)}" target="_blank" rel="noopener">{e(text)} →</a>'
    return e(text)


def why(text):
    if not text:
        return ""
    return f'<details class="why"><summary>Cosa significa</summary><p>{e(text)}</p></details>'


def row(r):
    if isinstance(r, dict):
        return r.get("k"), r.get("v"), r.get("info")
    r = list(r) + ["", "", ""]
    return r[0], r[1], r[2] or None


def clip(text, n=158):
    text = re.sub(r"\s+", " ", text or "").strip()
    if len(text) <= n:
        return text
    cut = text[:n].rsplit(" ", 1)[0].rstrip(",;:·-–")
    return cut + "…"


def issue_title(it):
    ct = (it.get("comportamento") or {}).get("title")
    if ct:
        return f"Il Comportamento · {ct} · Radar N. {it['number']}"
    names = [h.get("name") for h in it.get("highlights", []) if h.get("name")][:3]
    topic = ", ".join(names).lower() if names else "vino, cibo, olio e turismo del gusto"
    return f"Radar N. {it['number']} · {it['window']}: {topic}"


def issue_desc(it):
    c = it.get("comportamento") or {}
    if c.get("paragrafo"):
        return clip(plain(c["paragrafo"]))
    if it.get("summary"):
        return clip(" ".join(it["summary"]))
    if it.get("lettura", {}).get("text"):
        return clip(it["lettura"]["text"])
    return clip(DESC_SITE)


def head(title, desc, url, prefix, og_type="website", extra_ld=None, robots="index,follow"):
    ld = [{
        "@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": SITE + "/",
        "inLanguage": "it-IT", "description": DESC_SITE,
        "author": {"@type": "Person", "name": AUTHOR, "url": SITE + "/chi-sono.html"},
    }]
    if extra_ld:
        ld.append(extra_ld)
    ld_txt = json.dumps(ld if len(ld) > 1 else ld[0], ensure_ascii=False).replace("</", "<\\/")
    canon = (f'<link rel="canonical" href="{e(url)}">\n<link rel="alternate" hreflang="it" href="{e(url)}">') if url else ""
    ogurl = f'<meta property="og:url" content="{e(url)}">\n' if url else ""
    return f"""<!--seo-->
<meta name="description" content="{e(desc)}">
<meta name="keywords" content="{e(KEYWORDS)}">
<meta name="author" content="{AUTHOR}">
<meta name="robots" content="{robots}">
{canon}
<meta property="og:site_name" content="{NAME}">
<meta property="og:locale" content="it_IT">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
{ogurl}<meta property="og:image" content="{SITE}/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{SITE}/assets/og.png">
<link rel="sitemap" type="application/xml" href="{SITE}/sitemap.xml">
<script type="application/ld+json">{ld_txt}</script>
<script src="{SITE}/assets/consent.js" defer></script>
<!--/seo-->"""


def page(title, desc, url, prefix, body, nav_current, extra_ld=None, og_type="website", bar=""):
    p = prefix
    cur_key = nav_current if isinstance(nav_current, str) else ("home" if nav_current else "")
    return f"""<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<link rel="icon" href="{ICON}">
{head(title, desc, url, p, og_type, extra_ld)}
<link rel="stylesheet" href="{p}assets/style.css">
<link rel="stylesheet" href="{p}assets/radar2.css">
</head>
<body class="v-b">
<header class="top"><div class="wrap">
  <a class="brand" href="{p}index.html">Radar<span>.</span> Vino Cibo Olio</a>
  <nav class="nav">{nav_links(p, cur_key)}</nav>
</div></header>
<main id="main">
{body}
</main>
<footer><div class="wrap">
  <div><a class="brand" href="{p}index.html">Radar<span style="color:var(--accent)">.</span> Vino Cibo Olio</a>
  <p>Settimanale indipendente a cura di Emiliano De Venuti. Fonti pubbliche: istituti di statistica, associazioni, osservatori e stampa di settore. Dove la fonte è secondaria è indicato. I dati provvisori possono essere rivisti.</p></div>
  <div><div class="lab" style="color:#9a9a96">Esplora</div><p><a href="{p}index.html">Questa settimana</a><br><a href="{p}osservatorio-generazioni.html">Osservatorio generazioni</a><br><a href="{p}cantina.html">La cantina del lunedì</a><br><a href="{p}il-comportamento.html">Il Comportamento</a><br><a href="{p}letture/index.html">Letture</a><br><a href="{p}index.html#archivio">Archivio</a><br><a href="{p}chi-sono.html">Chi sono</a></p></div>
  <div><div class="lab" style="color:#9a9a96">Legal</div><p><a href="{p}privacy.html">Privacy</a><br>emilianodevenuti.it © {datetime_year()}</p></div>
</div></footer>
<div class="bar"><div class="wrap"><span><b>Ogni lunedì</b> <span class="opt">· {e(bar)}</span></span><a href="{p}index.html#archivio">Archivio →</a></div></div>
<script src="{p}assets/app.js"></script>
</body>
</html>
"""


_YEAR = ["2026"]


def nav_links(p, cur_key=""):
    items = [("home", "index.html", "Questa settimana", ""), ("gen", "osservatorio-generazioni.html", "Generazioni", ""),
             ("cantina", "cantina.html", "La cantina", ""), ("comp", "il-comportamento.html", "Il Comportamento", "opt"),
             ("arch", "index.html#archivio", "Archivio", "opt"), ("chi", "chi-sono.html", "Chi sono", "opt")]
    out = []
    for k, href, lbl, cls in items:
        a = ' aria-current="page"' if k == cur_key else ""
        c = f' class="{cls}"' if cls else ""
        out.append(f'<a href="{p}{href}"{c}{a}>{lbl}</a>')
    return "".join(out)


def datetime_year():
    return _YEAR[0]


LEVE = [("salute", "Salute e benessere"), ("tempo", "Tempo e stile di vita"), ("digitale", "Comunicazione e digitale"),
        ("valore", "Prezzi e valore"), ("socialita", "Socialità ed esperienze")]
LEVE_DESC = {
    "salute": "Si beve e si mangia pensando di più a come si sta.",
    "tempo": "Meno tempo, ritmi diversi, occasioni nuove.",
    "digitale": "Si scopre, si sceglie e si compra passando dallo schermo.",
    "valore": "Si spende con più attenzione e si cerca il senso di quello che si paga.",
    "socialita": "Conta il momento condiviso più del prodotto in sé.",
}


def rich(text):
    """Testo con **grassetto**: escape HTML e poi grassetto."""
    out = []
    for par in re.split(r"\n\s*\n", (text or "").strip()):
        par = e(par.strip())
        par = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", par)
        if par:
            out.append(f"<p>{par}</p>")
    return "".join(out)


def plain(text):
    return re.sub(r"\*\*(.+?)\*\*", r"\1", text or "")


def leve_html(active, prefix):
    active = set(active or [])
    chips = "".join(f'<li class="leva{" on" if k in active else ""}">{e(lbl)}</li>' for k, lbl in LEVE)
    return (f'<div class="leve"><div class="lab">Le leve del cambiamento</div><ul>{chips}</ul>'
            f'<a class="more" href="{prefix}il-comportamento.html">Cos\'è Il Comportamento →</a></div>')


def render_issue(it, issues, prefix):
    h = []
    c = it.get("comportamento") or {}
    title = c.get("title") or "I numeri della settimana su vino, cibo, olio e turismo del gusto."
    sub = c.get("sottotitolo") or "Ogni lunedì i numeri del mercato e la lettura di come cambia chi compra. Ogni dato con fonte e link."
    h.append('<section class="hero"><div class="wrap">')
    h.append(f'<div class="kick"><span class="pill">Il Comportamento · N. {e(it["number"])}</span><span class="lab">{e(fmt(it["date"]))} · settimana {e(it["window"])}</span></div>')
    h.append(f'<h1>{e(title)}</h1>')
    h.append(f'<p class="sub">{e(sub)}</p>')
    h.append(f'<div class="by">A cura di <b>{AUTHOR}</b></div>')
    h.append('</div></section>')

    if c:
        body = c.get("paragrafo") or c.get("intro") or ""
        h.append('<div class="wrap"><section class="comp" id="comportamento"><div class="lab">Il Comportamento della settimana</div>'
                 f'<div class="ctext">{rich(body)}<div class="sign">{AUTHOR}{DRAFT if c.get("draft") else ""}</div>'
                 '<p class="cnote">I numeri citati sono qui sotto, nelle prove, con fonte e link.</p></div>'
                 f'{leve_html(c.get("leve"), prefix)}</section></div>')
        if c.get("settori"):
            h.append('<div class="wrap"><section class="focus" id="focus"><div class="fhead"><div class="lab">Cosa cambia, settore per settore</div></div><div class="fgrid">')
            for x in c.get("settori", []):
                h.append(f'<article class="fcard" style="--sc:var(--c-{e(x.get("key"))})"><h3>{e(x.get("title"))}</h3><div class="lab">Cosa cambia</div><p>{e(x.get("cambia"))}</p>'
                         f'<div class="lab">L’opportunità</div><p class="op">{e(x.get("opportunita"))}</p></article>')
            h.append("</div></section></div>")

    gb = it.get("generazioni_box") or {}
    for k in ("vino", "ristorante"):
        g = gb.get(k)
        if not g:
            continue
        lab = "Consumo di vino" if k == "vino" else "Fuori casa"
        h.append(f'<div class="wrap"><section class="gens gens-{k}"><div class="ghead"><div class="lab">{lab} · per generazione</div><h2>{e(g.get("title"))}</h2>'
                 + (f'<p>{e(g["intro"])}</p>' if g.get("intro") else "") + '</div><div class="ggrid">')
        for cd in g.get("cards", []):
            yrs = gen_years(cd.get("gen"), int(it["date"][:4]))
            h.append(f'<article class="gcard"><h3>{e(cd.get("gen"))}</h3>' + (f'<div class="gyears">{e(yrs)}</div>' if yrs else ""))
            if cd.get("take"):
                h.append(f'<p class="take">{e(cd["take"])}</p>')
            h.append("<dl>")
            for r in cd.get("rows", []):
                k_, v_, info = row(r)
                cls = ("nd " if v_ == "n.d." else "") + ("nw" if len(str(v_ or "")) <= 12 else "")
                tip = f' title="{e(info)}"' if info else ""
                h.append(f'<div class="{cls.strip()}"{tip}><dt>{e(k_)}</dt><dd>{e(v_)}</dd></div>')
            h.append("</dl>")
            infos = [(row(r)[0], row(r)[2]) for r in cd.get("rows", []) if row(r)[2]]
            if infos:
                h.append('<details class="why"><summary>Cosa significano i dati</summary><ul>'
                         + "".join(f"<li><b>{e(k_)}</b>: {e(i_)}</li>" for k_, i_ in infos) + "</ul></details>")
            h.append("</article>")
        h.append("</div>")
        if g.get("note"):
            h.append(f'<p class="gnote">{e(g["note"])}</p>')
        h.append(f'<p class="gnote">{e(GEN_NOTE)}</p>')
        src = " · ".join(link(s.get("url"), s.get("source")) for s in g.get("sources", []))
        upd = f' · <span>ultimo controllo {e(fmt(g["updated"]))}</span>' if g.get("updated") else ""
        h.append(f'<div class="gsrc">Fonti: {src}{upd}</div></section></div>')

    h.append('<div class="wrap"><section class="proofs" id="prove"><div class="lab">Le prove</div><h2>I numeri della settimana</h2>'
             '<p class="psub">Ogni dato con fonte, periodo e link. Tocca un settore per aprirlo.</p></section></div>')

    if it.get("summary"):
        h.append('<div class="wrap"><section class="summary"><div class="lab">In sintesi</div><ul>')
        h += [f"<li>{e(s)}</li>" for s in it["summary"]]
        h.append("</ul></section></div>")

    if it.get("highlights"):
        h.append('<div class="wrap"><div class="nums">')
        for n in it["highlights"]:
            h.append(f'<div class="num"><div class="n">{e(n.get("name"))}</div><div class="v">{e(n.get("value"))}</div>'
                     + (f'<div class="l">{e(n["detail"])}</div>' if n.get("detail") else "")
                     + why(n.get("why"))
                     + f'<div class="s">{link(n.get("url"), n.get("source"))}</div></div>')
        h.append("</div></div>")

    if it.get("lettura"):
        L = it["lettura"]
        h.append(f'<div class="wrap"><section class="read"><div class="lab">La lettura dei mercati</div><div><h2>{e(L.get("title"))}</h2><p>{e(L.get("text"))}</p>'
                 f'<div class="sign">{AUTHOR}{DRAFT if L.get("draft") else ""}</div></div></section></div>')

    secs = it.get("sections", [])
    h.append('<div class="wrap"><nav class="toc" aria-label="Sezioni">')
    for i, s in enumerate(secs):
        h.append(f'<a href="#s-{e(s.get("key") or i)}">{e(s.get("title"))}</a>')
    h.append("</nav>")
    for i, s in enumerate(secs):
        key = s.get("key") or str(i)
        n_items = len(s.get("items") or [])
        cnt = f"{n_items} dat{'o' if n_items == 1 else 'i'}" if n_items else "nessuna novità"
        h.append(f'<details class="secd" id="s-{e(key)}" style="--sc:var(--c-{e(s.get("key") or "export")})">'
                 f'<summary><span class="no">{no(i)}</span><h3>{e(s.get("title"))}</h3><span class="cnt">{cnt}</span></summary><div class="secb">')
        if s.get("abstract"):
            h.append(f'<p class="abs">{e(s["abstract"])}</p>')
        if s.get("none"):
            h.append(f'<p class="none">{e(s["none"])}</p>')
        if s.get("items"):
            h.append('<ul class="items">')
            for x in s["items"]:
                num = f'<div class="inum">{e(x["num"])}</div>' if x.get("num") else ""
                h.append(f'<li>{num}<div class="t">{e(x.get("text"))}</div>{why(x.get("why"))}<div class="src">{link(x.get("url"), x.get("source"))}</div></li>')
            h.append("</ul>")
        if s.get("interpretation"):
            h.append(f'<p class="abs interp">{e(s["interpretation"])}</p>')
        h.append("</div></details>")
    h.append("</div>")

    h.append('<div class="wrap"><section class="arch" id="archivio"><h2>Archivio</h2><ol>')
    for x in issues:
        xt = (x.get("comportamento") or {}).get("title") or x["window"]
        h.append(f'<li><a href="{prefix}numeri/{e(x["id"])}.html"><span class="t">N. {e(x["number"])} · {e(fmt(x["date"]))}</span><span class="w">{e(xt)}</span></a></li>')
    h.append("</ol></section></div>")
    return "\n".join(h)


def article_ld(it, url, title, desc):
    return {
        "@context": "https://schema.org", "@type": "NewsArticle",
        "headline": title[:110], "description": desc, "url": url,
        "mainEntityOfPage": url, "inLanguage": "it-IT",
        "datePublished": it["date"], "dateModified": (it.get("generazioni_box", {}).get("vino", {}) or {}).get("updated", it["date"]),
        "author": {"@type": "Person", "name": AUTHOR, "url": SITE + "/chi-sono.html"},
        "publisher": {"@type": "Person", "name": AUTHOR},
        "image": SITE + "/assets/og.png",
        "isPartOf": {"@type": "Periodical", "name": NAME, "url": SITE + "/"},
        "keywords": KEYWORDS,
    }


def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full) or ROOT, exist_ok=True)
    old = open(full, encoding="utf-8").read() if os.path.exists(full) else None
    if old != text:
        with open(full, "w", encoding="utf-8") as f:
            f.write(text)
        print("scritto", path)


def inject_head(path, title, desc, url, robots="index,follow"):
    full = os.path.join(ROOT, path)
    if not os.path.exists(full):
        return
    s = open(full, encoding="utf-8").read()
    s = re.sub(r"<!--seo-->.*?<!--/seo-->\n?", "", s, flags=re.S)
    s = re.sub(r'<meta (name="description"|property="og:[a-z]+")[^>]*>\n?', "", s)
    block = head(title, desc, url, "", robots=robots) + "\n"
    s = s.replace('<link rel="stylesheet"', block + '<link rel="stylesheet"', 1)
    write(path, s)


def render_blocks(blocks):
    out = []
    for b in blocks:
        if b.get("h"):
            out.append(f"<h2>{e(b['h'])}</h2>")
        if b.get("p"):
            out.append(rich(b["p"]))
        if b.get("ul"):
            out.append("<ul>" + "".join(f"<li>{rich(x)[3:-4]}</li>" for x in b["ul"]) + "</ul>")
    return "".join(out)


def build_static_pages(issues):
    letture = []
    lp = os.path.join(ROOT, "data", "letture.json")
    if os.path.exists(lp):
        letture = json.load(open(lp, encoding="utf-8"))
    letture.sort(key=lambda x: x.get("date", ""), reverse=True)
    bar = f"N. {issues[0]['number']} · {issues[0]['window']}" if issues else ""

    # Pagina manifesto
    prosecco = next((x for x in letture if x["slug"] == "perche-tutti-dicono-prosecco"), None)
    leve = "".join(f'<li><b>{e(lbl)}</b><span>{e(LEVE_DESC[k])}</span></li>' for k, lbl in LEVE)
    link_p = (f'<p><a class="more" href="letture/{prosecco["slug"]}.html">Leggi: {e(prosecco["title"])} →</a></p>' if prosecco else "")
    body = f"""<section class="hero"><div class="wrap"><div class="kick"><span class="pill">Il Comportamento</span></div>
<h1>Come cambia chi compra, quando cambia la società.</h1>
<p class="sub">Ogni lunedì leggo i numeri di vino, cibo, olio e turismo del gusto per capire una cosa sola: come cambia il comportamento delle persone, e perché.</p>
<div class="by">di <b>{AUTHOR}</b></div></div></section>
<div class="wrap"><article class="essay">
<h2>I numeri veri li fanno le persone normali</h2>
<p>Chi lavora nel vino parla di vitigni, territori e metodi. Chi lo beve sceglie per gusto, occasione e prezzo. I dati lo dicono chiaramente: per la maggior parte delle generazioni il vino preferito è il Prosecco. Per questo ogni mia lettura parte da come compra e da cosa immagina la persona comune, non da come ragiona il settore.</p>
{link_p}
<h2>Le 5 leve del cambiamento</h2>
<p>Ogni settimana segno quali sono in gioco. Sono il filo che lega i numeri alla vita di tutti i giorni.</p>
<ul class="levelist">{leve}</ul>
<h2>Come leggo i dati</h2>
<ul>
<li>Ogni cambiamento è un'evoluzione a cui chi produce può adattarsi, mai solo una crisi.</li>
<li>Ogni numero ha fonte, periodo e area. Se un dato non c'è, lo scrivo.</li>
<li>Parto da chi compra, non da chi produce.</li>
<li>Poche parole, chiare: si capisce al primo sguardo.</li>
</ul>
<p><a class="more" href="index.html#comportamento">Leggi Il Comportamento di questa settimana →</a></p>
</article></div>"""
    ttl = "Il Comportamento — come cambiano i consumi quando cambia la società · Emiliano De Venuti"
    dsc = ("Il Comportamento: la lettura settimanale di Emiliano De Venuti su come cambia il consumatore di vino, cibo e olio "
           "in funzione del cambiamento sociale. Le 5 leve, il metodo, i numeri con fonte.")
    write("il-comportamento.html", page(ttl, dsc, SITE + "/il-comportamento.html", "", body, "comp", None, "website", bar))

    # Letture: elenco
    items = "".join(f'<li><a href="{x["slug"]}.html"><span class="t">{e(x["title"])}</span>'
                    f'<span class="w">{e(x.get("subtitle", ""))} · {e(fmt(x["date"]))} · {x.get("minutes", 2)} min</span></a></li>' for x in letture)
    body = f"""<section class="hero"><div class="wrap"><div class="kick"><span class="pill">Letture</span></div>
<h1>Le letture che non scadono.</h1>
<p class="sub">Approfondimenti brevi per capire i comportamenti che stanno sotto ai numeri di ogni settimana.</p>
<div class="by">di <b>{AUTHOR}</b></div></div></section>
<div class="wrap"><section class="arch"><ol>{items}</ol></section></div>"""
    write("letture/index.html", page("Letture — Il Comportamento · Emiliano De Venuti",
                                     "Approfondimenti di Emiliano De Venuti sul comportamento del consumatore di vino, cibo e olio.",
                                     SITE + "/letture/index.html", "../", body, "letture", None, "website", bar))

    # Letture: singole pagine
    for x in letture:
        url = f"{SITE}/letture/{x['slug']}.html"
        src = " · ".join(link(s.get("url"), s.get("source")) for s in x.get("sources", []))
        body = f"""<section class="hero"><div class="wrap"><div class="kick"><span class="pill">Letture</span><span class="lab">{e(fmt(x["date"]))} · {x.get("minutes", 2)} minuti</span></div>
<h1>{e(x["title"])}</h1>
<p class="sub">{e(x.get("subtitle", ""))}</p>
<div class="by">Una lettura di <b>{AUTHOR}</b></div></div></section>
<div class="wrap"><article class="essay">{render_blocks(x.get("blocks", []))}
<div class="sign">{AUTHOR}</div>
<p class="gsrc">Fonti: {src}</p>
<p><a class="more" href="../il-comportamento.html">Cos'è Il Comportamento →</a></p></article></div>"""
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": x["title"], "description": x.get("description", ""),
              "url": url, "mainEntityOfPage": url, "inLanguage": "it-IT", "datePublished": x["date"],
              "author": {"@type": "Person", "name": AUTHOR, "url": SITE + "/chi-sono.html"},
              "publisher": {"@type": "Person", "name": AUTHOR}, "image": SITE + "/assets/og.png"}
        write(f"letture/{x['slug']}.html", page(f"{x['title']} — {x.get('subtitle', '')} · Emiliano De Venuti",
                                                 x.get("description", x.get("subtitle", "")), url, "../", body, "letture", ld, "article", bar))
    return letture


def fix_nav(path):
    full = os.path.join(ROOT, path)
    if not os.path.exists(full):
        return
    s = open(full, encoding="utf-8").read()
    s2 = re.sub(r'<nav class="nav">.*?</nav>', '<nav class="nav">' + nav_links("", "chi" if path == "chi-sono.html" else "") + "</nav>", s, count=1, flags=re.S)
    if s2 != s:
        write(path, s2)


# ---------------------------------------------------------------------------
# Nuova home (26/11/2026): lettura in grande + 3 numeri da raccontare,
# il consiglio (etichetta della settimana), gli 8 segnali, accessi.
# Pagina Osservatorio generazioni. Solo se il numero contiene "segnali" /
# "osservatorio": i numeri vecchi restano con il layout precedente.
# ---------------------------------------------------------------------------
SEG_COL = {"vino": "var(--c-vino)", "export": "var(--c-export)", "fuoricasa": "var(--c-cibo)", "trend": "var(--wine)",
           "spesa": "var(--red)", "cibo": "var(--c-cibo)", "olio": "var(--c-olio)", "turismo": "var(--c-turismo)",
           "generazioni": "var(--c-generazioni)"}
TREND = {"su": ("up", "↑ sale"), "giu": ("dn", "↓ scende"), "stabile": ("eq", "→ stabile")}
TIPO_VINO = {"bollicina": "Bollicina", "bianco": "Bianco", "rosso": "Rosso"}

RADAR2_CSS = """/* Radar · home e Osservatorio (generato da build.py) */
.r2-kick{font-size:12px;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:var(--muted)}
.r2-top{padding:40px 0 0}
.r2-big{background:var(--red);color:#fff;border-radius:6px;padding:clamp(24px,4vw,48px);display:grid;grid-template-columns:1.35fr 1fr;gap:clamp(24px,4vw,56px);margin-top:14px}
.r2-big .r2-kick{color:rgba(255,255,255,.85)}
.r2-big h1{font-family:var(--f-brand);font-weight:800;font-size:clamp(32px,4.6vw,58px);line-height:1;letter-spacing:-.03em;margin:14px 0 18px;color:#fff}
.r2-big p{font-size:18px;line-height:1.55;margin:0 0 16px;max-width:56ch}
.r2-big .r2-sig{font-size:14px;opacity:.9}.r2-big .r2-sig b{font-weight:700}
.r2-more{display:inline-block;margin-top:18px;background:#fff;color:var(--ink);text-decoration:none;font-weight:600;font-size:14px;padding:10px 18px;border-radius:999px}
.r2-k3{display:grid;gap:12px;align-content:start}
.r2-k3 .r2-kk{font-size:12px;font-weight:600;letter-spacing:.16em;text-transform:uppercase;opacity:.85}
.r2-k3>.r2-ki{border-top:2px solid rgba(255,255,255,.55);padding-top:10px}
.r2-k3 .r2-tg{font-size:11px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;opacity:.85;margin-bottom:4px}
.r2-k3 .r2-n{font-family:var(--f-brand);font-weight:800;font-size:clamp(34px,4vw,48px);line-height:1;letter-spacing:-.02em}
.r2-k3 .r2-l{font-size:14px;line-height:1.35;margin-top:6px;opacity:.95}
.r2-k3 .r2-sr{font-size:11px;opacity:.8;margin-top:4px}.r2-k3 .r2-sr a{color:#fff}
.r2-wine{margin-top:20px;border:1px solid var(--line);border-radius:6px;padding:clamp(22px,3.5vw,40px);background:#fff}
.r2-pill{display:inline-block;font-size:11px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;background:var(--ink);color:#fff;border-radius:999px;padding:5px 11px;margin-left:8px;vertical-align:1px}
.r2-wine h2{font-family:var(--f-brand);font-weight:800;font-size:clamp(26px,3.2vw,40px);line-height:1.05;letter-spacing:-.02em;margin:14px 0 4px}
.r2-wine .r2-pr{font-size:14px;font-weight:600;color:var(--wine);letter-spacing:.02em;margin-bottom:16px}
.r2-wine p{font-size:18px;line-height:1.6;margin:0 0 14px;max-width:68ch}
.r2-wine p.r2-em{font-family:var(--f-brand);font-weight:700;font-size:21px;line-height:1.35}
.r2-wine .r2-sig{font-size:14px;color:var(--muted)}.r2-wine .r2-sig b{color:var(--ink)}
.r2-perche{margin:4px 0 14px;font-size:15px;line-height:1.5;border-left:3px solid var(--red);padding-left:12px;max-width:68ch}.r2-perche span{display:block;font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--red);margin-bottom:2px}\n.r2-cant{color:var(--ink);font-weight:600;text-decoration:none;white-space:nowrap}
.r2-h{display:flex;justify-content:space-between;align-items:end;gap:16px;margin:56px 0 16px;flex-wrap:wrap}
.r2-h h2{font-family:var(--f-brand);font-weight:800;font-size:clamp(26px,3vw,36px);letter-spacing:-.02em;line-height:1.08;margin:6px 0 0}
.r2-leg{font-size:13px;color:var(--muted)}
.r2-g8{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.r2-t{border:1px solid var(--line);border-top:5px solid var(--c);border-radius:6px;padding:18px 18px 16px;display:flex;flex-direction:column;background:#fff;min-height:270px}
.r2-t .r2-hd{display:flex;justify-content:space-between;align-items:flex-start;gap:8px;line-height:1.3;font-size:12px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--c)}
.r2-tr{font-size:12px;font-weight:600;letter-spacing:.04em;text-transform:none;border-radius:999px;padding:3px 9px;color:#fff;background:#6b6b68;white-space:nowrap}
.r2-tr.up{background:#00a85a}.r2-tr.dn{background:#a72a35}
.r2-t .r2-n{font-family:var(--f-brand);font-weight:800;font-size:clamp(30px,3vw,40px);line-height:1;letter-spacing:-.02em;margin:16px 0 4px;overflow-wrap:anywhere}
.r2-t .r2-u{font-size:13px;color:var(--muted);line-height:1.35}
.r2-t h3{font-family:var(--f-brand);font-weight:800;font-size:19px;line-height:1.15;letter-spacing:-.01em;margin:14px 0 8px}
.r2-t p{font-size:15px;line-height:1.45;margin:0;color:#3a3a37}
.r2-t .r2-ft{margin-top:auto;padding-top:14px;display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;font-size:12px;color:var(--muted)}
.r2-t .r2-ft a{color:var(--ink);font-weight:600;text-decoration:none;white-space:nowrap}
.r2-strip{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:40px 0 8px}
.r2-strip>a{display:block;border:1px solid var(--line);border-radius:6px;padding:18px;text-decoration:none;color:var(--ink)}
.r2-strip b{display:block;font-family:var(--f-brand);font-size:18px;margin-bottom:4px}
.r2-strip span{font-size:14px;color:var(--muted)}
.r2-oh{padding:44px 0 8px}.r2-oh h1{font-family:var(--f-brand);font-weight:800;font-size:clamp(40px,6vw,72px);line-height:.98;letter-spacing:-.035em;margin:12px 0 14px}
.r2-oh p{font-size:19px;max-width:60ch;margin:0;color:#3a3a37}
.r2-os{margin-top:56px}.r2-os h2{font-family:var(--f-brand);font-weight:800;font-size:clamp(26px,3vw,36px);letter-spacing:-.02em;line-height:1.08;margin:6px 0 10px}
.r2-sub{color:var(--muted);font-size:15px;margin:0 0 18px;max-width:70ch}
.r2-wow{background:var(--red);color:#fff;border-radius:6px;padding:clamp(24px,4vw,48px);display:grid;grid-template-columns:1fr 1.1fr;gap:clamp(24px,4vw,56px);margin-top:14px}
.r2-wow .r2-kick{color:rgba(255,255,255,.85)}.r2-wow h2{color:#fff;font-family:var(--f-brand);font-weight:800;font-size:clamp(30px,4vw,50px);line-height:1;letter-spacing:-.02em;margin:12px 0 16px}
.r2-wow p{font-size:17px;line-height:1.55;margin:0 0 12px}.r2-wow .r2-src{font-size:12px;opacity:.85}.r2-wow .r2-src a{color:#fff}
.r2-bars{display:grid;gap:14px;align-content:center}
.r2-bar{display:grid;grid-template-columns:96px 1fr 64px;align-items:center;gap:12px;font-size:14px;font-weight:600}
.r2-bar .r2-trk{height:30px;background:rgba(255,255,255,.22);border-radius:4px;overflow:hidden}
.r2-bar .r2-fi{height:100%;background:#fff;border-radius:4px}.r2-bar.hl .r2-fi{background:#1d1d1b}
.r2-bar b{font-family:var(--f-brand);font-size:24px;font-weight:800;text-align:right}
.r2-ids{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.r2-id{border:1px solid var(--line);border-top:5px solid var(--c);border-radius:6px;padding:18px;display:flex;flex-direction:column}
.r2-id h3{font-family:var(--f-brand);font-weight:800;font-size:26px;letter-spacing:-.02em;margin:0;text-transform:none}
.r2-id .r2-yr{font-size:12px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin:4px 0 12px}
.r2-id .r2-tk{font-size:15px;line-height:1.4;font-weight:600;margin:0 0 12px;min-height:3.9em}
.r2-id dl{margin:0;border-top:1px solid var(--line)}
.r2-id .r2-r{display:flex;justify-content:space-between;gap:10px;padding:9px 0;border-bottom:1px solid var(--line);font-size:13.5px;line-height:1.3}
.r2-id .r2-r dt{color:#3a3a37}.r2-id .r2-r dd{margin:0;font-family:var(--f-brand);font-weight:800;font-size:17px;white-space:nowrap}
.r2-id .r2-r dd.nd{color:#b0b0ab;font-family:var(--f);font-weight:500;font-size:13px}
.r2-id .r2-sg{margin-top:auto;padding-top:14px}.r2-id .r2-sg span{display:block;font-size:11px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--c);margin-bottom:4px}
.r2-id .r2-sg p{margin:0;font-size:14px;line-height:1.4}
.r2-vs{display:grid;grid-template-columns:1fr 1fr 1.2fr;gap:14px}
.r2-vs .r2-c{border:1px solid var(--line);border-radius:6px;padding:22px}
.r2-vs .r2-g{font-size:12px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--c)}
.r2-vs .r2-c .r2-n{font-family:var(--f-brand);font-weight:800;font-size:clamp(40px,5vw,60px);line-height:1;letter-spacing:-.03em;margin:10px 0 6px}
.r2-vs .r2-c p{margin:0;font-size:14px;color:#3a3a37}
.r2-vs .r2-rd{background:var(--grey);border-radius:6px;padding:22px}.r2-vs .r2-rd h3{font-family:var(--f-brand);font-weight:800;font-size:20px;margin:0 0 8px}.r2-vs .r2-rd p{margin:0;font-size:15px;line-height:1.5}
.r2-tm{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.r2-tm .r2-x{border:1px solid var(--line);border-radius:6px;padding:18px}
.r2-tm .r2-x.on{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink)}
.r2-tm .r2-st{font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}
.r2-tm .on .r2-st{color:var(--red)}
.r2-tm h3{font-family:var(--f-brand);font-weight:800;font-size:19px;margin:8px 0;line-height:1.15}
.r2-tm .r2-n{font-family:var(--f-brand);font-weight:800;font-size:30px;line-height:1;letter-spacing:-.02em}
.r2-tm p{margin:6px 0 0;font-size:14px;color:#3a3a37;line-height:1.4}
.r2-meth{margin:56px 0;font-size:13px;color:var(--muted);line-height:1.55;border-top:1px solid var(--line);padding-top:18px}
.r2-meth ul{padding-left:18px;margin:8px 0}.r2-meth a{color:inherit}
@media (max-width:980px){.r2-g8,.r2-ids{grid-template-columns:repeat(2,minmax(0,1fr))}.r2-big,.r2-wow{grid-template-columns:1fr}.r2-k3{grid-template-columns:repeat(3,1fr)}.r2-k3 .r2-kk{grid-column:1/-1}.r2-tm{grid-template-columns:repeat(2,1fr)}.r2-vs{grid-template-columns:1fr 1fr}.r2-vs .r2-rd{grid-column:1/-1}}
@media (max-width:620px){.r2-g8,.r2-ids,.r2-tm,.r2-vs,.r2-strip,.r2-k3{grid-template-columns:1fr}.r2-t,.r2-id .r2-tk{min-height:0}.r2-k3 .r2-n{font-size:34px}.r2-bar{grid-template-columns:84px 1fr 56px}}
"""


def _src(fonte, url):
    if url:
        return f'<a href="{e(url)}" target="_blank" rel="noopener">{e(fonte)}</a>'
    return e(fonte)


def etichetta_html(it, show_premi=False, prefix=""):
    w = it.get("etichetta")
    if not w:
        return ""
    tipo = TIPO_VINO.get(w.get("tipo", ""), "")
    pr = " · ".join(x for x in [w.get("produttore"), w.get("zona"), tipo] if x)
    paras = "".join(f"<p>{e(t)}</p>" for t in (w.get("testo") or []))
    perche = (f'<div class="r2-perche"><span>Perché l\'ho scelto questa settimana</span>{e(w["perche"])}</div>' if w.get("perche") else "")
    cant = f'<a class="r2-cant" href="{prefix}cantina.html">Tutti i vini del lunedì nella cantina →</a>'
    return (f'<section class="r2-wine"><div class="r2-kick">Il mio consiglio · L\'etichetta della settimana<span class="r2-pill">In trend</span></div>'
            f'<h2>{e(w.get("nome"))}</h2><div class="r2-pr">{e(pr)}</div>'
            + (f'<p class="r2-em">{e(w["frase"])}</p>' if w.get("frase") else "")
            + paras + perche + f'<div class="r2-sig">Il consiglio di <b>{AUTHOR}</b> · {cant}</div></section>')


def render_home(it, issues):
    c = it.get("comportamento") or {}
    pid = f'numeri/{it["id"]}.html'
    h = ['<div class="wrap"><section class="r2-top">'
         f'<div class="r2-kick">N. {e(it["number"])} · {e(fmt(it["date"]))} · settimana {e(it["window"])} · ogni lunedì</div>']
    breve = it.get("lettura_breve") or [c.get("sottotitolo") or ""]
    k3 = ""
    if it.get("numeri_racconto"):
        k3 = '<div class="r2-k3"><div class="r2-kk">I numeri da raccontare</div>' + "".join(
            f'<div class="r2-ki"><div class="r2-tg">{e(x.get("tema"))}</div><div class="r2-n">{e(x.get("num"))}</div>'
            f'<div class="r2-l">{e(x.get("testo"))}</div><div class="r2-sr">{_src(x.get("fonte"), x.get("url"))}</div></div>'
            for x in it["numeri_racconto"][:3]) + "</div>"
    h.append(f'<div class="r2-big"><div><div class="r2-kick">La lettura della settimana · Il Comportamento</div>'
             f'<h1>{e(c.get("title") or "")}</h1>' + "".join(f"<p>{e(t)}</p>" for t in breve if t)
             + f'<div class="r2-sig">di <b>{AUTHOR}</b></div><a class="r2-more" href="{pid}#comportamento">Leggi tutta la lettura →</a></div>{k3}</div>')
    h.append(etichetta_html(it))
    h.append('<div class="r2-h"><div><div class="r2-kick">Gli 8 segnali</div><h2>Il mercato in un colpo d\'occhio</h2></div>'
             '<div class="r2-leg">Un numero, una lettura, una fonte. Tocca per approfondire.</div></div><section class="r2-g8">')
    for x in it.get("segnali", [])[:8]:
        cls, lbl = TREND.get(x.get("trend"), ("eq", "→ stabile"))
        col = SEG_COL.get(x.get("key"), "var(--ink)")
        sec = x.get("sezione")
        more = f'<a href="{pid}#s-{e(sec)}">Approfondisci →</a>' if sec else f'<a href="{pid}#prove">Approfondisci →</a>'
        h.append(f'<article class="r2-t" style="--c:{col}"><div class="r2-hd">{e(x.get("label"))}<span class="r2-tr {cls}">{lbl}</span></div>'
                 f'<div class="r2-n">{e(x.get("num"))}</div><div class="r2-u">{e(x.get("sotto"))}</div>'
                 f'<h3>{e(x.get("titolo"))}</h3><p>{e(x.get("frase"))}</p>'
                 f'<div class="r2-ft"><span>{_src(x.get("fonte"), x.get("url"))}</span>{more}</div></article>')
    h.append("</section>")
    n_dati = sum(len(s.get("items") or []) for s in it.get("sections", []))
    h.append(f'<section class="r2-strip"><a href="{pid}#prove"><b>Le prove →</b><span>Tutti i {n_dati} dati della settimana, con fonte, periodo e link.</span></a>'
             '<a href="osservatorio-generazioni.html"><b>Osservatorio generazioni →</b><span>Gen Z, Millennial, Gen X e Boomer a tavola: solo dati italiani, aggiornato ogni lunedì.</span></a>'
             '<a href="cantina.html"><b>La cantina del lunedì →</b><span>Tutti i vini che ho consigliato, da scegliere per momento, tipo e regione.</span></a></section>')
    h.append("</section></div>")
    h.append('<div class="wrap"><section class="arch" id="archivio"><h2>Archivio</h2><ol>')
    for x in issues:
        xt = (x.get("comportamento") or {}).get("title") or x["window"]
        h.append(f'<li><a href="numeri/{e(x["id"])}.html"><span class="t">N. {e(x["number"])} · {e(fmt(x["date"]))}</span><span class="w">{e(xt)}</span></a></li>')
    h.append("</ol></section></div>")
    return "\n".join(h)


def issue_body(it, issues, prefix):
    body = render_issue(it, issues, prefix)
    w = etichetta_html(it, prefix=prefix)
    if w:
        anchor = '<div class="wrap"><section class="proofs" id="prove">'
        body = body.replace(anchor, f'<div class="wrap">{w}</div>\n' + anchor, 1)
    return body


def build_osservatorio(issues):
    it = next((x for x in issues if x.get("osservatorio")), None)
    if not it:
        return None
    o = it["osservatorio"]
    year = int(it["date"][:4])
    bar = f"N. {issues[0]['number']} · {issues[0]['window']}"
    h = [f'<div class="wrap"><section class="r2-oh"><div class="r2-kick">Osservatorio · aggiornato al {e(fmt(o.get("aggiornato") or it["date"]))}</div>'
         f'<h1>{e(o.get("titolo") or "Le generazioni a tavola")}</h1><p>{e(o.get("sottotitolo") or "")}</p></section>']
    s = o.get("sorpresa")
    if s:
        mx = max([float(b.get("v") or 0) for b in s.get("barre", [])] or [1]) or 1
        bars = "".join(f'<div class="r2-bar{" hl" if i == 0 else ""}"><span>{e(b.get("gen"))}</span><div class="r2-trk"><div class="r2-fi" style="width:{round(float(b.get("v") or 0) / mx * 100)}%"></div></div><b>{e(b.get("label"))}</b></div>'
                       for i, b in enumerate(sorted(s.get("barre", []), key=lambda b: -float(b.get("v") or 0))))
        h.append(f'<section class="r2-wow"><div><div class="r2-kick">Il dato che sorprende</div><h2>{e(s.get("titolo"))}</h2>'
                 + "".join(f"<p>{e(t)}</p>" for t in s.get("testo", []))
                 + f'<div class="r2-src">{e(s.get("misura", ""))} · {_src(s.get("fonte"), s.get("url"))}</div></div><div class="r2-bars">{bars}</div></section>')
    if o.get("carte"):
        cols = {"Gen Z": "var(--c-generazioni)", "Millennial": "var(--wine)", "Gen X": "var(--c-turismo)", "Boomer": "var(--c-olio)"}
        h.append('<section class="r2-os"><div class="r2-kick">Carta d\'identità</div><h2>Quattro generazioni, gli stessi indicatori</h2>'
                 '<p class="r2-sub">Sempre gli stessi indicatori, per confrontare a colpo d\'occhio. Dove la fonte non pubblica il dato scriviamo n.d.: non lo stimiamo.</p><div class="r2-ids">')
        for cd in o["carte"]:
            g = cd.get("gen")
            rows = "".join(f'<div class="r2-r"><dt>{e(r.get("k"))}</dt><dd{" class=nd" if r.get("v") == "n.d." else ""}>{e(r.get("v"))}</dd></div>' for r in cd.get("righe", []))
            h.append(f'<article class="r2-id" style="--c:{cols.get(g, "var(--ink)")}"><h3>{e(g)}</h3><div class="r2-yr">{e(gen_years(g, year))}</div>'
                     f'<p class="r2-tk">{e(cd.get("take"))}</p><dl>{rows}</dl>'
                     + (f'<div class="r2-sg"><span>Il suo segno</span><p>{e(cd["segno"])}</p></div>' if cd.get("segno") else "") + "</article>")
        h.append("</div></section>")
    v = o.get("confronto")
    if v:
        cols = {"Gen Z": "var(--c-generazioni)", "Millennial": "var(--wine)", "Gen X": "var(--c-turismo)", "Boomer": "var(--c-olio)"}
        cc = "".join(f'<div class="r2-c" style="--c:{cols.get(x.get("gen"), "var(--ink)")}"><div class="r2-g">{e(x.get("gen"))}</div><div class="r2-n">{e(x.get("num"))}</div><p>{e(x.get("testo"))}</p></div>' for x in v.get("lati", [])[:2])
        h.append(f'<section class="r2-os"><div class="r2-kick">Generazioni a confronto · {e(v.get("tema"))}</div><h2>{e(v.get("titolo"))}</h2>'
                 f'<div class="r2-vs">{cc}<div class="r2-rd"><h3>La lettura</h3><p>{e(v.get("lettura"))}</p></div></div>'
                 f'<p class="r2-sub" style="margin-top:10px">{_src(v.get("fonte"), v.get("url"))}</p></section>')
    if o.get("temi"):
        tm = "".join(f'<div class="r2-x{" on" if x.get("attivo") else ""}"><div class="r2-st">{e(x.get("stato"))}</div><h3>{e(x.get("titolo"))}</h3><div class="r2-n">{e(x.get("num"))}</div><p>{e(x.get("testo"))}</p></div>' for x in o["temi"])
        h.append('<section class="r2-os"><div class="r2-kick">Tema del mese</div><h2>Un tema al mese, un numero per capirlo</h2>'
                 f'<p class="r2-sub">Ogni mese un approfondimento. Ogni lunedì, nel numero del Radar, l\'aggiornamento.</p><div class="r2-tm">{tm}</div></section>')
    fonti = "".join(f"<li>{_src(f.get('source'), f.get('url'))}</li>" for f in o.get("fonti", []))
    h.append(f'<section class="r2-meth"><b>Metodo e fonti.</b> {e(o.get("metodo", ""))} {e(GEN_NOTE)}<ul>{fonti}</ul></section></div>')
    ttl = "Osservatorio generazioni — Gen Z, Millennial, Gen X e Boomer a tavola in Italia · Radar"
    dsc = clip(o.get("sottotitolo") or "Come mangiano, bevono ed escono le generazioni in Italia: dati con fonte, aggiornati ogni lunedì.")
    write("osservatorio-generazioni.html", page(ttl, dsc, SITE + "/osservatorio-generazioni.html", "", "\n".join(h), "gen", None, "website", bar))
    return o.get("aggiornato") or it["date"]


# ---------------------------------------------------------------------------
# La cantina del lunedì (01/12/2026): storico dei vini consigliati ogni lunedì.
# Generata da "etichetta" di tutti i numeri. Mai riferimenti alle guide.
# ---------------------------------------------------------------------------
REGIONI = {"VDA": ("Valle d'Aosta", 0, 1), "TAA": ("Trentino-Alto Adige", 0, 3), "FVG": ("Friuli Venezia Giulia", 0, 4),
           "PIE": ("Piemonte", 1, 1), "LOM": ("Lombardia", 1, 2), "VEN": ("Veneto", 1, 3), "LIG": ("Liguria", 2, 1),
           "EMR": ("Emilia-Romagna", 2, 2), "MAR": ("Marche", 2, 3), "TOS": ("Toscana", 3, 2), "UMB": ("Umbria", 3, 3),
           "ABR": ("Abruzzo", 3, 4), "LAZ": ("Lazio", 4, 3), "MOL": ("Molise", 4, 4), "PUG": ("Puglia", 4, 5),
           "SAR": ("Sardegna", 5, 1), "CAM": ("Campania", 5, 4), "BAS": ("Basilicata", 5, 5), "CAL": ("Calabria", 6, 5),
           "SIC": ("Sicilia", 7, 4)}
TIPO_COL = {"bollicina": "#c9a227", "bianco": "#7fa34a", "rosso": "#a72a35"}
NEXT_TIPO = {"bollicina": "un bianco", "bianco": "un rosso", "rosso": "una bollicina"}
CANTINA_CSS = """
.ct-stats{display:flex;gap:28px;flex-wrap:wrap;margin:22px 0 0}.ct-stats div{border-top:2px solid var(--ink);padding-top:8px;min-width:90px}
.ct-stats b{display:block;font-family:var(--f-brand);font-weight:800;font-size:34px;line-height:1}.ct-stats span{font-size:13px;color:var(--muted)}
.ct-lay{display:grid;grid-template-columns:300px minmax(0,1fr);gap:28px;margin:40px 0 56px;align-items:start}
.ct-side{position:sticky;top:84px;display:grid;gap:22px}
.ct-box{border:1px solid var(--line);border-radius:6px;padding:16px}
.ct-box h4{margin:0 0 10px;font-size:12px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
.ct-chips{display:flex;flex-wrap:wrap;gap:6px}
.ct-chip{font:inherit;font-size:13px;border:1px solid var(--line);background:#fff;border-radius:999px;padding:6px 11px;cursor:pointer;color:var(--ink)}
.ct-chip.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.ct-pick{width:100%;font:inherit;font-weight:700;font-size:15px;background:var(--red);color:#fff;border:0;border-radius:999px;padding:12px;cursor:pointer}
.ct-map{display:grid;grid-template-columns:repeat(6,1fr);gap:4px}
.ct-reg{aspect-ratio:1;border-radius:4px;background:var(--grey);display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:10px;font-weight:700;color:#9a9a96}
.ct-reg.on{background:var(--wine);color:#fff;cursor:pointer}.ct-reg b{font-family:var(--f-brand);font-size:14px;line-height:1}
.ct-reg.sel{outline:2px solid var(--ink);outline-offset:1px}
.ct-note{font-size:12px;color:var(--muted);margin:8px 0 0}
.ct-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.ct-card{border:1px solid var(--line);border-top:6px solid var(--tc);border-radius:6px;padding:20px;display:flex;flex-direction:column;background:#fff}
.ct-card.hl{box-shadow:0 0 0 3px var(--red)}
.ct-top{display:flex;justify-content:space-between;gap:10px;font-size:12px}
.ct-tipo{font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--tc)}.ct-date{color:var(--muted)}
.ct-card h3{font-family:var(--f-brand);font-weight:800;font-size:24px;line-height:1.1;letter-spacing:-.02em;margin:12px 0 4px}
.ct-pr{font-size:13px;color:var(--wine);font-weight:600}
.ct-frase{font-family:var(--f-brand);font-weight:700;font-size:19px;line-height:1.35;margin:14px 0 10px}
.ct-card details{font-size:15px;line-height:1.55}.ct-card summary{cursor:pointer;font-weight:600;font-size:14px}
.ct-tags{display:flex;flex-wrap:wrap;gap:6px;margin:14px 0 0}.ct-tags span{font-size:12px;background:var(--grey);border-radius:999px;padding:4px 10px}
.ct-why{margin-top:14px;font-size:13.5px;line-height:1.45;color:#3a3a37;border-left:3px solid var(--red);padding-left:10px}
.ct-why span{display:block;font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--red)}
.ct-why em{display:block;font-style:normal;color:var(--muted);font-size:12px;margin-top:6px}
.ct-ft{margin-top:auto;padding-top:16px;display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;font-size:13px}
.ct-ft a{color:var(--ink);font-weight:600;text-decoration:none}.ct-try{display:flex;gap:6px;align-items:center;cursor:pointer}
.ct-sig{font-size:13px;color:var(--muted);margin-top:10px}.ct-sig b{color:var(--ink)}
.ct-empty{display:none;color:var(--muted)}
.ct-next{border:1px dashed var(--line);border-radius:6px;padding:20px;display:flex;flex-direction:column;justify-content:center;color:var(--muted);font-size:14px}
.ct-next b{font-family:var(--f-brand);font-size:20px;color:var(--ink)}
@media (max-width:900px){.ct-lay{grid-template-columns:1fr}.ct-side{position:static}.ct-grid{grid-template-columns:1fr}}
"""
CANTINA_JS = """(function(){var f={tipo:null,m:null,reg:null};var cards=[].slice.call(document.querySelectorAll('.ct-card'));
function apply(){var n=0;cards.forEach(function(c){var ok=(!f.tipo||c.dataset.tipo===f.tipo)&&(!f.m||c.dataset.m.split('|').indexOf(f.m)>=0)&&(!f.reg||c.dataset.reg===f.reg);c.style.display=ok?'':'none';if(ok)n++;});
var em=document.getElementById('ct-empty');if(em)em.style.display=n?'none':'block';}
document.querySelectorAll('.ct-chip').forEach(function(b){b.onclick=function(){var p=b.dataset.f.split(':'),k=p[0]==='m'?'m':'tipo',v=p.slice(1).join(':');
var on=f[k]===v;document.querySelectorAll('.ct-chip[data-f^="'+p[0]+':"]').forEach(function(x){x.classList.remove('on')});f[k]=on?null:v;if(!on)b.classList.add('on');apply();};});
document.querySelectorAll('.ct-reg.on').forEach(function(r){r.onclick=function(){var on=f.reg===r.dataset.reg;document.querySelectorAll('.ct-reg').forEach(function(x){x.classList.remove('sel')});f.reg=on?null:r.dataset.reg;if(!on)r.classList.add('sel');apply();};});
var pk=document.getElementById('ct-pick');if(pk)pk.onclick=function(){var vis=cards.filter(function(c){return c.style.display!=='none'});if(!vis.length)return;var c=vis[Math.floor(Math.random()*vis.length)];
cards.forEach(function(x){x.classList.remove('hl')});c.classList.add('hl');c.scrollIntoView({behavior:'smooth',block:'center'});};
cards.forEach(function(c){var cb=c.querySelector('.ct-try input'),k='radar_prova_'+c.dataset.id;if(!cb)return;try{cb.checked=localStorage.getItem(k)==='1'}catch(e){}
cb.onchange=function(){try{localStorage.setItem(k,cb.checked?'1':'0')}catch(e){}};});})();"""


def build_cantina(issues):
    wines = []
    for it in issues:
        w = it.get("etichetta")
        if w and w.get("nome"):
            wines.append((it, w))
    if not wines:
        return None
    cnt = {k: sum(1 for _, w in wines if w.get("tipo") == k) for k in TIPO_VINO}
    regs = {}
    for _, w in wines:
        if w.get("regione") in REGIONI:
            regs.setdefault(w["regione"], []).append(w)
    tiles = "".join(
        f'<div class="ct-reg{" on" if k in regs else ""}" style="grid-row:{r + 1};grid-column:{c + 1}" title="{e(n)}" data-reg="{k}"><span>{k}</span>'
        + (f"<b>{len(regs[k])}</b>" if k in regs else "") + "</div>" for k, (n, r, c) in REGIONI.items())
    moments = sorted({m for _, w in wines for m in (w.get("momenti") or [])})
    tchips = "".join(f'<button class="ct-chip" data-f="tipo:{k}">{v}</button>' for k, v in TIPO_VINO.items())
    mchips = "".join(f'<button class="ct-chip" data-f="m:{e(m)}">{e(m)}</button>' for m in moments)
    cards = []
    for it, w in wines:
        tipo = w.get("tipo", "")
        reg = REGIONI.get(w.get("regione"), ("",))[0]
        pr = " · ".join(x for x in [w.get("produttore"), w.get("zona"), reg] if x)
        title = (it.get("comportamento") or {}).get("title") or ""
        why = (f'<div class="ct-why"><span>Perché l\'ho scelto questa settimana</span>{e(w.get("perche"))}'
               + (f"<em>Dal Radar: {e(title)}</em>" if title else "") + "</div>") if w.get("perche") else ""
        cards.append(
            f'<article class="ct-card" data-tipo="{e(tipo)}" data-m="{e("|".join(w.get("momenti") or []))}" data-reg="{e(w.get("regione", ""))}" data-id="{e(it["id"])}" style="--tc:{TIPO_COL.get(tipo, "var(--ink)")}">'
            f'<div class="ct-top"><span class="ct-tipo">{e(TIPO_VINO.get(tipo, ""))}</span><span class="ct-date">Lunedì {e(fmt(it["date"]))} · N. {e(it["number"])}</span></div>'
            f'<h3>{e(w.get("nome"))}</h3><div class="ct-pr">{e(pr)}</div>'
            + (f'<p class="ct-frase">{e(w["frase"])}</p>' if w.get("frase") else "")
            + '<details><summary>Leggi il racconto</summary>' + "".join(f"<p>{e(t)}</p>" for t in (w.get("testo") or [])) + "</details>"
            + '<div class="ct-tags">' + "".join(f"<span>{e(m)}</span>" for m in (w.get("momenti") or [])) + "</div>"
            + why
            + f'<div class="ct-ft"><label class="ct-try"><input type="checkbox"> Da provare</label><a href="numeri/{e(it["id"])}.html">Il numero di quella settimana →</a></div>'
            f'<div class="ct-sig">Il consiglio di <b>{AUTHOR}</b></div></article>')
    nxt = NEXT_TIPO.get(wines[0][1].get("tipo"), "un nuovo vino")
    cards.append(f'<div class="ct-next"><b>Lunedì prossimo</b>Il prossimo vino in trend: {nxt}.</div>')
    bar = f"N. {issues[0]['number']} · {issues[0]['window']}"
    body = f"""<style>{CANTINA_CSS}</style><div class="wrap"><section class="r2-oh"><div class="r2-kick">Il mio consiglio · tutti i vini del lunedì</div><h1>La cantina del lunedì</h1>
<p>Ogni lunedì scelgo un vino che racconta come stiamo cambiando a tavola. Nasce dalle mie ricerche sui consumi della settimana e da quello che vedo cambiare nelle abitudini delle persone: è il vino giusto per il momento che stiamo vivendo. Qui li trovi tutti, settimana dopo settimana.</p>
<div class="ct-stats"><div><b>{len(wines)}</b><span>vini consigliati</span></div><div><b>{cnt.get("bollicina", 0)}</b><span>bollicine</span></div><div><b>{cnt.get("bianco", 0)}</b><span>bianchi</span></div><div><b>{cnt.get("rosso", 0)}</b><span>rossi</span></div><div><b>{len(regs)}</b><span>regioni</span></div></div></section>
<div class="ct-lay"><aside class="ct-side"><button class="ct-pick" id="ct-pick" type="button">Non so cosa bere: scegli tu ↻</button>
<div class="ct-box"><h4>Che vino cerchi</h4><div class="ct-chips">{tchips}</div></div>
<div class="ct-box"><h4>Per quale momento</h4><div class="ct-chips">{mchips}</div></div>
<div class="ct-box"><h4>La mappa della cantina</h4><div class="ct-map">{tiles}</div><p class="ct-note">Tocca una regione colorata per vedere i suoi vini. La mappa si riempie ogni lunedì.</p></div></aside>
<section><div class="ct-grid">{"".join(cards)}</div><p class="ct-empty" id="ct-empty">Nessun vino per questa scelta, per ora. Torna lunedì.</p></section></div></div>
<script>{CANTINA_JS}</script>"""
    ttl = "La cantina del lunedì — i vini da bere in trend scelti da Emiliano De Venuti · Radar"
    dsc = "Ogni lunedì un vino in trend, scelto e raccontato da Emiliano De Venuti: tutti i consigli da scegliere per momento, tipo e regione."
    write("cantina.html", page(ttl, dsc, SITE + "/cantina.html", "", body, "cantina", None, "website", bar))
    return wines[0][0]["date"]


def main():
    issues = json.load(open(os.path.join(ROOT, "data", "issues.json"), encoding="utf-8"))
    issues.sort(key=lambda i: (i.get("date", ""), i.get("number", 0)), reverse=True)
    if issues:
        _YEAR[0] = issues[0]["date"][:4]

    for it in issues:
        url = f"{SITE}/numeri/{it['id']}.html"
        title = issue_title(it)
        desc = issue_desc(it)
        body = issue_body(it, issues, "../")
        write(f"numeri/{it['id']}.html",
              page(title + " — Radar", desc, url, "../", body, False, article_ld(it, url, title, desc), "article",
                   f"N. {it['number']} · {it['window']}"))

    if issues:
        it = issues[0]
        body = render_home(it, issues) if it.get("segnali") else render_issue(it, issues, "")
        title = "Il Comportamento · Radar Vino Cibo Olio — come cambiano i consumi di vino, cibo e olio, ogni lunedì"
        write("index.html", page(title, DESC_SITE, SITE + "/", "", body, True,
                                 article_ld(it, f"{SITE}/numeri/{it['id']}.html", issue_title(it), issue_desc(it)),
                                 "website", f"N. {it['number']} · {it['window']}"))

    letture = build_static_pages(issues)
    write("assets/radar2.css", RADAR2_CSS)
    has_oss = build_osservatorio(issues)
    has_cant = build_cantina(issues)
    for pth in ("chi-sono.html", "privacy.html", "404.html"):
        fix_nav(pth)
    inject_head("chi-sono.html", "Chi sono — Emiliano De Venuti · Radar Vino Cibo Olio",
                "Emiliano De Venuti cura il Radar: ogni lunedì numeri e lettura del mercato di vino, cibo, olio d'oliva e turismo del gusto in Italia.",
                SITE + "/chi-sono.html")
    inject_head("privacy.html", "Privacy — Radar · Vino Cibo Olio",
                "Informativa privacy del sito Radar · Vino Cibo Olio di Emiliano De Venuti.", SITE + "/privacy.html")
    inject_head("404.html", "Pagina non trovata — Radar", DESC_SITE, None, robots="noindex,follow")

    urls = [(SITE + "/", issues[0]["date"] if issues else None, "1.0")]
    urls += [(f"{SITE}/numeri/{x['id']}.html", x["date"], "0.8") for x in issues]
    if has_cant:
        urls.append((SITE + "/cantina.html", has_cant, "0.9"))
    if has_oss:
        urls.append((SITE + "/osservatorio-generazioni.html", has_oss, "0.9"))
    urls += [(SITE + "/il-comportamento.html", None, "0.9"), (SITE + "/letture/index.html", letture[0]["date"] if letture else None, "0.7")]
    urls += [(f"{SITE}/letture/{x['slug']}.html", x["date"], "0.8") for x in letture]
    urls += [(SITE + "/chi-sono.html", None, "0.5"), (SITE + "/privacy.html", None, "0.2")]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d, p in urls:
        sm.append(f"  <url><loc>{e(u)}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + f"<priority>{p}</priority></url>")
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm) + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")


if __name__ == "__main__":
    main()
