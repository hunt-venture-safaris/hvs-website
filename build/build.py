"""Generate huntventuresafaris.com into ./site. Run: python3 build/build.py"""
import os, re, shutil, json, types, importlib, datetime, glob
from urllib.parse import quote
import markdown
from urllib.parse import quote
import hunt_stories
from data import AURIGA, AURIGA_TOURS, AURIGA_SEASONS, VIDEOS, VIDEO_PLAYLIST, SITE, COMPANY, HUNTS, INCLUDED, NOT_INCLUDED, PERMIT_NOTE, GUIDES, TEAM, GALLERY, MARKHOR_AUCTIONS
from urllib.parse import quote
import components as C
from i18n_extra import CHROME
from components import E, icon, picture, page, section, heading, cta_band, breadcrumb, breadcrumb_ld, wa_link

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site")
TODAY = datetime.date.today().isoformat()
PAGES = []  # (path, lang, alternates, noindex)


def write(path, html_text, lang="en", alternates=None, noindex=False):
    fp = os.path.join(OUT, path.strip("/"), "index.html") if not path.endswith(".html") else os.path.join(OUT, path.strip("/"))
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w").write(html_text)
    PAGES.append((path, lang, alternates or {}, noindex))


# ---------------------------------------------------------------- languages

def load_lang(code):
    L = importlib.import_module(f"i18n_{code}")
    L = types.SimpleNamespace(**{k: getattr(L, k) for k in dir(L) if not k.startswith("_")})
    hunts = []
    for h in HUNTS:
        x = dict(h)
        if code == "es":
            tr = L.HUNTS_ES[h["slug"]]
            x.update({k: v for k, v in tr.items() if k not in ("title", "description", "h1")})
            x["seo"] = {k: tr[k] for k in ("title", "description", "h1")}
            x["itinerary"] = [tuple(i) for i in tr["itinerary"]]
            x["faq"] = [tuple(i) for i in tr["faq"]]
            x["gallery"] = [tuple(g) for g in tr["gallery"]]
            x["path_slug"] = h["es_slug"]
            x["extras_l"] = None if h["extras"] is None else L.EXTRAS["south" if h["group"] == "south" else "north"]
            if tr.get("extras"):
                x["extras_l"] = tr["extras"]
            x["getting"] = tr.get("getting")
            x["story"] = tr.get("story", [])
        else:
            x["path_slug"] = h["slug"]
            x["extras_l"] = h["extras"]
            x["getting"] = hunt_stories.GETTING.get(h["slug"])
            x["story"] = hunt_stories.STORIES.get(h["slug"], [])
        hunts.append(x)
    L.HUNTS = hunts
    L.BY = {h["slug"]: h for h in hunts}
    if code == "en":
        L.INCLUDED, L.NOT_INCLUDED, L.PERMIT_NOTE = INCLUDED, NOT_INCLUDED, PERMIT_NOTE
    return L


EN = load_lang("en")
HAS_ES = os.path.exists(os.path.join(ROOT, "build", "i18n_es.py"))
ES = load_lang("es") if HAS_ES else None
LANGS = [EN] + ([ES] if ES else [])


def twin(key, slug=None):
    """hreflang alternates for a page key present in both languages."""
    if not ES:
        return None
    out = {}
    for L in LANGS:
        p = L.PATHS[key]
        if slug:
            p = p.format(slug=L.BY[slug]["path_slug"])
        out[L.LANG] = p
    return out


def alt_of(L, alts):
    other = "es" if L.LANG == "en" else "en"
    return (alts or {}).get(other)


HUNT_SEO_EN = {
    "astore-markhor": ("Markhor Hunting in Pakistan: Astore (Astor) Markhor | HVS", "Astore markhor hunting in Gilgit-Baltistan with Naeem, PH since 1996: 20 days, 15 hunting days. 2026–27 permits sold for $294,000–$356,000. Quote after auction.", "Astore (Astor) markhor hunt"),
    "himalayan-ibex": ("Himalayan Ibex Hunting in Pakistan from US$26,800 | HVS", "Himalayan ibex hunt in Upper Hunza, Pakistan, from US$26,800 with the trophy permit included. 10–12 days, best mid Nov–mid Feb. 99% success in Gilgit-Baltistan.", "Himalayan ibex hunt"),
    "blue-sheep": ("Blue Sheep (Bharal) Hunting in Pakistan from US$57,400 | HVS", "Blue sheep (bharal) hunt in Shimshal, Hunza, from US$57,400 with the permit included. 15–16 days at 3,200–4,500 m, best November, March and April.", "Blue sheep hunt in Shimshal Valley"),
    "blanford-urial-sindh-ibex": ("Sindh Ibex & Blandford Urial Hunt in Pakistan: US$61,000 | HVS", "Sindh ibex and Blandford urial combination hunt in Dureji, Sindh–Balochistan, from US$61,000 with both permits. 9 days Karachi to Karachi, best Dec–Jan.", "Blandford urial and Sindh ibex combination hunt"),
    "kashmir-markhor": ("Kashmir Markhor Hunting in Chitral, Pakistan: Price & Permit | HVS", "Kashmir (flare-horned) markhor hunt in Toshi Shasha and Gehrait, Chitral. 2026–27 permits sold for $260,000–$335,600. Helicopter from Islamabad on request.", "Kashmir markhor hunt in Chitral"),
    "sulaiman-markhor": ("Sulaiman Markhor Hunting in Balochistan, Pakistan | HVS", "Sulaiman (straight-horned) markhor hunt in the Torghar hills of Balochistan. Four licences a year; a 2023–24 permit sold for $245,000. Quote on request.", "Sulaiman markhor hunt in Balochistan"),
    "punjab-urial": ("Punjab Urial Hunting in Pakistan: Kala Bagh & Jhelum | HVS", "Punjab urial hunt of up to five hunting days in Kala Bagh, Jhelum and Padri, Punjab. Best December to March. Itinerary and rates on request.", "Punjab urial hunt"),
}
for h in EN.HUNTS:
    t, d, h1 = HUNT_SEO_EN[h["slug"]]
    h["seo"] = {"title": t, "description": d, "h1": h1}


# ---------------------------------------------------------------- pages shared by both languages

def page_home(L):
    P = L.HOME
    hp = lambda h: L.PATHS["hunt"].format(slug=h["path_slug"])
    cards = "".join(C.hunt_card(L, h, home=True) for h in L.HUNTS)
    north = [h for h in L.HUNTS if h.get("alt")]
    cols = "".join(
        f'<div class="hvs-elev-col">{C.elevation_svg(h["name"], *h["alt"], L.UI["alt_aria"].format(name=h["name"], lo=C.fmt_m(L, h["alt"][0]), hi=C.fmt_m(L, h["alt"][1])))}<a href="{hp(h)}"><span>{E(h["name"])}</span></a></div>'
        for h in north)
    south = [h for h in L.HUNTS if not h.get("alt")]
    south_txt = " · ".join(f'<a href="{hp(h)}">{E(h["name"])}</a>' + (f' — {E(h["alt_text"])}' if h.get("alt_text") else "") for h in south)
    why = "".join(f'<div class="why-item"><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in P["why_points"])
    plan_links = "".join(f'<li><a class="guide-link" href="{u}"><span>{E(t)}</span>{icon("arrow")}</a></li>' for t, u in P["planning_links"])
    body = f'''
<section class="hero" aria-labelledby="hero-h">
  {picture("hero-ibex-snow", P["hero_alt"], "100vw", eager=True, cls="hero-media")}
  <div class="hero-scrim"></div>
  <div class="wrap hero-inner">
    <span class="hvs-eyebrow">{E(P["eyebrow"])}</span>
    <h1 id="hero-h" class="display">{E(P["h1"])}</h1>
    <p class="lede">{E(P["lede"])}</p>
    <div class="hero-actions"><a class="hvs-btn hvs-btn-primary hvs-btn-lg" href="{L.PATHS["plan"]}">{E(P["cta_primary"])}</a><a class="hvs-btn hvs-btn-secondary hvs-btn-lg on-photo" href="{L.PATHS["hunts"]}">{E(P["cta_secondary"])}</a></div>
  </div>
</section>
{C.trust(L)}
{C.weather_band(L)}
{section(heading(P["hunts_eyebrow"], P["hunts_h2"], P["hunts_lede"], hid="hunts-h") + f'<div class="card-grid card-grid-5">{cards}</div>', label="hunts-h")}
{C.combos_band(L)}
{C.pro_section(L)}
{C.trophy_wall(L)}
{section(f'<div class="split">{heading(P["alt_eyebrow"], P["alt_h2"], P["alt_lede"], hid="alt-h")}<div><div class="hvs-elev-compare">{cols}</div><p class="south-note">{south_txt}</p></div></div>', cls="band-deep", label="alt-h")}
{section(heading(P["why_eyebrow"], P["why_h2"], hid="why-h") + f'<div class="why-grid">{why}</div>', label="why-h")}
{section(f'<div class="split split-photo"><div>{heading(P["planning_eyebrow"], P["planning_h2"], P["planning_lede"], hid="plan-h")}<ul class="guide-list">{plan_links}</ul></div>{picture("hunters-climbing", "Hunters and a guide climbing a steep rock face", "(max-width: 860px) 100vw, 50vw", cls="split-media")}</div>', cls="band-deep", label="plan-h")}
{section(f'<div class="beyond">{heading(P["beyond_eyebrow"], P["beyond_h2"], P["beyond_text"], hid="beyond-h")}<a class="hvs-btn hvs-btn-secondary" href="/tours-and-expeditions/">{E(P["beyond_cta"])}</a></div>', label="beyond-h")}
{cta_band(L, P["cta_h2"], P["cta_text"])}'''
    alts = twin("home")
    ld = [C.org_ld(), {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "Hunt Venture Safaris", "publisher": {"@id": C.ORG_ID}, "inLanguage": [x.HTML_LANG for x in LANGS]}]
    _es = L.LANG == "es"
    home_sticky = (f'<div class="sticky-bar"><a class="hvs-btn hvs-btn-primary" href="{L.PATHS["plan"]}">{"Pedir presupuesto" if _es else "Get a quote"}</a>'
                   f'<a class="hvs-btn hvs-btn-secondary" href="{wa_link("Hola Hunt Venture Safaris, me gustaría un presupuesto para una cacería." if _es else "Hello Hunt Venture Safaris, I would like a quote for a hunt.")}" rel="noopener">{icon("chat")} WhatsApp</a></div>')
    write(L.PATHS["home"], page(L, path=L.PATHS["home"], title=P["title"], description=P["description"], body=body, sticky=home_sticky,
                                current="home", alt_path=alt_of(L, alts), alternates=alts, ld=ld), L.LANG, alts)


def page_hunts(L):
    P = L.HUNTS_INDEX
    U = L.UI
    hp = lambda h: L.PATHS["hunt"].format(slug=h["path_slug"])
    north = "".join(C.hunt_card(L, h) for h in L.HUNTS if h["group"] == "north")
    south = "".join(C.hunt_card(L, h) for h in L.HUNTS if h["group"] == "south")
    months = L.PLAN["months"]
    month_nums = [11, 12, 1, 2, 3, 4]
    opts = f'<option value="">{E(P["filter_all"])}</option>' + "".join(f'<option value="{n}">{E(m)}</option>' for n, m in zip(month_nums, months))
    filt = f'<div class="filter"><label class="hvs-label" for="month-filter">{E(P["filter_label"])}</label><select class="hvs-select" id="month-filter">{opts}</select><p class="filter-status hvs-help" aria-live="polite"></p></div>'
    rows = "".join(
        f'<tr><th scope="row"><a href="{hp(h)}">{E(h["name"])}</a></th><td>{E(h.get("legal") or U["on_request"])}</td><td>{E(h["best"])}</td><td>{E(h.get("alt_text") or U["on_request"])}</td><td>{E(h["duration"])}</td><td>{E(h.get("route") or U["on_request"])}</td></tr>'
        for h in L.HUNTS)
    table = f'''<div class="table-wrap"><table class="compare"><caption class="hvs-sr">{E(P["compare_caption"])}</caption>
<thead><tr><th scope="col">{E(P["col_hunt"])}</th><th scope="col">{E(U["spec_legal"])}</th><th scope="col">{E(U["spec_best"])}</th><th scope="col">{E(U["spec_alt"])}</th><th scope="col">{E(U["spec_duration"])}</th><th scope="col">{E(U["spec_route"])}</th></tr></thead><tbody>{rows}</tbody></table></div>'''
    crumbs = [(U["home_crumb"], L.PATHS["home"]), (P["h1"], None)]
    body = f'''
<div class="wrap page-head">{breadcrumb(L, crumbs)}{heading(None, P["h1"], P["lede"], level=1)}{filt}</div>
{section(heading(None, P["north_h2"], P["north_text"], hid="north-h") + f'<div class="card-grid">{north}</div>', label="north-h")}
{section(heading(None, P["south_h2"], P["south_text"], hid="south-h") + f'<div class="card-grid card-grid-2">{south}</div>', label="south-h")}
{C.combos_band(L, label="combos-hunts-h")}
{section(heading(None, P["compare_h2"], hid="cmp-h") + table, cls="band-deep", label="cmp-h")}
{section(f'<div class="narrow">{heading(None, P["permits_h2"], hid="perm-h")}<p>{E(P["permits_text"])}</p><p><a class="hvs-btn hvs-btn-tertiary" href="/hunting-in-pakistan/permits-and-cites/">{E(P["permits_link"])} {icon("arrow")}</a></p></div>', label="perm-h")}
{section('<div class="narrow"><h2 class="h2" id="more-h">Packages and species guides</h2><p>Combine two species in one trip, or read our in-depth guide to each animal before you book.</p><ul class="guide-list"><li><a class="guide-link" href="/hunting-packages/"><span>Hunting packages and combinations</span>' + icon("arrow") + '</a></li>' + "".join(f'<li><a class="guide-link" href="/news/{g}/"><span>{E(t)}</span>' + icon("arrow") + '</a></li>' for g, t in dict.fromkeys(HUNT_GUIDES.values())) + '</ul></div>', label="more-h") if L.LANG == "en" else section('<div class="narrow"><h2 class="h2" id="more-h">Paquetes y guías por especie</h2><p>Combine dos especies en un mismo viaje, o lea nuestra guía completa de cada animal antes de reservar.</p><ul class="guide-list"><li><a class="guide-link" href="/es/paquetes-de-caza/"><span>Paquetes y combinaciones de caza</span>' + icon("arrow") + '</a></li>' + "".join(f'<li><a class="guide-link" href="/es/guias/{g}/"><span>{E(t)}</span>' + icon("arrow") + '</a></li>' for g, t in dict.fromkeys(HUNT_GUIDES_ES.values())) + '</ul></div>', label="more-h")}
{cta_band(L, L.HOME["cta_h2"], L.HOME["cta_text"])}'''
    alts = twin("hunts")
    ld = [breadcrumb_ld(crumbs), {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": SITE + hp(h), "name": h["name"]} for i, h in enumerate(L.HUNTS)]}]
    write(L.PATHS["hunts"], page(L, path=L.PATHS["hunts"], title=P["title"], description=P["description"], body=body,
                                 current="hunts", alt_path=alt_of(L, alts), alternates=alts, ld=ld), L.LANG, alts)


def page_hunt(L, h):
    U = L.UI
    path = L.PATHS["hunt"].format(slug=h["path_slug"])
    enquire = f'{L.PATHS["plan"]}?hunt={h["slug"]}'
    crumbs = [(U["home_crumb"], L.PATHS["home"]), (L.HUNTS_INDEX["h1"], L.PATHS["hunts"]), (h["name"], None)]
    sci = f'<p class="hero-sci">{E(h["sci"])}</p>' if h.get("sci") else ""
    secs = []
    secs.append(section(heading(None, U["h_glance"], hid="glance-h") + C.glance(L, h), label="glance-h"))
    if h["itinerary"]:
        it_h = U["h_itinerary"].format(n=h["days"]) if h.get("days") else U["h_itinerary_plain"]
        secs.append(section(f'<div class="split split-top">{heading(None, it_h, hid="itin-h")}{C.timeline(L, h)}</div>', cls="band-deep", label="itin-h"))
    if h.get("alt"):
        secs.append(section(heading(None, U["h_terrain"], hid="terr-h") + C.elevation(L, h), label="terr-h"))
    elif h.get("terrain"):
        secs.append(section(f'<div class="narrow">{heading(None, U["h_terrain"], hid="terr-h")}<p class="big">{E(h["alt_text"])}</p><p>{E(h["terrain"])}</p></div>', label="terr-h"))
    if h.get("story"):
        story = "".join(f'<h2 class="h2">{E(t)}</h2>{md(x)}' for t, x in h["story"])
        g = (HUNT_GUIDES if L.LANG == "en" else HUNT_GUIDES_ES).get(h["slug"])
        if g:
            lbl = "Read the full guide:" if L.LANG == "en" else "Lea la guía completa:"
            story += f'<p class="guide-callout"><strong>{lbl}</strong> <a href="{L.PATHS["guides"]}{g[0]}/">{E(g[1])}</a></p>'
            g2 = HUNT_GUIDES.get("blanford-urial") if (L.LANG == "en" and h["slug"] == "blanford-urial-sindh-ibex") else None
            if g2:
                story += f'<p class="guide-callout"><strong>{lbl}</strong> <a href="{L.PATHS["guides"]}{g2[0]}/">{E(g2[1])}</a></p>'
        secs.append(section(f'<div class="narrow prose story">{story}</div>', cls="band-tight", label=None))
    AREA_LINKS = {"astore-markhor": [("bunji-shaitan-nala", "Bunji and Shaitan Nala"), ("skb-skardu", "SKB, Skardu"), ("haramosh", "Haramosh Valley"), ("sai-damote", "Sai Damote, Gilgit")],
                  "himalayan-ibex": [("karambar", "Karambar"), ("khyber-upper-hunza", "Khyber, Upper Hunza"), ("ghulkin", "Ghulkin, Upper Hunza"), ("kvo-khunjerab", "KVO conservancy, Khunjerab"), ("misgar", "Misgar, Upper Hunza"), ("hushey", "Hushey Valley, Baltistan"), ("bar-valley", "Bar Valley, Nagar")],
                  "blue-sheep": [("shimshal", "Shimshal Valley")]}
    if h["slug"] in AREA_LINKS:
        _es = L.LANG == "es"
        _base = "/es/zonas-de-caza/" if _es else "/hunting-areas/"
        _esn = {"Bunji and Shaitan Nala": "Bunji y Shaitan Nala", "Misgar, Upper Hunza": "Misgar, Alto Hunza", "Hushey Valley, Baltistan": "Valle de Hushey, Baltistán", "Bar Valley, Nagar": "Valle de Bar, Nagar", "Haramosh Valley": "Valle de Haramosh", "Khyber, Upper Hunza": "Khyber, Alto Hunza",
                "Ghulkin, Upper Hunza": "Ghulkin, Alto Hunza", "KVO conservancy, Khunjerab": "Coto KVO, Khunjerab", "Shimshal Valley": "Valle de Shimshal"}
        al = "".join(f'<li><a class="guide-link" href="{_base}{s}/"><span>{E(_esn.get(n, n) if _es else n)}</span>{icon("arrow")}</a></li>' for s, n in AREA_LINKS[h["slug"]])
        _h = ({"astore-markhor": "Dónde cazamos el markhor de Astore", "himalayan-ibex": "Dónde cazamos el íbice del Himalaya", "blue-sheep": "Dónde cazamos el carnero azul"} if _es
              else {"astore-markhor": "Where we hunt Astore markhor", "himalayan-ibex": "Where we hunt Himalayan ibex", "blue-sheep": "Where we hunt blue sheep"})[h["slug"]]
        _l = "Vea los valles y los trofeos de nuestros cazadores en cada uno." if _es else "See the valleys and our hunters' trophies from each one."
        _all = {"astore-markhor": ("/hunting-in-pakistan/astore-markhor-hunting-areas/", "See all 16 Astore markhor areas in Gilgit-Baltistan"),
                "himalayan-ibex": ("/hunting-in-pakistan/himalayan-ibex-hunting-areas/", "See all 40+ Himalayan ibex areas in Gilgit-Baltistan")}.get(h["slug"])
        _allp = f'<p class="tw-more"><a class="hvs-btn hvs-btn-tertiary" href="{_all[0]}">{E(_all[1])} {icon("arrow")}</a></p>' if _all and not _es else ""
        secs.append(section(f'<div class="narrow">{heading(None, _h, _l, hid="ar-h")}<ul class="guide-list">{al}</ul>{_allp}</div>', cls="band-tight", label="ar-h"))
    if h["slug"] == "himalayan-ibex":
        es = L.LANG == "es"
        vh = "Vídeo: caza del íbice del Himalaya en Pakistán" if es else "Watch a Himalayan ibex hunt in Pakistan"
        vt = ("Una cacería real de íbice del Himalaya con Hunt Venture Safaris en el Karakórum, Gilgit-Baltistán: la subida, el acecho, el disparo y el trofeo (vídeo en inglés)."
              if es else "A real Himalayan ibex hunt with Hunt Venture Safaris in the Karakoram mountains of Gilgit-Baltistan: the climb, the stalk, the shot and the trophy.")
        vl = "Ver todos los vídeos de caza" if es else "Watch all our ibex hunting videos"
        secs.append(section(f'<div class="video-feature">{heading(None, vh, hid="vid-h")}<p>{E(vt)}</p>{C.yt_embed(VIDEOS[0], L.LANG)}'
                            f'<p><a class="hvs-btn hvs-btn-tertiary" href="/videos/">{E(vl)} {icon("arrow")}</a></p></div>', label="vid-h"))
    if h.get("extras_l"):
        secs.append(section(heading(None, U["h_included"], hid="inc-h") + C.inclusions(L, h, L.INCLUDED, L.NOT_INCLUDED, h["extras_l"]), cls="band-deep", label="inc-h"))
        secs.append(section(heading(None, U["h_rates"], hid="rate-h") + C.rates(L, h, L.PERMIT_NOTE, enquire), label="rate-h"))
        if h["slug"] == "astore-markhor":
            secs.append(section(markhor_auctions(L), cls="band-deep", label="auc-h"))
            secs.append(section(C.auction_signup(L), cls="band-tight", label="signup-h"))
    else:
        secs.append(section(f'<div class="narrow">{heading(None, U["h_rates"], hid="rate-h")}<p>{E(U["punjab_note"])}</p><p><a class="hvs-btn hvs-btn-primary" href="{enquire}">{E(U["enquire_hunt"])}</a></p></div>', cls="band-deep", label="rate-h"))
    getting = h.get("getting") or (U["getting_north"] if h["group"] == "north" else (U["getting_south"] if h.get("route") else U["getting_punjab"]))
    gal = ""
    if h["gallery"]:
        figs = "".join(f'<figure>{picture(n, a, "(max-width: 760px) 100vw, 33vw")}<figcaption>{E(a)}</figcaption></figure>' for n, a in h["gallery"])
        gal = f'<div class="gallery{" gallery-3" if len(h["gallery"]) >= 3 else ""}">{figs}</div>'
    secs.append(section(f'''<div class="two-col">
  <div>{heading(None, U["h_getting_there"], hid="get-h")}<p>{E(getting)}</p></div>
  <div><h2 class="h2">{E(U["h_community"])}</h2><p>{E(U["community_text"])}</p><p><a class="hvs-btn hvs-btn-tertiary" href="/conservation/">{E(U["community_link"])} {icon("arrow")}</a></p></div>
</div>''' + (f'<h2 class="h2 gallery-h">{E(U["h_gallery"])}</h2>{gal}' if gal else ""), label="get-h"))
    secs.append(section(f'<div class="narrow">{heading(None, U["h_faq"], hid="faq-h")}{C.faq(h["faq"])}</div>', cls="band-deep", label="faq-h"))
    rel = "".join(C.hunt_card(L, L.BY[s]) for s in h["related"])
    secs.append(section(heading(None, U["h_related"], hid="rel-h") + f'<div class="card-grid card-grid-2">{rel}</div>', label="rel-h"))
    hero = f'''<section class="hero hero-hunt" aria-labelledby="hunt-h">
  {picture(h["img"], h["img_alt"], "100vw", eager=True, cls="hero-media")}
  <div class="hero-scrim"></div>
  <div class="wrap hero-inner">
    {breadcrumb(L, crumbs)}
    <span class="hvs-eyebrow">{E(h["region"])} · {E(L.UI["spec_best_short"])}: {E(h["best"])}</span>
    <h1 id="hunt-h" class="display">{E(h["seo"]["h1"])}</h1>{sci}
    <p class="lede">{E(h["summary"])}</p>
    <p class="hero-price"><strong>{E(C.price_text(L, h))}</strong> · {E(U["permit_included"])}</p>
    <div class="hero-actions"><a class="hvs-btn hvs-btn-primary hvs-btn-lg" href="{enquire}">{E(U["enquire_hunt"])}</a><a class="hvs-btn hvs-btn-secondary hvs-btn-lg on-photo" href="{wa_link()}" rel="noopener">{icon("chat")} {E(U["whatsapp"])}</a></div>
  </div>
</section>'''
    body = hero + "".join(secs) + cta_band(L, U["hunt_cta_title"].format(name=h["name"]), U["hunt_cta_text"], href=enquire, label=U["enquire_hunt"])
    sticky = f'<div class="sticky-bar"><a class="hvs-btn hvs-btn-primary" href="{enquire}">{E(U["sticky_enquire"])}</a><a class="hvs-btn hvs-btn-secondary" href="{wa_link()}" rel="noopener">{icon("chat")} WhatsApp</a></div>'
    alts = twin("hunt", h["slug"])
    trip = {"@context": "https://schema.org", "@type": "TouristTrip", "@id": SITE + EN.PATHS["hunt"].format(slug=h["slug"]) + "#trip",
            "name": h["name"] if L.LANG == "en" else h["seo"]["h1"], "description": h["summary"], "inLanguage": L.HTML_LANG,
            "touristType": "Trophy hunters", "provider": {"@id": C.ORG_ID},
            "image": f'{SITE}/assets/img/{h["img"]}-{C.IMAGES[h["img"]]["sizes"][-1]}.jpg',
            "contentLocation": {"@type": "Place", "name": h["area"], "address": {"@type": "PostalAddress", "addressRegion": h["region"], "addressCountry": "PK"}}}
    n = C.PRICE_FROM.get(h["slug"])
    offers = []
    if n:
        offers.append({"@type": "Offer", "name": "1 hunter" if L.LANG == "en" else "1 cazador",
                       "description": U["permit_included"], "priceCurrency": "USD", "url": SITE + path,
                       "price": n, "priceSpecification": {"@type": "PriceSpecification", "minPrice": n, "priceCurrency": "USD"},
                       "seller": {"@id": C.ORG_ID}})
    for k, pr in C.SINGLE_PRICES.get(h["slug"], []):
        offers.append({"@type": "Offer", "name": U["rate_" + k], "description": U["permit_included"], "price": pr,
                       "priceCurrency": "USD", "url": SITE + path, "seller": {"@id": C.ORG_ID}})
    if h.get("extras_l"):
        offers.append({"@type": "Offer", "name": U["rate_comp"], "price": C.COMPANION_PRICE, "priceCurrency": "USD",
                       "url": SITE + path, "seller": {"@id": C.ORG_ID}})
    if offers:
        trip["offers"] = offers
    if h["itinerary"]:
        trip["itinerary"] = {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f"{d}: {t}"} for i, (d, t, _) in enumerate(h["itinerary"])]}
    vld = [dict({"@context": "https://schema.org"}, **C.video_ld(VIDEOS[0], SITE + path))] if h["slug"] == "himalayan-ibex" else []
    write(path, page(L, path=path, title=h["seo"]["title"], description=h["seo"]["description"], body=body, current="hunts",
                     alt_path=alt_of(L, alts), alternates=alts, ld=[trip, breadcrumb_ld(crumbs)] + vld + ([{"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": L.HTML_LANG, "mainEntity": [
                         {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in h["faq"]]}] if h.get("faq") else []), sticky=sticky,
                     og_image=f'/assets/img/{h["img"]}-{C.IMAGES[h["img"]]["sizes"][-1]}.jpg'), L.LANG, alts)


def page_plan(L):
    P = L.PLAN
    U = L.UI
    chips = "".join(
        f'<label class="hvs-chip"><input type="checkbox" name="hunt" value="{h["slug"]}" data-label="{E(h["name"])}"><span>{E(h["name"])}</span></label>' for h in L.HUNTS)
    chips += f'<label class="hvs-chip"><input type="checkbox" name="hunt" value="not-sure" data-label="{E(P["f_not_sure"])}"><span>{E(P["f_not_sure"])}</span></label>'
    months = f'<option value="">{E(P["f_month_any"])}</option>' + "".join(f'<option>{E(m)}</option>' for m in P["months"])
    req = f'<span class="hvs-req" aria-hidden="true"> *</span>'
    steps = "".join(f'<li><b>{E(a)}</b><span>{E(b)}</span></li>' for a, b in P["next_steps"])
    labels = {k: P[k] for k in P if k.startswith("msg_") or k in ("send_failed", "sending", "copied", "err_name", "err_contact", "err_email", "err_consent", "err_summary", "step_of")}
    form = f'''<form class="enquiry" id="enquiry" novalidate data-endpoint="" data-thanks="{L.PATHS["thanks"]}" data-lang="{L.LANG}">
  <div class="form-error hvs-note" id="form-error" hidden tabindex="-1">{icon("info")}<div><strong>{E(P["err_summary"])}</strong></div></div>
  <div class="hvs-form">
    <div class="fstep" data-step="1"><h2 class="fstep-q" tabindex="-1"><span class="fstep-n">1</span>{E(P["q_hunt"])}</h2><div class="fstep-body">
    <fieldset class="hvs-field hvs-field-full hvs-chips" id="f-hunt"><legend class="hvs-label">{E(P["f_hunt"])}</legend><span class="hvs-help">{E(P["f_hunt_help"])}</span><div class="chip-row">{chips}</div></fieldset>
    </div></div>
    <div class="fstep" data-step="2"><h2 class="fstep-q" tabindex="-1"><span class="fstep-n">2</span>{E(P["q_month"])}</h2><div class="fstep-body">
    <div class="hvs-field"><label class="hvs-label" for="month">{E(P["f_month"])}</label><select class="hvs-select" id="month" name="month">{months}</select></div>
    </div></div>
    <div class="fstep" data-step="3"><h2 class="fstep-q" tabindex="-1"><span class="fstep-n">3</span>{E(P["q_party"])}</h2><div class="fstep-body">
    <div class="hvs-field two-num">
      <div><label class="hvs-label" for="hunters">{E(P["f_hunters"])}</label><input class="hvs-input" id="hunters" name="hunters" type="number" min="1" max="10" value="1" inputmode="numeric"></div>
      <div><label class="hvs-label" for="companions">{E(P["f_companions"])}</label><input class="hvs-input" id="companions" name="companions" type="number" min="0" max="10" value="0" inputmode="numeric"></div>
    </div>
    </div></div>
    <div class="fstep" data-step="4"><h2 class="fstep-q" tabindex="-1"><span class="fstep-n">4</span>{E(P["q_name"])}</h2><div class="fstep-body">
    <div class="hvs-field" id="fld-name"><label class="hvs-label" for="name">{E(P["f_name"])}{req}</label><input class="hvs-input" id="name" name="name" autocomplete="name" required aria-describedby="err-name"><span class="hvs-error" id="err-name" hidden></span></div>
    <div class="hvs-field"><label class="hvs-label" for="country">{E(P["f_country"])}</label><input class="hvs-input" id="country" name="country" autocomplete="country-name"></div>
    </div></div>
    <div class="fstep" data-step="5"><h2 class="fstep-q" tabindex="-1"><span class="fstep-n">5</span>{E(P["q_contact"])}</h2><span class="fstep-help">{E(P["q_contact_help"])}</span><div class="fstep-body">
    <div class="hvs-field" id="fld-email"><label class="hvs-label" for="email">{E(P["f_email"])}</label><input class="hvs-input" id="email" name="email" type="email" autocomplete="email" aria-describedby="err-email"><span class="hvs-error" id="err-email" hidden></span></div>
    <div class="hvs-field"><label class="hvs-label" for="phone">{E(P["f_phone"])}</label><input class="hvs-input" id="phone" name="phone" type="tel" autocomplete="tel" aria-describedby="phone-help"><span class="hvs-help" id="phone-help">{E(P["f_phone_help"])}</span></div>
    </div></div>
    <div class="fstep" data-step="6"><h2 class="fstep-q" tabindex="-1"><span class="fstep-n">6</span>{E(P["q_more"])}</h2><div class="fstep-body">
    <div class="hvs-field hvs-field-full"><label class="hvs-label" for="message">{E(P["f_message"])}</label><textarea class="hvs-textarea" id="message" name="message" placeholder="{E(P["f_message_ph"])}"></textarea></div>
    <div class="hvs-field hvs-field-full" id="fld-consent"><label class="consent"><input type="checkbox" id="consent" name="consent" required aria-describedby="err-consent"> <span>{E(P["f_consent"])} <a href="/privacy/">{E(P["f_privacy"])}</a></span></label><span class="hvs-error" id="err-consent" hidden></span></div>
    </div></div>
    <input type="hidden" name="source" id="source" value="website">
    <div class="fstep-nav hvs-field-full"><button class="hvs-btn hvs-btn-secondary hvs-btn-lg fstep-back" type="button" hidden>{E(P["btn_back"])}</button><button class="hvs-btn hvs-btn-primary hvs-btn-lg fstep-next" type="button" hidden>{E(P["btn_next"])}</button><button class="hvs-btn hvs-btn-primary hvs-btn-lg" type="submit">{E(P["f_submit"])}</button><span class="fstep-hint" hidden>{E(P["enter_hint"])}</span></div>
    <div class="fstep-progress" hidden><div class="fstep-bar"><span></span></div><span class="fstep-count"></span></div>
  </div>
  <div class="send-panel" id="send-panel" hidden tabindex="-1">
    <div class="hvs-success">{icon("check")}<div><strong>{E(P["send_h"])}</strong><p>{E(P["send_text"])}</p></div></div>
    <pre class="send-preview" id="send-preview"></pre>
    <div class="send-actions"><a class="hvs-btn hvs-btn-primary hvs-btn-lg" id="send-wa" href="#" rel="noopener">{icon("chat")} {E(P["send_whatsapp"])}</a><a class="hvs-btn hvs-btn-secondary hvs-btn-lg" id="send-mail" href="#">{icon("mail")} {E(P["send_email"])}</a><button class="hvs-btn hvs-btn-tertiary" type="button" id="send-copy">{icon("copy")} {E(P["send_copy"])}</button></div>
  </div>
  <script type="application/json" id="form-i18n">{json.dumps(labels, ensure_ascii=False)}</script>
</form>'''
    crumbs = [(U["home_crumb"], L.PATHS["home"]), (P["h1"], None)]
    body = f'''<div class="wrap page-head">{breadcrumb(L, crumbs)}{heading(None, P["h1"], P["lede"], level=1)}<p class="reply-badge">{icon("chat")} {E(P["reply"])}</p></div>
<section class="band band-tight"><div class="wrap plan-grid">
  <div class="plan-form">{form}</div>
  <aside class="plan-aside">
    <div class="next-steps"><h2 class="h3">{E(P["next_h"])}</h2><ol>{steps}</ol></div>
    {C.contact_card(L, P["talk_h"])}
  </aside>
</div></section>
<section class="band band-tight" id="terms" aria-labelledby="terms-h"><div class="wrap">
  <h2 class="h2" id="terms-h">{E(P["terms_h"])}</h2><p class="lede">{E(P["terms_lede"])}</p>
  <dl class="terms-list">{"".join(f'<div><dt>{E(a)}</dt><dd>{E(b)}</dd></div>' for a, b in P["terms"])}</dl>
</div></section>'''
    alts = twin("plan")
    write(L.PATHS["plan"], page(L, path=L.PATHS["plan"], title=P["title"], description=P["description"], body=body, current="plan",
                                alt_path=alt_of(L, alts), alternates=alts, ld=[breadcrumb_ld(crumbs)]), L.LANG, alts)


def page_thanks(L):
    P = L.THANKS
    body = f'''<div class="wrap page-head page-head-center">{heading(None, P["h1"], P["lede"], level=1, center=True)}
<p class="center-actions"><a class="hvs-btn hvs-btn-primary hvs-btn-lg" href="{wa_link()}" rel="noopener">{icon("chat")} {E(L.UI["whatsapp"])}</a><a class="hvs-btn hvs-btn-secondary hvs-btn-lg" href="{L.PATHS["hunts"]}">{E(L.HOME["cta_secondary"])}</a></p></div>'''
    alts = twin("thanks")
    write(L.PATHS["thanks"], page(L, path=L.PATHS["thanks"], title=P["title"], description=P["description"], body=body,
                                  alt_path=alt_of(L, alts), noindex=True), L.LANG, None, True)


def page_contact(L):
    P = L.CONTACT
    U = L.UI
    crumbs = [(U["home_crumb"], L.PATHS["home"]), (P["h1"], None)]
    maps = "https://www.google.com/maps/search/?api=1&query=" + "Hotel%20Riveria%20Chinar%20Bagh%20Gilgit"
    body = f'''<div class="wrap page-head">{breadcrumb(L, crumbs)}{heading(None, P["h1"], P["lede"], level=1)}</div>
<section class="band band-tight"><div class="wrap two-col">
  {C.contact_card(L)}
  <div class="stack">
    <div><h2 class="h3">{E(P["office_h"])}</h2><p>{E(P["office_text"])}</p><p><a class="hvs-btn hvs-btn-secondary" href="{maps}" rel="noopener">{icon("pin")} {E(P["map"])}</a></p></div>
    <div><h2 class="h3">{E(P["company_h"])}</h2><p>{"<br>".join(E(x) for x in P["company_lines"])}</p></div>
    <div><h2 class="h3">{E(P["enquire_h"])}</h2><p>{E(P["enquire_text"])}</p><p><a class="hvs-btn hvs-btn-primary" href="{L.PATHS["plan"]}">{E(U["nav_cta"])}</a></p></div>
  </div>
</div></section>'''
    alts = twin("contact")
    ld = [breadcrumb_ld(crumbs), {"@context": "https://schema.org", "@type": "ContactPage", "url": SITE + L.PATHS["contact"], "about": {"@id": C.ORG_ID}}]
    write(L.PATHS["contact"], page(L, path=L.PATHS["contact"], title=P["title"], description=P["description"], body=body,
                                   current="contact", alt_path=alt_of(L, alts), alternates=alts, ld=ld), L.LANG, alts)


def markhor_auctions(L):
    en = L.LANG == "en"
    m = lambda n: C.money(L, n)
    rows = "".join(
        f'<tr><th scope="row">{E(season)}</th><td>{E(permits)}</td><td>{m(base)}</td>'
        f'<td>{m(max(bids))}</td><td>{(m(min(bids)) + " – " + m(max(bids))) if len(bids) > 1 else ("Top bid only" if en else "Solo puja máxima")}</td></tr>'
        for season, permits, base, bids in MARKHOR_AUCTIONS)
    hd = (["Season", "Permits", "Base price", "Top bid", "Range of winning bids"] if en
          else ["Temporada", "Permisos", "Precio base", "Puja máxima", "Rango de pujas ganadoras"])
    title = "Markhor permit prices, last three seasons" if en else "Precio del permiso de markhor, últimas tres temporadas"
    lede = ("Almost all of the cost of a markhor hunt is the permit, sold at the Gilgit-Baltistan auction each autumn. "
            "Prices have roughly doubled since 2024–25." if en else
            "Casi todo el coste de una cacería de markhor es el permiso, que se subasta en Gilgit-Baltistán cada otoño. "
            "Los precios casi se han duplicado desde 2024–25.")
    outlook = ("Our outlook for 2027–28: most permits likely between US$300,000 and US$350,000, with US$370,000 or more possible if fewer permits are offered. This is an estimate, not a quotation." if en else
               "Nuestra previsión para 2027–28: la mayoría de los permisos, probablemente entre 300.000 y 350.000 USD, y 370.000 USD o más si se ofrecen menos permisos. Es una estimación, no un presupuesto.")
    link = ("Full price history and outlook" if en else "Historial completo y previsión (en inglés)")
    src = ("Source: Gilgit-Baltistan auction results reported by Dawn and ProPakistani." if en else
           "Fuente: resultados de las subastas de Gilgit-Baltistán publicados por Dawn y ProPakistani.")
    head = "".join(f'<th scope="col">{E(x)}</th>' for x in hd)
    return (heading(None, title, lede, hid="auc-h")
            + f'<div class="table-wrap"><table class="auction-table"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
            + f'<p class="auction-outlook"><strong>{E(outlook)}</strong></p><p class="muted small">{E(src)}</p>'
            + f'<p><a class="hvs-btn hvs-btn-tertiary" href="/hunting-in-pakistan/astore-markhor-hunting-cost/">{E(link)} {icon("arrow")}</a></p>')


def page_gallery(L):
    P = L.GALLERY_PAGE
    U = L.UI
    crumbs = [(U["home_crumb"], L.PATHS["home"]), (P["h1"], None)]
    cap = 2 if L.LANG == "en" else 3
    chips = "".join(f'<button type="button" class="gal-chip" data-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">{E(t)}</button>'
                    for k, t in P["filters"])
    figs = []
    for i, g in enumerate(GALLERY):
        name, cat, text = g[0], g[1], g[cap]
        info = C.IMAGES[name]
        big = f'/assets/img/{name}-{info["sizes"][-1]}.jpg'
        figs.append(f'<figure class="gal-item" data-cat="{cat}"><a href="{big}" class="gal-link" data-index="{i}" aria-label="{E(P["open"])}: {E(text)}">'
                    f'{picture(name, text, "(max-width: 640px) 100vw, (max-width: 1000px) 50vw, 33vw")}</a>'
                    f'<figcaption>{E(text)}</figcaption></figure>')
    body = f'''<div class="wrap page-head">{breadcrumb(L, crumbs)}{heading(None, P["h1"], P["lede"], level=1)}</div>
<section class="band band-tight"><div class="wrap">
  <div class="gal-filters" role="group" aria-label="{E(P["filter_label"])}">{chips}</div>
  <div class="gal-grid">{"".join(figs)}</div>
</div></section>
<dialog class="gal-box" aria-label="{E(P["h1"])}">
  <button type="button" class="gal-close" aria-label="{E(P["close"])}">{icon("x")}</button>
  <button type="button" class="gal-prev" aria-label="{E(P["prev"])}">‹</button>
  <figure><img alt=""><figcaption></figcaption></figure>
  <button type="button" class="gal-next" aria-label="{E(P["next"])}">›</button>
</dialog>
{cta_band(L, P["cta_h2"], P["cta_text"])}'''
    alts = twin("gallery")
    ld = [breadcrumb_ld(crumbs), {"@context": "https://schema.org", "@type": "ImageGallery", "url": SITE + L.PATHS["gallery"],
          "name": P["title"].split(" | ")[0], "inLanguage": L.HTML_LANG, "about": {"@id": C.ORG_ID},
          "image": [{"@type": "ImageObject", "contentUrl": f'{SITE}/assets/img/{g[0]}-{C.IMAGES[g[0]]["sizes"][-1]}.jpg', "caption": g[cap]} for g in GALLERY]}]
    write(L.PATHS["gallery"], page(L, path=L.PATHS["gallery"], title=P["title"], description=P["description"], body=body,
                                   current="gallery", alt_path=alt_of(L, alts), alternates=alts, ld=ld,
                                   og_image=f'/assets/img/{GALLERY[8][0]}-{C.IMAGES[GALLERY[8][0]]["sizes"][-1]}.jpg'), L.LANG, alts)


def cine_more(L):
    """Links for fair visitors: packages, species guides and how to verify our licence."""
    if L.LANG == "es":
        h, txt = "Antes de decidir", "Compare precios y combinaciones, lea la guía de cada especie y compruebe nuestra licencia."
        items = [("Paquetes y combinaciones de caza 2027–28", L.PATHS["packages"]), ("Guías de caza por especie", L.PATHS["guides"]),
                 ("Compruebe nuestra licencia (ID-2087)", L.PATHS["credentials"]), ("Guía gratuita en PDF para planificar su cacería", L.PATHS["planguide"])]
    else:
        h, txt = "Before you decide", "Compare prices and combinations, read the guide to each species and check our licence."
        items = [("Hunting packages and combinations 2027–28", L.PATHS["packages"]), ("Species guides", L.PATHS["guides"]),
                 ("Check our licence (ID-2087)", L.PATHS["credentials"]), ("Free planning guide (PDF)", "/pakistan-hunt-planning-guide/")]
    lis = "".join(f'<li><a class="guide-link" href="{u}"><span>{E(t)}</span>{icon("arrow")}</a></li>' for t, u in items)
    return f'<div class="narrow"><h2 class="h2" id="more-h">{E(h)}</h2><p>{E(txt)}</p><ul class="guide-list">{lis}</ul></div>'


def page_cinegetica(L):
    P = L.CINEGETICA
    cards = "".join(C.hunt_card(L, h) for h in L.HUNTS)
    body = f'''<div class="wrap page-head">{heading(P["eyebrow"], P["h1"], P["lede"], level=1)}
<p><a class="hvs-btn hvs-btn-primary hvs-btn-lg" href="{L.PATHS["plan"]}?source=cinegetica">{E(P["cta"])}</a> <a class="hvs-btn hvs-btn-secondary hvs-btn-lg" href="{wa_link()}" rel="noopener">{icon("chat")} WhatsApp</a></p></div>
{section(f'<div class="card-grid card-grid-5">{cards}</div>')}
{section(cine_more(L), cls="band-tight", label="more-h")}
{C.trust(L)}'''
    alts = twin("cinegetica")
    write(L.PATHS["cinegetica"], page(L, path=L.PATHS["cinegetica"], title=P["title"], description=P["description"], body=body,
                                      alt_path=alt_of(L, alts), alternates=alts, noindex=True), L.LANG, alts, True)


# ---------------------------------------------------------------- English-only pages

def page_tours():
    """Tours, treks and expeditions: run by our sister company Auriga Ventures, shown in Auriga's own style."""
    path = "/tours-and-expeditions/"
    A = AURIGA
    def aimg(f, w):
        return f'{A["url"]}/_next/image?url=%2F{f}&amp;w={w}&amp;q=75'
    def src(f):
        return f'src="{aimg(f, 828)}" srcset="{aimg(f, 640)} 640w, {aimg(f, 828)} 828w, {aimg(f, 1080)} 1080w" sizes="(max-width: 700px) 78vw, 340px"'
    wa = f'https://wa.me/{A["wa"]}?text=' + quote("Hello Auriga Ventures, I found you through Hunt Venture Safaris and would like to plan a journey in northern Pakistan.")
    cards = "".join(f'''<article class="au-card"><a href="{A["url"]}/tours/{slug}" target="_blank" rel="noopener">
  <img {src(img)} alt="{E(name)}, {E(region)}" loading="lazy" decoding="async" width="828" height="1104">
  <span class="au-days">{days} days</span>
  <div class="au-card-body"><span class="au-region">{E(region)}</span><h3>{E(name)}</h3><p>{E(line)}</p>
  <div class="au-card-foot"><span class="au-btn">Explore trip</span>{f'<span class="au-price">from US${price}</span>' if price else ''}</div></div></a></article>'''
                    for slug, name, days, region, img, line, price in AURIGA_TOURS)
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    def row(label, sub, a, b, cls=""):
        on = [(a <= m <= b) if a <= b else (m >= a or m <= b) for m in range(1, 13)]
        cells = "".join(f'<span class="au-m{" on" if x else ""}"></span>' for x in on)
        return f'<div class="au-row {cls}"><div class="au-dest"><b>{E(label)}</b><small>{E(sub)}</small></div>{cells}</div>'
    cal = "".join(row(d, f"{months[a-1]} to {months[b-1]}", a, b) for d, a, b in AURIGA_SEASONS)
    cal += row("Trophy hunting with HVS", "Nov to Apr", 11, 4, "au-hunt")
    head = "".join(f'<span class="au-mh">{m}</span>' for m in months)
    services = [
        ("Treks", "From gentle valley walks to base camps under Rakaposhi, Nanga Parbat and the Karakoram giants, with guides, porters and camps.", f'{A["url"]}/journeys'),
        ("Jeep safaris", "The Karakoram Highway and the side valleys by 4x4, for travellers who want the mountains without long days on foot.", f'{A["url"]}/journeys'),
        ("Mountaineering expeditions", "Permits, liaison, transport, porters and base-camp logistics for climbing expeditions in northern Pakistan.", f'{A["url"]}/contact'),
        ("Companions on a hunt", "Partners and friends who do not hunt can tour Hunza, Skardu or Gilgit with Auriga while you hunt with us.", "/hunting-in-pakistan/non-hunting-companion/"),
    ]
    ext = ' target="_blank" rel="noopener"'
    svc = "".join(f'<a class="au-svc" href="{h}"{ext if h.startswith("http") else ""}><h3>{E(t)}</h3><p>{E(d)}</p><span>{"Ask Auriga" if h.startswith("http") else "Learn more"} &rarr;</span></a>' for t, d, h in services)
    body = f'''<div class="auriga">
<section class="au-hero" aria-labelledby="au-h1" style="background-image:linear-gradient(180deg,rgba(13,13,13,.35),rgba(13,13,13,.85)),url('{aimg("slide-ghizer-valley.jpg", 1920)}')">
  <div class="wrap">{breadcrumb(EN, [(EN.UI["home_crumb"], "/"), ("Tours and expeditions", None)])}
  <p class="au-eyebrow">Tours, treks &amp; expeditions · with Auriga Ventures</p>
  <h1 id="au-h1">The north, <em>beyond the hunt</em></h1>
  <p class="au-lede">Private journeys through Hunza, Skardu, Astore, Ghizer and Chitral, from forts and lakes to base camps and starlit glamping. Run by our sister company, Auriga Ventures.</p>
  <div class="au-actions"><a class="au-cta" href="#journeys">Explore the journeys</a><a class="au-ghost" href="{wa}" target="_blank" rel="noopener">WhatsApp Auriga</a></div></div>
</section>
<section class="au-partner" aria-labelledby="au-p-h"><div class="wrap au-partner-grid">
  <div><p class="au-eyebrow">Adventure tourism by Auriga Ventures</p>
  <h2 id="au-p-h">Two companies, <em>one team</em> in Gilgit</h2>
  <p>Hunt Venture Safaris looks after trophy hunting. <b>Auriga Ventures</b>, our sister company, looks after adventure, cultural and trekking tourism: private tours, treks, jeep safaris and expeditions across the Karakoram, Himalaya and Hindu Kush.</p>
  <p>Auriga Ventures is a <b>registered Pakistani company</b> and a <b>licensed tour operator</b>, licence <b>{A["licence"]}</b>, based on River View Road, Chinar Bagh, Gilgit.</p>
  <a class="au-ghost au-ghost-dark" href="{A["url"]}" target="_blank" rel="noopener">Visit aurigaventure.com</a></div>
  <ul class="au-badges">
    <li><b>Licensed</b><span>Tour operator {A["licence"]}</span></li>
    <li><b>Registered</b><span>Pakistani company, Gilgit</span></li>
    <li><b>Private</b><span>Tailor-made journeys, your dates</span></li>
    <li><b>Local</b><span>Guides and drivers from the north</span></li>
  </ul></div>
</section>
<section class="au-dark" id="journeys" aria-labelledby="au-j-h"><div class="wrap">
  <div class="au-head"><div><p class="au-eyebrow">Signature journeys</p><h2 id="au-j-h">Our signature <em>experiences</em></h2></div>
  <div class="au-arrows"><button type="button" class="au-prev" aria-label="Previous journeys">&larr;</button><button type="button" class="au-next" aria-label="Next journeys">&rarr;</button></div></div>
  <div class="au-track" tabindex="0" aria-label="Signature journeys by Auriga Ventures">{cards}</div>
</div></section>
<section class="au-dark au-cal-band" aria-labelledby="au-c-h"><div class="wrap">
  <div class="au-head"><div><p class="au-eyebrow">When to travel</p><h2 id="au-c-h">The best months for each <em>destination</em></h2></div>
  <p class="au-side">Spring to autumn for the valleys and treks, winter for the hunt: the north is open all year.</p></div>
  <div class="au-cal" role="table" aria-label="Best months by destination"><div class="au-row au-row-head"><div class="au-dest"></div>{head}</div>{cal}</div>
</div></section>
<section class="au-light" aria-labelledby="au-s-h"><div class="wrap">
  <p class="au-eyebrow">More ways to travel</p><h2 id="au-s-h">Treks, jeeps and <em>expeditions</em></h2>
  <div class="au-svcs">{svc}</div>
  <p class="au-note">Fishing for trout is a summer trip of its own: see <a href="/trout-fishing/">trout fishing in Gilgit-Baltistan</a>.</p>
</div></section>
<section class="au-dark au-end" aria-labelledby="au-e-h"><div class="wrap">
  <p class="au-eyebrow">Plan my journey</p><h2 id="au-e-h">Tell Auriga where you <em>dream</em> of going</h2>
  <p class="au-side">Every journey is private and built around your dates. Auriga usually replies within 24 hours.</p>
  <div class="au-actions"><a class="au-cta" href="{A["url"]}/enquire" target="_blank" rel="noopener">Plan my journey</a><a class="au-ghost" href="{wa}" target="_blank" rel="noopener">WhatsApp {A["phone"]}</a><a class="au-ghost" href="mailto:{A["email"]}">{A["email"]}</a></div>
  <p class="au-hunt-link">Coming to hunt? <a href="/plan-your-hunt/">Plan your hunt with Hunt Venture Safaris</a>.</p>
</div></section>
</div>'''
    auriga_org = {"@type": "TravelAgency", "@id": A["url"] + "/#org", "name": A["name"], "url": A["url"], "telephone": A["phone"], "email": A["email"],
                  "address": {"@type": "PostalAddress", "streetAddress": "River View Road, Chinar Bagh", "addressLocality": "Gilgit", "addressRegion": "Gilgit-Baltistan", "postalCode": "15100", "addressCountry": "PK"},
                  "identifier": {"@type": "PropertyValue", "name": "Tour operator licence", "value": A["licence"]}}
    ld = [breadcrumb_ld([(EN.UI["home_crumb"], "/"), ("Tours and expeditions", None)]),
          {"@context": "https://schema.org", **auriga_org},
          {"@context": "https://schema.org", "@type": "ItemList", "name": "Signature journeys by Auriga Ventures",
           "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "TouristTrip", "name": n, "description": l,
                                "url": f'{A["url"]}/tours/{s}', "provider": {"@id": A["url"] + "/#org"},
                                **({"offers": {"@type": "Offer", "price": p.replace(",", ""), "priceCurrency": "USD"}} if p else {})}}
                               for i, (s, n, d, r, im, l, p) in enumerate(AURIGA_TOURS)]}]
    write(path, page(EN, path=path, title="Tours, Treks & Jeep Safaris in Northern Pakistan | Auriga & HVS",
                     description="Private tours, treks and jeep safaris in Hunza, Skardu, Astore, Ghizer and Chitral by Auriga Ventures, our licensed sister company (DTS-GB-TO-25-00108).",
                     body=body, ld=ld), "en")


def prose_page(path, title, description, h1, lede, html_body, crumbs_label, current=None, eyebrow=None, ld_type=None, image=None, extra_ld=None):
    U = EN.UI
    crumbs = [(U["home_crumb"], "/"), (crumbs_label, None)]
    media = ""
    if image:
        media = f'<div class="wrap page-media">{picture(image[0], image[1], "(max-width: 1200px) 100vw, 1200px")}</div>'
    body = f'''<div class="wrap page-head">{breadcrumb(EN, crumbs)}{heading(eyebrow, h1, lede, level=1)}</div>{media}
<section class="band band-tight"><div class="wrap"><div class="prose">{html_body}</div></div></section>
{cta_band(EN, EN.HOME["cta_h2"], EN.HOME["cta_text"])}'''
    ld = [breadcrumb_ld(crumbs)]
    if ld_type:
        ld.append({"@context": "https://schema.org", "@type": ld_type, "url": SITE + path, "name": h1, "about": {"@id": C.ORG_ID}})
    ld.extend(extra_ld or [])
    write(path, page(EN, path=path, title=title, description=description, body=body, current=current, ld=ld), "en")


def md(text):
    return markdown.markdown(text, extensions=["tables", "sane_lists", "toc"])


def team_html():
    cards = []
    for m in TEAM:
        if m.get("photo"):
            media = picture(m["photo"], m["photo_alt"], "(max-width: 640px) 100vw, (max-width: 1100px) 50vw, 300px", cls="team-photo", fit=m.get("photo_pos"))
        else:
            media = f'<div class="team-photo team-monogram" aria-hidden="true">{E(m["initials"])}</div>'
        first, rest = m["bio"][0], m["bio"][1:]
        more = ""
        if rest:
            more = ('<details class="team-more"><summary>Read more</summary>'
                    + "".join(f"<p>{E(x)}</p>" for x in rest) + "</details>")
        anchor = C.person_id(m).split("#")[1]
        cards.append(f'<article class="team-card" id="{anchor}">{media}<div class="team-body"><h3>{E(m["name"])}</h3>'
                     f'<p class="team-role">{E(m["role"])}</p><p>{E(first)}</p>{more}</div></article>')
    return f'<div class="team-grid">{"".join(cards)}</div>'


ABOUT_PILLARS = [
    ("Based in Gilgit", "Our office, our guides and our camp staff are in Gilgit-Baltistan, close to every hunting area we work in."),
    ("Licensed since 1996", "Hunt Venture Safaris (Pvt) Limited holds government licence ID-2087 for trophy hunting in Pakistan."),
    ("Two generations", "Naeem Ud Din has guided hunts for more than twenty years, and his son Sheryar now carries the work forward."),
]

ABOUT_HANDLE = [
    ("Permits and licences", "We take part in the government's open auction for trophy permits, and handle the permit, the provincial shooting licence, the firearm documents and the liaison with the authorities."),
    ("Licensed guides on every hunt", "Every hunt is led by a licensed guide and professional hunter, supported by shikar guides, cooks and staff from the area."),
    ("Planned for the mountains", "We plan conservatively around weather and altitude, and keep our own 4×4 transport in case flights to Gilgit are cancelled."),
    ("Your trophy, looked after", "From field care to skinning, salting and packing, our team looks after the trophy and completes the trophy permit formalities."),
]

ABOUT_REGIONS = [
    ("Gilgit-Baltistan", "Karakoram, Himalaya and Hindu Kush",
     [("Astore Markhor", "astore-markhor", "Nagar, Skardu, Astore, Gilgit, Bunji, Kargah"),
      ("Himalayan Ibex", "himalayan-ibex", "Upper Hunza"),
      ("Blue Sheep", "blue-sheep", "Shimshal Valley")]),
    ("Khyber Pakhtunkhwa", "The Hindu Kush valleys of Chitral",
     [("Kashmir Markhor", "kashmir-markhor", "Toshi Shasha and Gehrait, Lower Chitral")]),
    ("Sindh–Balochistan", "The desert ranges of Dureji",
     [("Blandford Urial & Sindh Ibex", "blanford-urial-sindh-ibex", "Dureji"),
      ("Sulaiman Markhor", "sulaiman-markhor", "Torghar, Balochistan")]),
    ("Punjab", "The hills of northern Punjab",
     [("Punjab Urial", "punjab-urial", "Kala Bagh, Jhelum, Padri")]),
]


def bleed(img, alt, inner, cls="", fit=None):
    return (f'<section class="bleed {cls}">{picture(img, alt, "100vw", cls="bleed-media", fit=fit)}'
            f'<div class="bleed-scrim" aria-hidden="true"></div><div class="wrap bleed-inner">{inner}</div></section>')


def page_about():
    L = EN
    U = L.UI
    year = COMPANY["founded"]
    crumbs = [(U["home_crumb"], "/"), ("About", None)]
    hp = lambda slug: L.PATHS["hunt"].format(slug=slug)
    plan = L.PATHS["plan"]

    hero = f'''<section class="hero about-hero">{picture("about-hero", "Naeem Ud Din on a mountain slope in falling snow, Gilgit-Baltistan", "100vw", eager=True, cls="hero-media", fit="70% 12%")}
<div class="hero-scrim" aria-hidden="true"></div>
<div class="wrap hero-inner">{breadcrumb(L, crumbs)}
  <span class="hvs-eyebrow">Hunt Venture Safaris · Est. Gilgit, {year}</span>
  <h1>Born in these mountains.<br>Licensed to guide you through them.</h1>
  <p class="lede">A Gilgit family company, guiding hunters from around the world through the Karakoram, Himalaya and Hindu Kush since {year}.</p>
</div></section>'''

    pillars = "".join(f'<div class="pillar"><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in ABOUT_PILLARS)
    who = f'''<section class="band" aria-labelledby="who-h"><div class="wrap">
  <div class="about-intro">
    <span class="hvs-eyebrow">Who we are</span>
    <h2 id="who-h">A family company.<br>A licensed outfitter.</h2>
    <p>Hunt Venture Safaris (Pvt) Limited was founded in Gilgit in {year} and is one of the first trophy hunting companies in Gilgit-Baltistan. Since then we have welcomed hunters from all over the world, especially from the United States and Europe, to the mountains of northern Pakistan and to the hills of the south.</p>
    <p>When you hunt with us, one of the family is responsible for your hunt, from the first enquiry to the day you fly home.</p>
  </div>
  <div class="pillars">{pillars}</div>
</div></section>'''

    stats = bleed("about-mission", "", f'''<div class="bleed-stats">
  <div><strong>{year}</strong><span>Established in Gilgit</span></div>
  <div><strong>99%</strong><span>Of Naeem's hunts ended with a trophy</span></div>
  <div><strong>ID-2087</strong><span>Government hunting licence</span></div>
</div>''', cls="bleed-stat", fit="50% 40%")

    team = section(f'''<div class="about-intro about-intro-center">
  <span class="hvs-eyebrow">Our team</span>
  <h2 id="team-h">The people who guide you</h2>
  <p>A professional hunter, a former army aviator who knows Gilgit-Baltistan from the air and on foot, the next generation on the ground, and the team that keeps you in touch with the mountains.</p>
</div>{team_html()}''', cls="band-deep", label="team-h")

    mid_cta = f'''<section class="band about-cta" aria-labelledby="cta1-h"><div class="wrap about-intro about-intro-center">
  <h2 id="cta1-h">Ready to hunt with us?</h2>
  <p>Tell us the species and the month you have in mind. We usually reply within 10–15 minutes.</p>
  <p><a class="hvs-btn hvs-btn-primary" href="{plan}">Plan your hunt</a></p>
</div></section>'''

    handle = "".join(f'<li><h3>{E(a)}</h3><p>{E(b)}</p></li>' for a, b in ABOUT_HANDLE)
    work = f'''<section class="band band-deep" aria-labelledby="work-h"><div class="wrap split split-photo about-work">
  <figure class="split-media">{picture("about-work", "Glassing for markhor from the valley floor with a spotting scope", "(max-width: 860px) 100vw, 50vw")}</figure>
  <div>
    <span class="hvs-eyebrow">How we work</span>
    <h2 id="work-h">Your job is the mountain.<br>We handle the rest.</h2>
    <ul class="work-list">{handle}</ul>
  </div>
</div></section>'''

    road = section(f'''<div class="about-intro about-intro-center">
  <span class="hvs-eyebrow">On the road</span>
  <h2 id="road-h">Our own team, from the airport to the mountain</h2>
  <p>Our 4x4s, drivers and guides meet you in Gilgit and stay with you for the whole hunt, along the Karakoram Highway and up into the hunting valleys.</p>
</div>
<div class="photo-row">
  <figure>{picture("team-karakoram", "Our team and hunters with a 4x4 on the road to the hunting area in the Karakoram", "(max-width: 860px) 100vw, 33vw")}</figure>
  <figure>{picture("team-landcruiser", "Our Land Cruiser and hunting team in the mountains of Gilgit-Baltistan", "(max-width: 860px) 100vw, 33vw")}</figure>
  <figure>{picture("glassing-kkh", "Glassing for ibex with a spotting scope beside the Karakoram Highway", "(max-width: 860px) 100vw, 33vw")}</figure>
</div>''', label="road-h")

    mission = bleed("hero-karakoram", "", f'''<div class="bleed-mission">
  <span class="hvs-eyebrow">Our approach</span>
  <h2>Hunting that keeps the mountains wild</h2>
  <blockquote>“Our work is built on respect for the mountains and the animals that live in them, on sustainable hunting, and on a long relationship with the communities who manage the hunting areas.”</blockquote>
  <p>Most of each permit fee goes to the communities of the valley where the animal is hunted, who protect the herds through their own game watchers.</p>
  <p><a class="hvs-btn hvs-btn-secondary" href="/conservation/">How hunting supports conservation</a></p>
</div>''', cls="bleed-mission-wrap")

    reg = "".join(
        f'<article class="region-card"><h3>{E(r)}</h3><p class="region-sub">{E(sub)}</p><ul>'
        + "".join(f'<li><a href="{hp(slug)}">{E(n)}</a><span>{E(area)}</span></li>' for n, slug, area in hs)
        + "</ul></article>" for r, sub, hs in ABOUT_REGIONS)
    where = section(f'''<div class="about-intro">
  <span class="hvs-eyebrow">Where we hunt</span>
  <h2 id="where-h">Four regions, seven hunts</h2>
</div><div class="region-grid">{reg}</div>
<p class="region-more"><a class="hvs-btn hvs-btn-secondary" href="{L.PATHS["hunts"]}">All hunts for season 2027–28</a></p>''', label="where-h")

    maps = "https://www.google.com/maps/search/?api=1&query=Hotel%20Riveria%20Chinar%20Bagh%20Gilgit"
    address = "<br>".join(E(x) for x in COMPANY["address_lines"])
    licensed = f'''<section class="band band-deep" aria-labelledby="lic-h"><div class="wrap two-col about-visit">
  <div>
    <span class="hvs-eyebrow">Licensed and registered</span>
    <h2 id="lic-h">A registered Pakistani company</h2>
    <p>Hunt Venture Safaris (Pvt) Limited is a private limited company in Gilgit, licensed by the government for trophy hunting under licence ID-2087. Every permit we arrange comes through the government's official auction. In 2019 the company was registered with the Securities and Exchange Commission of Pakistan (SECP) and the Department of Tourist Services (DTS), and we opened our office at Hotel Riveria, Chinar Bagh, Gilgit.</p>
    <ul class="badge-row"><li>Govt. Licence ID-2087</li><li>(Pvt) Limited company</li><li>SECP &amp; DTS registered 2019</li><li>Gilgit since {year}</li></ul>
    <p>Outside the hunting season, and for companions who do not hunt, we also organise <a href="/tours-and-expeditions/">tours, trekking and expeditions</a>.</p>
  </div>
  <div class="visit-card">
    <span class="hvs-eyebrow">Visit us</span>
    <h3>Our office in Gilgit</h3>
    <p>{address}</p>
    <p><a href="tel:+923111667829">+92 311 166 7829</a> <span class="muted">· WhatsApp</span><br><a href="tel:+923009893205">+92 300 989 3205</a><br><a href="mailto:{COMPANY["email"]}">{COMPANY["email"]}</a></p>
    <p><a class="hvs-btn hvs-btn-secondary" href="{maps}" rel="noopener">{icon("pin")} Open in Google Maps</a></p>
  </div>
</div></section>'''

    body = hero + who + stats + team + mid_cta + work + road + mission + where + licensed + cta_band(L, L.HOME["cta_h2"], L.HOME["cta_text"])
    ld = [breadcrumb_ld(crumbs),
          {"@context": "https://schema.org", "@type": "AboutPage", "url": SITE + "/about/", "name": "About Hunt Venture Safaris", "about": {"@id": C.ORG_ID}},
          C.org_ld(), {"@context": "https://schema.org", "@graph": [C.person_ld(m, full=True) for m in TEAM]}]
    write("/about/", page(L, path="/about/", title="About Hunt Venture Safaris: Gilgit Since " + year,
                          description="Hunt Venture Safaris (Pvt) Limited: a Gilgit family company with government licence ID-2087, guiding hunts across the Karakoram, Himalaya and Hindu Kush since "
                                      + year + ". Meet the team.",
                          body=body, current="about", ld=ld, og_image="/assets/img/about-hero-1600.jpg"), "en")


def _md_html(body):
    h = md(body)
    h = re.sub(r'<table>', '<div class="table-wrap"><table>', h).replace("</table>", "</table></div>")
    return re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" rel="noopener"', h)


def _faq_ld(body):
    m = re.search(r"^## (?:Frequently asked questions|Preguntas frecuentes)\n(.*?)(?=^## |\Z)", body, re.S | re.M)
    if not m:
        return []
    qas = re.findall(r"^### (.+?)\n\n(.+?)(?=\n\n### |\n*\Z)", m.group(1).strip() + "\n", re.S | re.M)
    strip = lambda t: re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t).replace("*", "").strip()
    return [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in qas]}] if qas else []


def _es_twins():
    """EN path <-> ES path pairs, from the `en:` front-matter key of Spanish content files."""
    tw = {}
    for f in glob.glob(os.path.join(ROOT, "content", "es", "*", "*.md")):
        meta, _ = parse_front(open(f).read())
        if not meta.get("en"):
            continue
        es = (ES.PATHS["guides"] + meta["slug"] + "/") if "/guias/" in f else (f"/es/zonas-de-caza/{meta['slug']}/" if "/zonas/" in f else f"/es/{meta['slug']}/")
        pair = {"en": meta["en"], "es": es}
        tw[meta["en"]] = tw[es] = pair
    return tw


TWINS = {}



def build_areas(L, home):
    """Hunting area pages, one per valley where we hunt, with our own trophies there (EN /hunting-areas/, ES /es/zonas-de-caza/)."""
    es = L.LANG == "es"
    cdir = os.path.join(ROOT, "content", "es", "zonas") if es else os.path.join(ROOT, "content", "areas")
    base = "/es/zonas-de-caza/" if es else "/hunting-areas/"
    gal = {g[0]: g for g in GALLERY}
    areas = []
    for f in glob.glob(os.path.join(cdir, "*.md")):
        meta, body = parse_front(open(f).read())
        areas.append((meta, body))
    if not areas:
        return
    areas.sort(key=lambda x: int(x[0].get("order", "99")))
    hub_name = "Zonas de caza" if es else "Hunting areas"
    ahub = (hub_name, base)
    cap = (lambda k: gal[k][3]) if es else (lambda k: gal[k][2])
    for meta, body in areas:
        path = f"{base}{meta['slug']}/"
        tro = [t.strip() for t in meta.get("trophies", "").split(",") if t.strip() in gal]
        figs = "".join(f'<figure class="tw-item">{picture(k, cap(k), "(max-width: 600px) 100vw, 33vw")}<figcaption>{E(cap(k))}</figcaption></figure>' for k in tro)
        others = "".join(f'<li><a class="guide-link" href="{base}{m["slug"]}/"><span><b>{E(m["h1"])}</b><br><small>{E(m.get("species", ""))}</small></span>{icon("arrow")}</a></li>'
                         for m, _ in areas if m["slug"] != meta["slug"])
        place_name = re.split(r" en (?:el |la )?| in (?:the )?", meta["h1"], maxsplit=1)[-1]
        t_eyebrow, t_h2, o_h2 = ("Nuestros cazadores aquí", f"Trofeos de {place_name}", "Otras zonas de caza") if es else ("Our hunters here", f"Trophies from {place_name}", "Other hunting areas")
        extra = (section(heading(t_eyebrow, t_h2, hid="at-h") + f'<div class="tw-grid">{figs}</div>', label="at-h") if figs else "") + \
                section(f'<div class="narrow">{heading(None, o_h2, hid="ao-h")}<ul class="guide-list">{others}</ul></div>', cls="band-tight", label="ao-h")
        place = {"@context": "https://schema.org", "@type": "TouristDestination", "name": place_name,
                 "description": meta.get("description", ""), "url": SITE + path, "touristType": "Trophy hunters",
                 "containedInPlace": {"@type": "Place", "name": "Gilgit-Baltistan, Pakistan"},
                 "image": [SITE + f'/assets/img/{k}-{C.IMAGES[k]["sizes"][-1]}.jpg' for k in tro[:4]]}
        byline = ('Por <a href="/about/#naeem-ud-din">Naeem Ud Din</a>, cazador profesional · Hunt Venture Safaris, guiando cacerías en Gilgit-Baltistán desde 1996' if es
                  else 'By <a href="/about/#naeem-ud-din">Naeem Ud Din</a>, professional hunter · Hunt Venture Safaris, guiding hunts in Gilgit-Baltistan since 1996')
        rich_page(path, meta, body, [home, ahub, (meta["h1"], None)], ld_type="Article", eyebrow=hub_name, extra_html=extra, extra_ld=[place], byline=byline, L=L)
    cards = "".join(f'<li><a class="guide-link" href="{base}{m["slug"]}/"><span><b>{E(m["h1"])}</b><br><small>{E(m.get("lede", ""))}</small></span>{icon("arrow")}</a></li>' for m, _ in areas)
    if es:
        hh = ("Dónde cazamos", "Zonas de caza en Gilgit-Baltistán", "Los valles donde nuestros cazadores han abatido su markhor de Astore, íbice del Himalaya y carnero azul, con fotos de nuestros trofeos, y otras zonas destacadas donde reservamos permisos a petición.")
        also = '<p>También cazamos el markhor de Cachemira en Chitral, y el markhor de Suleiman, el íbice de Sind y los urial en Baluchistán y Sind. Vea <a href="/es/cazas/">todas las cacerías</a>.</p>'
        title, desc = ("Zonas de caza en Gilgit-Baltistán: markhor, íbice y carnero azul | HVS",
                       "Dónde cazamos en Gilgit-Baltistán: Bunji, SKB Skardu y Haramosh para el markhor, Karambar y el Alto Hunza para el íbice, Shimshal para el carnero azul, con nuestros trofeos.")
    else:
        hh = ("Where we hunt", "Hunting areas in Gilgit-Baltistan", "The valleys where our hunters have taken their Astore markhor, Himalayan ibex and blue sheep, with photos of our own trophies, and other leading areas where we reserve permits on request.")
        also = '<p><b>Every hunting area in Gilgit-Baltistan:</b> see all <a href="/hunting-in-pakistan/astore-markhor-hunting-areas/">16 Astore markhor areas</a> and all <a href="/hunting-in-pakistan/himalayan-ibex-hunting-areas/">40+ Himalayan ibex areas</a>, by district.</p><p>We also hunt Kashmir markhor in <a href="/hunting-in-chitral/">Chitral</a>, and Sulaiman markhor, Sindh ibex and urial in <a href="/hunting-in-balochistan-and-sindh/">Balochistan and Sindh</a>.</p>'
        title, desc = ("Hunting Areas in Gilgit-Baltistan: Markhor, Ibex, Blue Sheep | HVS",
                       "Where we hunt in Gilgit-Baltistan: Bunji, SKB Skardu and Haramosh for markhor, Karambar and Upper Hunza for ibex, Shimshal for blue sheep, with our trophies.")
    hbody = f'''<div class="wrap page-head">{breadcrumb(L, [home, (ahub[0], None)])}{heading(hh[0], hh[1], hh[2], level=1)}</div>
<section class="band band-tight"><div class="wrap narrow"><ul class="guide-list">{cards}</ul>
{also}</div></section>
{cta_band(L, L.HOME["cta_h2"], L.HOME["cta_text"])}'''
    hld = [breadcrumb_ld([home, (ahub[0], None)]), {"@context": "https://schema.org", "@type": "CollectionPage", "name": hh[1],
           "url": SITE + base, "publisher": {"@id": C.ORG_ID},
           "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": SITE + f"{base}{m['slug']}/", "name": m["h1"]} for i, (m, _) in enumerate(areas)]}}]
    alts = {"en": "/hunting-areas/", "es": "/es/zonas-de-caza/"}
    write(base, page(L, path=base, title=title, description=desc, body=hbody, current="hunts", ld=hld,
                     alt_path=alt_of(L, alts), alternates=alts), L.LANG, alts)

def rich_page(path, meta, body, crumbs, ld_type="Article", byline=None, extra_html="", extra_ld=None, eyebrow=None, L=None, alternates=None):
    """Markdown page with optional hero image, byline, related hunt cards and FAQ schema. L = language (EN default)."""
    L = L or EN
    alternates = alternates or TWINS.get(path)
    U = L.UI
    img = meta.get("image")
    media = f'<div class="wrap page-media">{picture(img, meta.get("image_alt", ""), "(max-width: 1200px) 100vw, 1200px")}</div>' if img else ""
    if meta.get("banner") == "packages":
        media = C.packages_banner(L)
    related = [s.strip() for s in meta.get("related_hunts", "").split(",") if s.strip() in L.BY]
    rel = "".join(C.hunt_card(L, L.BY[s]) for s in related[:3])
    by = f'<p class="updated">{byline}</p>' if byline else ""
    book = ""
    es_pg = path.startswith("/es/")
    _rel_q = ("?hunt=" + ",".join(related)) if related and L.LANG in ("en", "es") else ""  # RU/TR quote button goes to their contact page
    sticky = None if ("fishing" in path or "pesca" in path) else (f'<div class="sticky-bar"><a class="hvs-btn hvs-btn-primary" href="{E(L.PATHS["plan"] + _rel_q)}">{U.get("sticky_quote") or ("Pedir presupuesto" if es_pg else "Get a quote")}</a>'
              f'<a class="hvs-btn hvs-btn-secondary" href="{wa_link(U.get("sticky_wa_text") or ("Hola Hunt Venture Safaris, me gustaría un presupuesto para una cacería." if es_pg else "Hello Hunt Venture Safaris, I would like a quote for a hunt."))}" rel="noopener">{icon("chat")} WhatsApp</a></div>')
    if meta.get("book_name"):
        es = L.code == "es" if hasattr(L, "code") else path.startswith("/es/")
        bhref = E(meta.get("book_href") or meta["cta_href"])
        blabel = meta.get("book_label") or "Book this combo"
        wa = wa_link(meta.get("wa_text") or f"Hello Hunt Venture Safaris, I would like to book the {meta['book_name']}.")
        walabel = "Pregunte por WhatsApp" if path.startswith("/es/") else "Ask on WhatsApp"
        book = (f'<div class="hero-actions page-actions"><a class="hvs-btn hvs-btn-primary hvs-btn-lg" href="{bhref}">{E(blabel)}</a>'
                f'<a class="hvs-btn hvs-btn-secondary hvs-btn-lg" href="{wa}" rel="noopener">{icon("chat")} {walabel}</a></div>')
        sticky = (f'<div class="sticky-bar"><a class="hvs-btn hvs-btn-primary" href="{bhref}">{E(blabel)}</a>'
                  f'<a class="hvs-btn hvs-btn-secondary" href="{wa}" rel="noopener">{icon("chat")} WhatsApp</a></div>')
    html = f'''<div class="wrap page-head">{breadcrumb(L, crumbs)}{heading(eyebrow, meta["h1"], meta.get("lede"), level=1)}{by}{book}</div>{media}
<section class="band band-tight"><div class="wrap"><div class="prose">{_md_html(body)}</div></div></section>
{extra_html}
{section(heading(None, (("Cacerías de este artículo" if ld_type == "NewsArticle" else "Cacerías") if L.LANG == "es" else (U.get("rel_hunts_article", "Hunts in this article") if ld_type == "NewsArticle" else U.get("rel_hunts", "Hunts here"))), hid="rel-h") + f'<div class="card-grid">{rel}</div>', cls="band-deep", label="rel-h") if rel else ""}
{cta_band(L, meta["cta_h2"], meta["cta_text"], meta.get("cta_href"), meta.get("cta_label")) if meta.get("cta_h2") else cta_band(L, L.HOME["cta_h2"], L.HOME["cta_text"])}'''
    ld = [breadcrumb_ld(crumbs)]
    if ld_type:
        art = {"@context": "https://schema.org", "@type": ld_type, "headline": meta["h1"], "description": meta.get("description", ""),
               "url": SITE + path, "inLanguage": "es-ES" if L.LANG == "es" else "en-GB", "publisher": {"@id": C.ORG_ID}, "about": {"@id": C.ORG_ID}}
        if ld_type in ("Article", "NewsArticle"):
            art["author"] = {"@id": C.person_id(TEAM[0])}
            if img:
                art["image"] = SITE + f"/assets/img/{img}-960.jpg" if os.path.exists(os.path.join(ROOT, "assets", "img", f"{img}-960.jpg")) else SITE + "/assets/img/about-hero-960.jpg"
        if meta.get("date"):
            art["datePublished"] = art["dateModified"] = meta["date"]
            if meta.get("updated"):
                art["dateModified"] = meta["updated"]
        ld.append(art)
    ld += _faq_ld(body) + (extra_ld or [])
    og = f"/assets/img/{img}-960.jpg" if img and os.path.exists(os.path.join(ROOT, "assets", "img", f"{img}-960.jpg")) else None
    write(path, page(L, path=path, title=meta["title"], description=meta.get("description", ""), body=html, ld=ld, sticky=sticky,
                     alt_path=alt_of(L, alternates), alternates=alternates,
                     **({"og_image": og} if og else {})), L.LANG, alternates)


def page_videos(home):
    path = "/videos/"
    url = SITE + path
    crumbs = [home, ("Hunting videos", None)]
    main, rest = VIDEOS[0], VIDEOS[1:]
    grid = "".join(f'<article>{C.yt_embed(v)}<h3>{E(v[1].split(" | ")[0])}</h3><p>{E(v[2])}</p></article>' for v in rest)
    ibex = EN.BY["himalayan-ibex"]
    body = f'''<div class="wrap page-head">{breadcrumb(EN, crumbs)}{heading("Hunt Venture Safaris on YouTube", "Ibex Hunting Videos from Pakistan",
        "Real Himalayan ibex hunts filmed in the Karakoram mountains of Gilgit-Baltistan, northern Pakistan, with Hunt Venture Safaris, a government-licensed hunting outfitter in Gilgit since 1996.", level=1)}</div>
<section class="band band-tight" aria-labelledby="main-vid-h"><div class="wrap video-feature">
  {C.yt_embed(main, eager=True)}
  <h2 class="h2" id="main-vid-h">{E(main[1])}</h2>
  <p>{E(main[2])} Hunts run in winter on community-managed conservancies, where the trophy fee pays for local wildlife guards and village projects.</p>
</div></section>
<section class="band band-deep" aria-labelledby="clips-h"><div class="wrap">
  {heading(None, "More ibex hunting clips from Gilgit-Baltistan", "Short clips from the same winter hunts: glassing and stalking on steep rock, the moment after the shot, and the team bringing the trophy down the valley.", hid="clips-h")}
  <div class="video-grid">{grid}</div>
  <p style="text-align:center;margin-top:2rem"><a class="hvs-btn hvs-btn-secondary" href="{COMPANY["youtube"]}" rel="noopener me" target="_blank">Subscribe on YouTube {icon("arrow")}</a></p>
</div></section>
<section class="band band-tight" aria-labelledby="about-vid-h"><div class="wrap narrow prose">
  <h2 class="h2" id="about-vid-h">About these ibex hunts</h2>
  <p>The Himalayan ibex (<em>Capra sibirica</em>) lives on the high cliffs and scree of the Karakoram, Hindu Kush and Himalaya in Gilgit-Baltistan. Hunting is by spot-and-stalk on foot: long climbs, patient glassing and a careful shot across a valley. Winter is the best season, when the big males come down to lower slopes and their coats are at their best.</p>
  <p>Every ibex hunt with Hunt Venture Safaris includes the government trophy permit, a professional hunter, local guides and porters, camp and transport from Islamabad. See <a href="{EN.PATHS["hunt"].format(slug="himalayan-ibex")}">the Himalayan ibex hunt in Pakistan</a> for the itinerary, rates and what is included, or <a href="/hunts/">all our hunts in Pakistan</a> for markhor, blue sheep and urial.</p>
</div></section>
{section(heading(None, "Mountain hunts in Gilgit-Baltistan", hid="rel-h") + f'<div class="card-grid card-grid-2">{C.hunt_card(EN, ibex)}{C.hunt_card(EN, EN.BY["blue-sheep"])}</div>', cls="band-deep", label="rel-h")}
{cta_band(EN, "Plan your own ibex hunt in Pakistan", "Tell us your dates and we will reply with availability, the full price and the permit process, usually within 15 minutes on WhatsApp.", "/plan-your-hunt/?hunt=himalayan-ibex", "Enquire about an ibex hunt")}'''
    vlist = [C.video_ld(v, url) for v in VIDEOS]
    ld = [breadcrumb_ld(crumbs),
          {"@context": "https://schema.org", "@type": "CollectionPage", "@id": url + "#page", "url": url, "name": "Ibex Hunting Videos from Pakistan",
           "description": "Himalayan ibex hunting videos from Gilgit-Baltistan, Pakistan, by Hunt Venture Safaris.", "inLanguage": "en-GB",
           "publisher": {"@id": C.ORG_ID}, "about": {"@id": C.ORG_ID}, "primaryImageOfPage": f"https://i.ytimg.com/vi/{main[0]}/hqdefault.jpg",
           "mainEntity": {"@type": "ItemList", "name": VIDEO_PLAYLIST, "numberOfItems": len(VIDEOS),
                          "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": v} for i, v in enumerate(vlist)]}}]
    write(path, page(EN, path=path, title="Ibex Hunting Videos from Pakistan | Hunt Venture Safaris",
                     description="Watch real Himalayan ibex hunting videos from Gilgit-Baltistan, Pakistan: the stalk, the shot and the trophy, on winter hunts with Hunt Venture Safaris.",
                     body=body, ld=ld, og_image=f'/assets/img/{ibex["img"]}-{C.IMAGES[ibex["img"]]["sizes"][-1]}.jpg'), "en", {})


def pages_content():
    cdir = os.path.join(ROOT, "content")
    home = (EN.UI["home_crumb"], "/")
    # credentials
    meta, body = parse_front(open(os.path.join(cdir, "pages", "credentials.md")).read())
    rich_page("/credentials/", meta, body, [home, ("Licences and credentials", None)], ld_type="WebPage",
              extra_ld=[C.org_ld()])
    # references
    meta, body = parse_front(open(os.path.join(cdir, "pages", "references.md")).read())
    _g = {g[0]: g for g in GALLERY}
    _ks = ["astore-markhor-bunji", "astore-markhor-nogareda", "gallery-06", "gallery-01", "gallery-07", "kashmir-markhor-marwan",
           "ibex-hunza-snow", "ibex-valley", "gallery-12", "gallery-09", "gallery-10", "gallery-14", "gallery-17", "ibex-snowpeaks", "gallery-13"]
    _figs = "".join(f'<figure class="tw-item">{picture(k, _g[k][2], "(max-width: 600px) 100vw, 33vw")}<figcaption>{E(_g[k][2])}</figcaption></figure>' for k in _ks if k in _g)
    rich_page("/references/", meta, body, [home, ("About", "/about/"), ("Hunter references", None)], ld_type="WebPage",
              extra_html=section(heading("Trophy photos", "Our hunters in the field", hid="rf-h") + f'<div class="tw-grid">{_figs}</div>', label="rf-h"))
    # hunting packages
    meta, body = parse_front(open(os.path.join(cdir, "pages", "hunting-packages.md")).read())
    pk_ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "Hunting packages in Pakistan",
             "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": SITE + f"/hunts/{h['slug']}/", "name": h["name"]} for i, h in enumerate(EN.HUNTS)]}
    rich_page("/hunting-packages/", meta, body, [home, ("Hunts", "/hunts/"), ("Hunting packages", None)], ld_type="WebPage", extra_ld=[pk_ld],
              extra_html=C.combos_band(EN, label="combos-pk-h", h2="Big 2, Big 3, Big 5 and Big 8 hunting packages"))
    # trout fishing
    meta, body = parse_front(open(os.path.join(cdir, "pages", "trout-fishing.md")).read())
    pics = [("trout-drying", "Brown trout drying on a line beside a mountain lake, Gilgit-Baltistan"),
            ("trout-haul", "A day's catch of wild brown trout from a Gilgit-Baltistan river"),
            ("trout-snow", "Brown trout on fresh snow after an early-spring fishing day")]
    row = section('<div class="photo-row">' + "".join(f'<figure>{picture(n, a, "(max-width: 860px) 100vw, 33vw")}</figure>' for n, a in pics) + '</div>', cls="band-tight")
    trip = {"@context": "https://schema.org", "@type": "TouristTrip", "name": "Guided trout fishing in Gilgit-Baltistan",
            "description": meta["description"], "touristType": "Anglers", "provider": {"@id": C.ORG_ID},
            "itinerary": {"@type": "Place", "name": "Gilgit-Baltistan, Pakistan"}}
    rich_page("/trout-fishing/", meta, body, [home, ("Trout fishing", None)], ld_type="WebPage", extra_ld=[trip], extra_html=row)
    # Big 8 Combo
    meta, body = parse_front(open(os.path.join(cdir, "pages", "pakistan-big-8-combo.md")).read())
    legs = [("Blue sheep", "Shimshal Valley, Hunza"), ("Himalayan ibex", "Upper Hunza"), ("Astore markhor", "Gilgit-Baltistan"),
            ("Kashmir markhor", "Chitral"), ("Sulaiman markhor", "Torghar, Balochistan"), ("Blandford urial", "Dureji"),
            ("Sindh ibex", "Dureji"), ("Punjab urial", "Salt Range, Punjab")]
    big8 = {"@context": "https://schema.org", "@type": "TouristTrip", "@id": SITE + "/pakistan-big-8-combo/#trip",
            "name": "Pakistan Big 8 Combo hunt", "description": meta["description"], "touristType": "Trophy hunters",
            "provider": {"@id": C.ORG_ID}, "image": SITE + f'/assets/img/astore-markhor-bunji-{C.IMAGES["astore-markhor-bunji"]["sizes"][-1]}.jpg',
            "itinerary": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f"{a}, {b}"} for i, (a, b) in enumerate(legs)]},
            "offers": {"@type": "Offer", "description": "Price on request (markhor permits are allocated at government auction each season)", "url": SITE + "/pakistan-big-8-combo/", "seller": {"@id": C.ORG_ID}}}
    rich_page("/pakistan-big-8-combo/", meta, body, [home, ("Packages", "/hunting-packages/"), ("Big 8 Combo", None)], ld_type="WebPage", extra_ld=[big8])
    for slug, crumb, legs, img in [
        ("astore-markhor-himalayan-ibex-combo", "Big 2 North", [("Himalayan ibex", "Upper Hunza"), ("Astore markhor", "Gilgit-Baltistan")], "markhor-snow"),
        ("astore-markhor-ibex-blue-sheep-combo", "Big 3 North: Karakoram Slam", [("Blue sheep", "Shimshal Valley, Hunza"), ("Himalayan ibex", "Upper Hunza"), ("Astore markhor", "Gilgit-Baltistan")], "bluesheep-shimshal"),
        ("pakistan-markhor-slam", "Big 3: Markhor Slam", [("Astore markhor", "Gilgit-Baltistan"), ("Kashmir markhor", "Chitral"), ("Sulaiman markhor", "Torghar, Balochistan")], "gallery-06"),
        ("pakistan-big-5-combo", "Big 5 Combo", [("Blue sheep", "Shimshal Valley, Hunza"), ("Himalayan ibex", "Upper Hunza"), ("Astore markhor", "Gilgit-Baltistan"), ("Blandford urial", "Dureji"), ("Sindh ibex", "Dureji")], "ibex-snowpeaks")]:
        meta, body = parse_front(open(os.path.join(cdir, "pages", f"{slug}.md")).read())
        trip = {"@context": "https://schema.org", "@type": "TouristTrip", "@id": SITE + f"/{slug}/#trip", "name": meta["h1"], "description": meta["description"],
                "touristType": "Trophy hunters", "provider": {"@id": C.ORG_ID}, "image": SITE + f'/assets/img/{img}-{C.IMAGES[img]["sizes"][-1]}.jpg',
                "itinerary": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f"{a}, {b}"} for i, (a, b) in enumerate(legs)]},
                "offers": {"@type": "Offer", "description": "Price on request (markhor permits are allocated at government auction each season)", "url": SITE + f"/{slug}/", "seller": {"@id": C.ORG_ID}}}
        rich_page(f"/{slug}/", meta, body, [home, ("Packages", "/hunting-packages/"), (crumb, None)], ld_type="WebPage", extra_ld=[trip])
    # hunting videos
    page_videos(home)
    build_areas(EN, home)
    # regions
    hub = ("Hunting in Pakistan", "/hunting-in-pakistan/")
    regions = []
    for f in sorted(glob.glob(os.path.join(cdir, "regions", "*.md"))):
        meta, body = parse_front(open(f).read())
        path = f"/{meta['slug']}/"
        regions.append((path, meta))
        rich_page(path, meta, body, [home, hub, (meta["h1"], None)], eyebrow="Hunting regions",
                  byline='By <a href="/about/#naeem-ud-din">Naeem Ud Din</a>, professional hunter · Hunt Venture Safaris, hunting experts in Pakistan since 1996')
    # news
    news = []
    for f in glob.glob(os.path.join(cdir, "news", "*.md")):
        meta, body = parse_front(open(f).read())
        news.append((meta, body))
    news.sort(key=lambda x: (x[0].get("date", ""), x[0].get("pin", "0")), reverse=True)
    ncrumb = ("Blog", "/news/")
    for meta, body in news:
        d = datetime.date.fromisoformat(meta["date"]).strftime("%-d %B %Y")
        upd = (" · Updated " + datetime.date.fromisoformat(meta["updated"]).strftime("%-d %B %Y")) if meta.get("updated") else ""
        guide = meta.get("type") == "guide"
        cred = "professional hunter since 1996, Hunt Venture Safaris" if guide else "Hunt Venture Safaris"
        rich_page(f"/news/{meta['slug']}/", meta, body, [home, ncrumb, (meta["h1"], None)], ld_type="Article" if guide else "NewsArticle",
                  eyebrow="Species guide" if guide else "Blog",
                  byline=f'By <a href="/about/#naeem-ud-din">Naeem Ud Din</a>, {cred} · Published {d}{upd}')
    items = "".join(
        f'<li><a class="guide-link" href="/news/{m["slug"]}/"><span><b>{E(m["h1"])}</b><br><small>{datetime.date.fromisoformat(m["date"]).strftime("%-d %B %Y")} · {E(m.get("description", ""))}</small></span>{icon("arrow")}</a></li>'
        for m, _ in news)
    crumbs = [home, ("Blog", None)]
    html = f'''<div class="wrap page-head">{breadcrumb(EN, crumbs)}{heading(None, "Hunting in Pakistan blog", "Guides, permit auction results and news from licensed hunting experts in Gilgit since 1996.", level=1)}</div>
<section class="band band-tight"><div class="wrap narrow"><ul class="guide-list news-list">{items}</ul></div></section>
{section(C.auction_signup(EN), cls="band-tight", label="signup-h")}
{cta_band(EN, EN.HOME["cta_h2"], EN.HOME["cta_text"])}'''
    write("/news/", page(EN, path="/news/", title="Hunting in Pakistan Blog: Guides, Auctions & News | HVS",
                         description="Hunting in Pakistan blog by licensed hunting experts since 1996: ultimate guides to markhor and ibex hunting, permit auction results, packing lists and conservation.",
                         body=html, alt_path="/es/guias/" if ES else None, alternates={"en": "/news/", "es": "/es/guias/"} if ES else None,
                         ld=[breadcrumb_ld(crumbs), {"@context": "https://schema.org", "@type": "CollectionPage", "url": SITE + "/news/", "name": "News", "publisher": {"@id": C.ORG_ID}}]), "en", {"en": "/news/", "es": "/es/guias/"} if ES else None)
    # planning guide (PDF behind an email sign-up)
    pdf = "/assets/downloads/hvs-pakistan-hunt-planning-guide-2027-28.pdf"
    S = {"eyebrow": "Free PDF guide", "h": "Get the Pakistan Hunt Planning Guide",
         "text": "Leave your email and download the guide straight away. We will also send you the next markhor auction results.",
         "email": "Email address", "name": "Name", "country": "Country", "button": "Download the guide",
         "note": "No newsletters. One email per auction at most; unsubscribe any time by replying.", "privacy": "Privacy",
         "error": "Please enter a valid email address.", "done_h": "Thank you", "done": "Your guide is ready to download."}
    dl = f'<p><a class="hvs-btn hvs-btn-primary" href="{pdf}" download>{icon("arrow")} Download the PDF (9 pages)</a></p>'
    box = C.auction_signup(EN, S=S, box_id="guide-signup", hid="guide-h", done_extra=dl)
    meta = {"title": "Free Pakistan Hunt Planning Guide 2027–28 (PDF) | HVS",
            "description": "Free 9-page PDF: hunts, seasons, 2027–28 prices, markhor auction results, permits, CITES, firearms, travel, kit list and booking timeline for hunting in Pakistan.",
            "h1": "Pakistan Hunt Planning Guide 2027–28", "image": "hero-karakoram", "image_alt": "Snow-covered Karakoram peaks at dusk",
            "lede": "Everything you need to plan a hunt in Pakistan in one free, 9-page PDF, written by our professional hunters in Gilgit."}
    body = """## What is inside

- **The hunts:** seven species in four regions, with areas, best months and hunt lengths
- **Seasons:** legal and recommended periods for 2027–28, weather and how far ahead to book
- **Prices:** our 2027–28 rates and exactly what is and is not included
- **Markhor auctions:** results from Gilgit-Baltistan and Chitral, and our outlook for 2027–28
- **Permits, CITES and trophy export**, and **bringing your rifle**
- **Travel, fitness and a kit checklist**
- **Booking terms and a month-by-month planning timeline**
"""
    rich_page("/pakistan-hunt-planning-guide/", meta, body, [home, hub, ("Planning guide (PDF)", None)], ld_type="WebPage",
              alternates={"en": "/pakistan-hunt-planning-guide/", "es": "/es/guia-de-planificacion/"} if ES else None,
              extra_html=section(box, cls="band-tight", label="guide-h"))
    return regions


MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_es(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def pages_content_es():
    """Spanish versions of the packages, credentials and species-guide pages (content/es/)."""
    if not ES:
        return
    cdir = os.path.join(ROOT, "content", "es")
    home = (ES.UI["home_crumb"], "/es/")
    build_areas(ES, home)
    for f in sorted(glob.glob(os.path.join(cdir, "pages", "*.md"))):
        meta, body = parse_front(open(f).read())
        path = f"/es/{meta['slug']}/"
        extra = [C.org_ld()]
        if meta["slug"] == "paquetes-de-caza":
            extra = [{"@context": "https://schema.org", "@type": "ItemList", "name": "Paquetes de caza en Pakistán", "inLanguage": "es-ES",
                      "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": SITE + ES.PATHS["hunt"].format(slug=h["path_slug"]), "name": h["name"]}
                                          for i, h in enumerate(ES.HUNTS)]}]
            crumbs = [home, (ES.UI.get("nav_hunts", "Cacerías"), ES.PATHS["hunts"]), (meta["h1"], None)]
        else:
            crumbs = [home, (meta["h1"], None)]
        rich_page(path, meta, body, crumbs, ld_type="WebPage", extra_ld=extra, L=ES,
                  extra_html=C.combos_band(ES, label="combos-pk-h", h2="Paquetes Big 2, Big 3, Big 5 y Big 8") if meta["slug"] == "paquetes-de-caza" else "")
    guides = []
    for f in glob.glob(os.path.join(cdir, "guias", "*.md")):
        meta, body = parse_front(open(f).read())
        guides.append((meta, body))
    guides.sort(key=lambda x: (x[0].get("pin", "0"), x[0].get("date", "")), reverse=True)
    gcrumb = ("Guías de caza", ES.PATHS["guides"])
    for meta, body in guides:
        rich_page(f"{ES.PATHS['guides']}{meta['slug']}/", meta, body, [home, gcrumb, (meta["h1"], None)], ld_type="NewsArticle", eyebrow="Guías de caza", L=ES,
                  byline=f'Por <a href="/about/#naeem-ud-din">Naeem Ud Din</a>, Hunt Venture Safaris · Publicado el {fecha_es(meta["date"])}')
    items = "".join(
        f'<li><a class="guide-link" href="{ES.PATHS["guides"]}{m["slug"]}/"><span><b>{E(m["h1"])}</b><br><small>{E(m.get("description", ""))}</small></span>{icon("arrow")}</a></li>'
        for m, _ in guides)
    items += f'<li><a class="guide-link" href="/es/caza-en-asia/"><span><b>Cazar en Asia: por qué Pakistán</b><br><small>Los tres markhor, el íbice del Himalaya, el carnero azul y los urial: especies, temporadas, precios y viaje desde España.</small></span>{icon("arrow")}</a></li>'
    items += f'<li><a class="guide-link" href="/es/paquetes-de-caza/"><span><b>Paquetes y combinaciones de caza en Pakistán</b><br><small>Precios 2027–28 por especie y combinaciones en un solo viaje.</small></span>{icon("arrow")}</a></li>'
    # planning guide PDF (Spanish edition) behind the same email sign-up
    pdf = "/assets/downloads/hvs-guia-caza-pakistan-2027-28.pdf"
    S = {"eyebrow": "Guía gratuita en PDF", "h": "Descargue la guía para planificar su cacería",
         "text": "Déjenos su correo y descargue la guía al momento. También le enviaremos los próximos resultados de las subastas de markhor.",
         "email": "Correo electrónico", "name": "Nombre", "country": "País", "button": "Descargar la guía",
         "note": "Sin boletines. Como mucho un correo por subasta; puede darse de baja respondiendo.", "privacy": "Privacidad",
         "error": "Introduzca un correo electrónico válido.", "done_h": "Gracias", "done": "Su guía está lista para descargar."}
    dl = f'<p><a class="hvs-btn hvs-btn-primary" href="{pdf}" download>{icon("arrow")} Descargar el PDF (9 páginas)</a></p>'
    box = C.auction_signup(ES, S=S, box_id="guide-signup", hid="guide-h", done_extra=dl)
    meta = {"title": "Guía gratuita para cazar en Pakistán 2027–28 (PDF) | HVS",
            "description": "PDF gratuito de 9 páginas: cacerías, temporadas, precios 2027–28, subastas de markhor, permisos, CITES, rifle, viaje, lista de equipo y calendario de reserva para cazar en Pakistán.",
            "h1": "Guía para planificar su cacería en Pakistán 2027–28", "image": "hero-karakoram", "image_alt": "Cumbres nevadas del Karakórum al anochecer",
            "lede": "Todo lo necesario para planificar una cacería en Pakistán en un PDF gratuito de 9 páginas, escrito por nuestros cazadores profesionales en Gilgit."}
    body = """## Qué contiene

- **Las cacerías:** siete especies en cuatro regiones, con zonas, mejores meses y duración
- **Temporadas:** periodos legales y recomendados para 2027–28, el tiempo y con cuánta antelación reservar
- **Precios:** nuestras tarifas 2027–28 y qué incluyen exactamente
- **Subastas de markhor:** resultados de Gilgit-Baltistán y Chitral, y nuestra previsión para 2027–28
- **Permisos, CITES y exportación del trofeo**, y **viajar con su rifle**
- **Viaje, forma física y lista de equipo**
- **Condiciones de reserva y calendario de planificación mes a mes**
"""
    rich_page(ES.PATHS["planguide"], meta, body, [home, ("Guía de planificación (PDF)", None)], ld_type="WebPage", L=ES,
              alternates={"en": EN.PATHS["planguide"], "es": ES.PATHS["planguide"]}, extra_html=section(box, cls="band-tight", label="guide-h"))

    crumbs = [home, ("Guías de caza", None)]
    alts = {"en": "/news/", "es": ES.PATHS["guides"]}
    html = f'''<div class="wrap page-head">{breadcrumb(ES, crumbs)}{heading(None, "Guías de caza en Pakistán", "Guías completas por especie, escritas por nuestros cazadores profesionales en Gilgit: zonas, permisos, temporadas, precios y cómo reservar.", level=1)}</div>
<section class="band band-tight"><div class="wrap narrow"><ul class="guide-list news-list">{items}</ul></div></section>
{cta_band(ES, ES.HOME["cta_h2"], ES.HOME["cta_text"])}'''
    write(ES.PATHS["guides"], page(ES, path=ES.PATHS["guides"], title="Guías de caza en Pakistán: markhor, íbice, carnero azul y urial | HVS",
                                   description="Guías completas para cazar en Pakistán con un outfitter con licencia desde 1996: markhor, íbice del Himalaya, carnero azul, íbice de Sind y urial. Permisos, temporadas y precios.",
                                   body=html, alt_path="/news/", alternates=alts,
                                   ld=[breadcrumb_ld(crumbs), {"@context": "https://schema.org", "@type": "CollectionPage", "url": SITE + ES.PATHS["guides"], "name": "Guías de caza en Pakistán", "inLanguage": "es-ES", "publisher": {"@id": C.ORG_ID}}]), "es", alts)


HUNT_GUIDES_ES = {
    "astore-markhor": ("caza-markhor-pakistan-guia-completa", "Caza legal del markhor en Pakistán: la guía completa"),
    "kashmir-markhor": ("caza-markhor-pakistan-guia-completa", "Caza legal del markhor en Pakistán: la guía completa"),
    "sulaiman-markhor": ("caza-markhor-pakistan-guia-completa", "Caza legal del markhor en Pakistán: la guía completa"),
    "himalayan-ibex": ("caza-ibice-himalaya-pakistan-guia-completa", "Caza del íbice del Himalaya en Pakistán: la guía completa"),
    "blue-sheep": ("caza-carnero-azul-pakistan-guia-completa", "Caza del carnero azul en Pakistán: la guía completa"),
    "blanford-urial-sindh-ibex": ("caza-ibice-sind-urial-blanford-pakistan-guia-completa", "Caza del íbice de Sind y el urial de Blandford en Pakistán: la guía completa"),
    "punjab-urial": ("caza-urial-punjab-pakistan-guia-completa", "Caza del urial del Punjab en Pakistán: la guía completa"),
}


HUNT_GUIDES = {
    "astore-markhor": ("licensed-markhor-hunting-pakistan-ultimate-guide", "Markhor hunting in Pakistan: the ultimate guide"),
    "kashmir-markhor": ("licensed-markhor-hunting-pakistan-ultimate-guide", "Markhor hunting in Pakistan: the ultimate guide"),
    "sulaiman-markhor": ("licensed-markhor-hunting-pakistan-ultimate-guide", "Markhor hunting in Pakistan: the ultimate guide"),
    "himalayan-ibex": ("himalayan-ibex-hunting-pakistan-ultimate-guide", "Himalayan ibex hunting in Pakistan: the ultimate guide"),
    "blue-sheep": ("blue-sheep-hunting-pakistan-ultimate-guide", "Blue sheep hunting in Pakistan: the ultimate guide"),
    "blanford-urial-sindh-ibex": ("sindh-ibex-hunting-pakistan-ultimate-guide", "Sindh ibex hunting in Pakistan: the ultimate guide"),
    "blanford-urial": ("blanford-urial-hunting-pakistan-ultimate-guide", "Blanford urial hunting in Pakistan: the ultimate guide"),
    "punjab-urial": ("punjab-urial-hunting-pakistan-ultimate-guide", "Punjab urial hunting in Pakistan: the ultimate guide"),
}


def pages_en_only():
    page_about()
    pages_content()
    prose_page("/conservation/", "Conservation and Community Hunting Areas | HVS",
               "How regulated trophy hunting works in community-controlled areas of Gilgit-Baltistan, and how hunts contribute to wildlife and local communities.",
               "Conservation and community hunting areas", "Trophy hunting in Gilgit-Baltistan is regulated, limited and run with the communities who live alongside the wildlife.",
               md(CONSERVATION_MD), "Conservation", current="conservation", ld_type="Article", image=("ibex-group", "Hunters and local guides beneath the peaks of Hunza"))
    prose_page("/agents/", "For Booking Agents and Hunting Consultants | HVS",
               "Sell Pakistan hunts with a licensed outfitter (ID-2087, since 1996): all 7 species, 2027–28 prices, markhor auction process, trade rates and hunt sheets in English and Spanish.",
               "For booking agents and hunting consultants", "Sell hunts in Pakistan with an outfitter that handles permits, paperwork and the mountain.",
               md(AGENTS_MD).replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>"), "Booking agents")
    page_tours()
    prose_page("/privacy/", "Privacy Policy | Hunt Venture Safaris",
               "How Hunt Venture Safaris collects and uses the details you send through our enquiry form, email and WhatsApp.",
               "Privacy policy", f"Last updated {datetime.date.today().strftime('%-d %B %Y')}.", md(PRIVACY_MD), "Privacy")


CONSERVATION_MD = """
## Community-controlled hunting areas

Our hunts in Gilgit-Baltistan take place in community-controlled hunting areas. The communities who live alongside the markhor, ibex and blue sheep protect them, through village game watchers and limits on grazing and poaching, and they share in the income that regulated hunting brings.

## How permits are allocated

The number of trophy permits is set by the wildlife authorities each season. Permits are then allocated to licensed Pakistani outfitters through an open government auction. Our rates are based on the permit fees for the season; you can read more in our guide to [permits and CITES](/hunting-in-pakistan/permits-and-cites/).

## Where the money goes

Most of the permit fee goes to the communities of the valley where the animal is hunted. Dawn reported that around 80% of trophy hunting revenue in Gilgit-Baltistan went to local communities in the 2025–26 season ([Dawn](https://www.dawn.com/news/1939432)). Communities use this income for conservation and for local needs such as schools and water schemes.

## Our responsibilities in the field

- We hunt only within the permit, the area and the season set by the authorities.
- Our guides work with the community's own game watchers to select a mature animal.
- We respect the animal: field care, skinning, salting and packing are done carefully by our team, and the trophy permit formalities are completed before export.
- We keep camps clean and employ guides, cooks and porters from the area.

Every hunt contributes to the conservation of these species and to the development of the communities who protect them.
"""

AGENTS_MD = """
> **In short:** Hunt Venture Safaris (Pvt) Limited is a licensed outfitter in Gilgit (Govt. Licence ID-2087), hunting since 1996. We run all seven of Pakistan's main trophy hunts and handle everything in the country, from the permit auction to the trophy export paperwork. Agents get trade rates, hunt sheets and photos for their marketing.

## Why agents work with us

- **Licensed and registered:** Hunt Venture Safaris (Pvt) Limited, Govt. Licence ID-2087, registered with SECP, DTS, PATO and GBATO, SCI member. Check us on our [credentials page](/credentials/).
- **One experienced professional hunter:** every hunt is led by [Naeem Ud Din](/about/#naeem-ud-din). 99% of the hunts he has led have ended with a trophy, and our team has guided more than 100 hunts.
- **Clients who come back with trophies:** hunters from Austria, Spain, Germany, Italy, Lebanon and the USA. See our [hunter references](/references/); we can put your client in touch with a past client from their country.
- **Everything in-country handled:** trophy permits, provincial licences, firearm import and export documents, visa assistance, transfers, flights to Gilgit, 4x4 transport, camps, guides and trophy preparation.
- **Quick replies:** we usually reply within 10–15 minutes.
- **English and Spanish:** our full website is in both languages, so your Spanish-speaking clients can read every hunt in their own language.

## Hunts and prices for season 2027–28

Public prices per hunter, with the exportable trophy permit and provincial licence included. Trade rates are sent with the agent pack.

| Hunt | Area | Best period | Length | Public price |
|---|---|---|---|---|
| [Himalayan ibex](/hunts/himalayan-ibex/) | Upper Hunza, Karambar; other areas on request | Mid Nov – mid Feb | 10–12 days | from US$26,800 |
| [Blue sheep](/hunts/blue-sheep/) | Shimshal Valley | Nov, Mar, Apr | 15–16 days | from US$57,400 |
| [Blanford urial + Sindh ibex](/hunts/blanford-urial-sindh-ibex/) | Dureji | Dec – Jan | 9 days | from US$61,000 |
| Sindh ibex only | Dureji | Dec – Jan | 5 days | from US$42,000 |
| Blanford urial only | Dureji | Dec – Jan | 7 days | from US$49,000 |
| [Punjab urial](/hunts/punjab-urial/) | Kala Bagh, Jhelum, Padri | Dec – Mar | up to 5 hunting days | on request |
| [Astore markhor](/hunts/astore-markhor/) | Bunji, Haramosh, SKB, Sai Juglote and others | Mid Nov – mid Feb | 20 days (15 hunting) | after the permit auction |
| [Kashmir markhor](/hunts/kashmir-markhor/) | Toshi Shasha and Gehrait, Chitral | Dec – Feb | about 12 days | after the permit auction |
| [Sulaiman markhor](/hunts/sulaiman-markhor/) | Torghar, Balochistan | set on the permit | about 10 days | after the permit auction |
| Non-hunting companion | any hunt | | | US$5,000 |

Combinations such as markhor + ibex, ibex + blue sheep, or the [Pakistan Big 5 and Big 8](/hunting-packages/) are quoted on request. See every [hunting area we cover](/hunting-areas/), including the full lists of [Astore markhor areas](/hunting-in-pakistan/astore-markhor-hunting-areas/) and [Himalayan ibex areas](/hunting-in-pakistan/himalayan-ibex-hunting-areas/).

## How markhor permits work

Markhor is the hunt agents ask about most, and it works differently from the others.

1. **Each autumn the government sells the permits.** Gilgit-Baltistan auctions its few Astore markhor permits in Gilgit, usually in September or October; Chitral and Balochistan sell theirs by auction or tender. Each permit is for a named area and season.
2. **Tell us before the auction.** Send us your client's species, preferred area and budget before the auction, so we can bid for the right area.
3. **We bid and confirm.** Once we win the permit, we send one all-inclusive rate for the hunt.
4. **A 70% deposit confirms the hunt.**

Recent permit prices: Astore markhor US$294,000 to US$356,000 in 2026–27; full history in [markhor hunting price](/hunting-in-pakistan/markhor-hunting-price/) and this season's results in the [2026–27 hunt reports](/news/hunting-season-2026-27-hunt-reports/).

## How a booking works

1. **You send the enquiry:** client name, hunt, dates and number of hunters and companions.
2. **We confirm availability and the rate,** and send the hunt sheet for your client.
3. **Deposit:** a 70% deposit, paid within 15 days of booking, confirms the hunt; the balance is due 30 days before the hunt starts.
4. **Paperwork:** we prepare the visa support letter and the firearm import and export documents. Your client sends us passport and rifle details.
5. **The hunt:** we meet the client at Islamabad (or Karachi for Dureji) and look after them until they leave Pakistan.
6. **After the hunt:** we skin, salt and pack the trophy and complete the trophy permit formalities. Export shipping and customs are arranged separately.

## What you get in the agent pack

- Hunt sheets for 2027–28
- Trade rates for every hunt and combination
- Trophy photos from our hunts, and links to our [hunting videos](/videos/)
- Our licence and registration documents

## Ask for the agent pack

Email [huntventuresafaris@gmail.com](mailto:huntventuresafaris@gmail.com) or message us on WhatsApp at +92 311 166 7829 with your agency name and the hunts you sell. We will send the agent pack.

We also exhibit at Cinegética in Spain. If we met at the fair, mention it when you write.
"""

TOURS_MD = """
## Tours and trekking

From Gilgit we organise tours and treks through the valleys of the Karakoram, Himalaya and Hindu Kush, with guides, transport and camps arranged by our own team.

## Jeep safaris

Jeep safaris along the Karakoram Highway and into the side valleys, for travellers who want to see the mountains without long days on foot.

## Mountaineering expeditions

Support for mountaineering expeditions in northern Pakistan: permits, liaison, transport, porters and base-camp logistics.

## For companions on a hunt

Non-hunting companions can join a hunt or spend some of the time touring. Tell us who is travelling and we will plan both.

## Ask for an itinerary

Routes and dates depend on the season and your interests. Email [huntventuresafaris@gmail.com](mailto:huntventuresafaris@gmail.com) or message us on WhatsApp at +92 311 166 7829 and we will send an itinerary.
"""

PRIVACY_MD = """
## Who we are

Hunt Venture Safaris (Pvt) Limited, Hotel Riveria, River View Road, Chinar Bagh, Gilgit, Gilgit-Baltistan, Pakistan – 15100. Email: huntventuresafaris@gmail.com.

## What we collect

When you send an enquiry through our website, by email or on WhatsApp, we receive the details you choose to give us: your name, email address, phone or WhatsApp number, country, the hunts and dates you are interested in, the size of your party and any message you write.

The enquiry form on this website does not store your details on our website. It prepares a message that you send to us yourself, by WhatsApp or email.

If you sign up for our markhor auction results, we store the email address, name and country you give us, and the page you signed up from, in a Google Form and Google Sheet in our company Google account.

## How we use it

We use your details only to reply to your enquiry, to plan and book your hunt or trip, and to arrange the permits, documents and travel it needs. To do this we may share the necessary details with Pakistani government authorities (for permits, licences and firearm documents) and with airlines, hotels and transport providers involved in your trip.

We use auction sign-ups only to email you the results of the markhor permit auction and the permits we have available, about once a year. Reply to any of these emails to be removed from the list.

We do not sell your details or use them for advertising.

## How long we keep it

We keep enquiry details for as long as we need them to reply and, if you book, for as long as the law requires us to keep booking records.

## Your choices

You can ask us at any time what details we hold about you, ask us to correct them or ask us to delete them. Email huntventuresafaris@gmail.com.

## Third-party services

If you contact us on WhatsApp or by email, those services process your message under their own privacy policies. This website uses fonts from Google Fonts. Auction sign-ups are stored with Google Forms and Google Sheets. We count visits with Vercel Web Analytics, which does not use cookies and does not record your name, email or other personal details.
"""


# ---------------------------------------------------------------- guides (markdown files)

def parse_front(text):
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    meta, body = {}, text
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"')
        body = m.group(2)
    return meta, body


def pages_guides():
    gdir = os.path.join(ROOT, "content", "guides")
    files = sorted(glob.glob(os.path.join(gdir, "*.md")))
    if not files:
        return []
    U = EN.UI
    G = EN.GUIDE_UI
    guides = {}
    for f in files:
        meta, body = parse_front(open(f).read())
        guides[meta.get("slug", os.path.basename(f)[:-3])] = (meta, body)
    for slug, (meta, body) in guides.items():
        hub = slug == "hunting-in-pakistan"
        path = "/hunting-in-pakistan/" if hub else f"/hunting-in-pakistan/{slug}/"
        html_body = md(body)
        html_body = re.sub(r'<table>', '<div class="table-wrap"><table>', html_body).replace("</table>", "</table></div>")
        html_body = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" rel="noopener"', html_body)
        hub_title = guides.get("hunting-in-pakistan", ({"h1": "Hunting in Pakistan"}, ""))[0].get("h1", "Hunting in Pakistan")
        crumbs = [(U["home_crumb"], "/"), (meta.get("h1", slug), None)] if hub else [(U["home_crumb"], "/"), ("Hunting in Pakistan", "/hunting-in-pakistan/"), (meta.get("h1", slug), None)]
        related = [s.strip() for s in meta.get("related_hunts", "").split(",") if s.strip() in EN.BY]
        rel = "".join(C.hunt_card(EN, EN.BY[s]) for s in related[:3])
        others = [(s, m.get("h1", s)) for s, (m, _) in guides.items() if s not in (slug, "hunting-in-pakistan")]
        side = "".join(f'<li><a class="guide-link" href="/hunting-in-pakistan/{s}/"><span>{E(t)}</span>{icon("arrow")}</a></li>' for s, t in others)
        upd = meta.get("updated")
        upd_txt = (f'<p class="updated">By <a href="/about/#naeem-ud-din">Naeem Ud Din</a>, professional hunter · Hunt Venture Safaris, hunting experts in Pakistan since 1996'
                   + (f' · {E(G["updated"])} {datetime.date.fromisoformat(upd).strftime("%-d %B %Y")}' if upd else "") + '</p>')
        qhref = E("/plan-your-hunt/" + (("?hunt=" + ",".join(related)) if related else ""))
        gwa = wa_link(f"Hello Hunt Venture Safaris, I read your page \"{meta.get('h1', slug)}\" and would like a quote for a hunt.")
        g_actions = (f'<div class="hero-actions page-actions"><a class="hvs-btn hvs-btn-primary hvs-btn-lg" href="{qhref}">Get a quote for your hunt</a>'
                     f'<a class="hvs-btn hvs-btn-secondary hvs-btn-lg" href="{gwa}" rel="noopener">{icon("chat")} Ask on WhatsApp</a></div>')
        g_box = (f'<div class="quote-box"><h2 class="h3">Ready to hunt?</h2><p>Tell us the species and your dates, and we will send you a full quote with the permit included.</p>'
                 f'<p><a class="hvs-btn hvs-btn-primary" href="{qhref}">Get a quote</a></p><p><a class="hvs-btn hvs-btn-secondary" href="{gwa}" rel="noopener">{icon("chat")} WhatsApp</a></p></div>')
        g_sticky = (f'<div class="sticky-bar"><a class="hvs-btn hvs-btn-primary" href="{qhref}">Get a quote</a>'
                    f'<a class="hvs-btn hvs-btn-secondary" href="{gwa}" rel="noopener">{icon("chat")} WhatsApp</a></div>')
        body_html = f'''<div class="wrap page-head">{breadcrumb(EN, crumbs)}{heading("Hunting in Pakistan" if not hub else None, meta.get("h1", slug), meta.get("lede"), level=1)}{upd_txt}{g_actions}</div>
<section class="band band-tight"><div class="wrap guide-grid">
  <article class="prose">{html_body}</article>
  <aside class="guide-aside">{g_box}<h2 class="h3">{E(G["back_hub"] if not hub else "Guides")}</h2><ul class="guide-list">{side}</ul>{'' if hub else f'<p><a class="hvs-btn hvs-btn-tertiary" href="/hunting-in-pakistan/">{E(G["back_hub"])} {icon("arrow")}</a></p>'}</aside>
</div></section>
{section(C.auction_signup(EN), cls="band-tight", label="signup-h") if slug == "astore-markhor-hunting-cost" else ""}
{section(heading(None, G["related_hunts"], hid="gr-h") + f'<div class="card-grid">{rel}</div>', cls="band-deep", label="gr-h") if rel else ""}
{cta_band(EN, EN.HOME["cta_h2"], EN.HOME["cta_text"])}'''
        ld = [breadcrumb_ld(crumbs), {"@context": "https://schema.org", "@type": "CollectionPage" if hub else "Article",
              "headline": meta.get("h1", slug), "description": meta.get("description", ""), "url": SITE + path,
              "inLanguage": "en-GB", "author": {"@id": C.person_id(TEAM[0])}, "publisher": {"@id": C.ORG_ID},
              **({"dateModified": upd} if upd else {})}]
        faq_m = re.search(r"^## (?:Frequently asked questions|Preguntas frecuentes)\n(.*?)(?=^## |\Z)", body, re.S | re.M)
        if faq_m:
            qas = re.findall(r"^### (.+?)\n\n(.+?)(?=\n\n### |\n*\Z)", faq_m.group(1).strip() + "\n", re.S | re.M)
            if qas:
                strip = lambda t: re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t).replace("*", "").strip()
                ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                    {"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in qas]})
        write(path, page(EN, path=path, title=meta.get("title", slug), description=meta.get("description", ""), body=body_html,
                         current="planning", ld=ld, sticky=g_sticky), "en")
    return list(guides)


def page_404():
    body = f'''<div class="wrap page-head page-head-center">{heading("404", "We could not find that page", "The page may have moved. These links will get you back on track.", level=1, center=True)}
<p class="center-actions"><a class="hvs-btn hvs-btn-primary hvs-btn-lg" href="/hunts/">See the hunts</a><a class="hvs-btn hvs-btn-secondary hvs-btn-lg" href="/">Home</a><a class="hvs-btn hvs-btn-secondary hvs-btn-lg" href="/contact/">Contact</a></p></div>'''
    fp = os.path.join(OUT, "404.html")
    open(fp, "w").write(page(EN, path="/404", title="Page not found | Hunt Venture Safaris", description="Page not found.", body=body, noindex=True))


# ---------------------------------------------------------------- sitemap, robots, vercel

def write_meta():
    urls = []
    for path, lang, alts, noindex in PAGES:
        if noindex:
            continue
        links = ""
        if alts:
            links = "".join(f'<xhtml:link rel="alternate" hreflang="{k}" href="{SITE}{v}"/>' for k, v in alts.items())
            if "en" in alts:
                links += f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{alts["en"]}"/>'
        urls.append(f"  <url><loc>{SITE}{path}</loc><lastmod>{TODAY}</lastmod>{links}</url>")
    sm = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
          + "\n".join(urls) + "\n</urlset>\n")
    open(os.path.join(OUT, "sitemap.xml"), "w").write(sm)
    # Yandex Webmaster ownership verification
    open(os.path.join(OUT, "yandex_ac0b305b7b774546.html"), "w").write('<html>\n    <head>\n        <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">\n    </head>\n    <body>Verification: ac0b305b7b774546</body>\n</html>\n')
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nDisallow: /thank-you/\nDisallow: /es/gracias/\nDisallow: /go/\n\nSitemap: {SITE}/sitemap.xml\n")
    write_whatsapp_hop()


def write_whatsapp_hop():
    """/go/whatsapp/: counts a WhatsApp tap as a Vercel page view (tagged with the page it came from in utm_content),
    then forwards to our own WhatsApp number only. Works on the Hobby plan, which has no custom events."""
    digits = COMPANY["whatsapp_digits"]
    html = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Opening WhatsApp | Hunt Venture Safaris</title>
<style>body{{font-family:system-ui,sans-serif;display:grid;place-items:center;min-height:100vh;margin:0;color:#222}}a{{color:#1f6b3a}}</style>
<script>window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};</script>
<script defer src="/_vercel/insights/script.js" id="va-script"></script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-9JTYY8MBJT"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-9JTYY8MBJT',{{client_storage:'none',anonymize_ip:true}});</script>
</head>
<body><p>Opening WhatsApp… <a id="wa" href="https://wa.me/{digits}">Tap here if it does not open</a>.</p>
<script>(function () {{
  var t = (new URLSearchParams(location.search).get("t") || "").slice(0, 500);
  var u = "https://wa.me/{digits}" + (t ? "?text=" + encodeURIComponent(t) : "");
  document.getElementById("wa").href = u;
  var done = false, go = function () {{ if (!done) {{ done = true; location.replace(u); }} }};
  var s = document.getElementById("va-script");
  s.addEventListener("load", function () {{ setTimeout(go, 500); }});
  s.addEventListener("error", go);
  setTimeout(go, 2000);
}})();</script></body></html>
'''
    d = os.path.join(OUT, "go", "whatsapp")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(html)
    # one copy per site page (/go/whatsapp/<page path>/), so Vercel Analytics shows which page each tap came from
    # (the Hobby plan reports paths, not UTM tags)
    targets = {"home"}
    for root, dirs, files in os.walk(OUT):
        rel = os.path.relpath(root, OUT)
        if "index.html" in files and rel != "." and not rel.startswith(("go", "assets", "gone", "thank-you", "es/gracias")):
            targets.add(rel.replace(os.sep, "/"))
    for t in targets:
        td = os.path.join(d, *t.split("/"))
        os.makedirs(td, exist_ok=True)
        open(os.path.join(td, "index.html"), "w").write(html)


def copy_assets():
    dst = os.path.join(OUT, "assets")
    for sub in ("css", "js", "img", "brand", "downloads"):
        s = os.path.join(ROOT, "assets", sub)
        if os.path.isdir(s):
            shutil.copytree(s, os.path.join(dst, sub), ignore=shutil.ignore_patterns("_*.json"))
    # site.css/js live in build/static
    for f in glob.glob(os.path.join(ROOT, "build", "static", "*")):
        sub = "css" if f.endswith(".css") else "js"
        os.makedirs(os.path.join(dst, sub), exist_ok=True)
        shutil.copy(f, os.path.join(dst, sub, os.path.basename(f)))
    # self-hosted fonts (latin subsets from Fontsource, OFL)
    shutil.copytree(os.path.join(ROOT, "assets", "fonts"), os.path.join(dst, "fonts"))
    fontface = ("@font-face{font-family:'Public Sans';font-style:normal;font-weight:100 900;font-display:swap;src:url(/assets/fonts/public-sans-var.woff2) format('woff2')}"
                "@font-face{font-family:'Public Sans';font-style:italic;font-weight:100 900;font-display:swap;src:url(/assets/fonts/public-sans-var-italic.woff2) format('woff2')}"
                "@font-face{font-family:'Libre Caslon Display';font-style:normal;font-weight:400;font-display:swap;src:url(/assets/fonts/libre-caslon-display.woff2) format('woff2')}")
    # one combined, minified stylesheet: fewer render-blocking requests
    parts = [fontface]
    for f in ("tokens.css", "components.css", "site.css"):
        t = open(os.path.join(dst, "css", f)).read()
        parts.append(re.sub(r'@import url\([^)]*\);\s*', '', t))
    css = "\n".join(parts)
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    css = re.sub(r'\s+', ' ', css)
    css = re.sub(r'\s*([{}:;,>])\s*', r'\1', css).replace(';}', '}')
    open(os.path.join(dst, "css", "hvs.css"), "w").write(css)
    shutil.copy(os.path.join(ROOT, "assets", "brand", "favicon-32.png"), os.path.join(OUT, "favicon.ico"))


def version_assets():
    """Add ?v=<content hash> to CSS/JS links so visitors get new files after each update (assets are cached 7 days)."""
    import hashlib
    vers = {}
    for f in glob.glob(os.path.join(OUT, "assets", "css", "*.css")) + glob.glob(os.path.join(OUT, "assets", "js", "*.js")):
        rel = "/" + os.path.relpath(f, OUT).replace(os.sep, "/")
        vers[rel] = hashlib.md5(open(f, "rb").read()).hexdigest()[:8]
    for f in glob.glob(os.path.join(OUT, "**", "*.html"), recursive=True):
        t = open(f, encoding="utf-8").read()
        n = re.sub(r'(href|src)="(/assets/(?:css|js)/[^"?]+)"', lambda m: f'{m.group(1)}="{m.group(2)}?v={vers[m.group(2)]}"' if m.group(2) in vers else m.group(0), t)
        if n != t:
            open(f, "w", encoding="utf-8").write(n)



EXTRA_LANGS = {"ru": ("ru-RU", "ru_RU", "Главная", "Узнать цену"), "tr": ("tr-TR", "tr_TR", "Ana sayfa", "Fiyat alın")}


def pages_extra_langs():
    """Russian and Turkish landing pages (/ru/, /tr/) on the English layout, tied to their English twins by hreflang."""
    by_path = {p[0]: p for p in PAGES}
    items, extra = [], {}
    for code in EXTRA_LANGS:
        for f in sorted(glob.glob(os.path.join(ROOT, "content", code, "*.md"))):
            meta, body = parse_front(open(f).read())
            path = f"/{code}/{meta['slug']}/"
            items.append((code, meta, body, path))
            if meta.get("en"):
                extra.setdefault(meta["en"], {})[code] = path
    for code, meta, body, path in items:
        html_lang, locale, home_lbl, quote_lbl = EXTRA_LANGS[code]
        Lx = types.SimpleNamespace(**vars(EN))
        Lx.LANG, Lx.HTML_LANG = code, html_lang
        T = CHROME[code]
        Lx.UI = {**EN.UI, **T["UI"]}
        Lx.HOME = {**EN.HOME, **T["HOME"]}
        Lx.PATHS = {**EN.PATHS, **T["PATHS"]}
        Lx.HUNTS = []
        for h in EN.HUNTS:  # copies: EN's hunt dicts stay untouched
            name, card, best, dur, alt, region = T["HUNTS"][h["slug"]]
            Lx.HUNTS.append({**h, "name": name, "card": card, "best": best, "duration": dur, "alt_text": alt, "region": region,
                             "path_slug": T["HUNT_PATHS"].get(h["slug"], f"/hunts/{h['slug']}/")})
        Lx.BY = {h["slug"]: h for h in Lx.HUNTS}
        en = meta.get("en")
        base = by_path[en][2] if en in by_path and by_path[en][2] else ({"en": en} if en else {})
        alts = {**base, **extra.get(en, {}), code: path}
        rich_page(path, meta, body, [(home_lbl, "/"), (meta["h1"], None)], ld_type="Article", L=Lx, alternates=alts)
        fp = os.path.join(OUT, path.strip("/"), "index.html")
        h = open(fp).read()
        h = h.replace('content="en_GB"', f'content="{locale}"').replace('"inLanguage": "en-GB"', f'"inLanguage": "{html_lang}"')
        open(fp, "w").write(h)
    # add the new languages to the English page and its Spanish twin
    for en, add in extra.items():
        if en not in by_path:
            continue
        shared = by_path[en][2]
        targets = [en] + ([shared["es"]] if shared.get("es") else [])
        had = bool(shared)
        tags = "".join(f'<link rel="alternate" hreflang="{c}" href="{SITE}{pth}">' for c, pth in add.items())
        if not had:
            tags = f'<link rel="alternate" hreflang="en" href="{SITE}{en}">' + tags + f'<link rel="alternate" hreflang="x-default" href="{SITE}{en}">'
        shared.update({"en": en, **add})
        for t in targets:
            tfp = os.path.join(OUT, t.strip("/"), "index.html")
            if os.path.exists(tfp):
                th = open(tfp).read()
                open(tfp, "w").write(th.replace('<meta property="og:type"', tags + '\n<meta property="og:type"', 1))
            for pg in PAGES:
                if pg[0] == t and pg[2] is not shared:
                    pg[2].update(add)

def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    copy_assets()
    if ES:
        TWINS.update(_es_twins())
    for L in LANGS:
        page_home(L); page_hunts(L)
        for h in L.HUNTS:
            page_hunt(L, h)
        page_plan(L); page_thanks(L); page_contact(L); page_cinegetica(L); page_gallery(L)
    pages_en_only()
    pages_content_es()
    g = pages_guides()
    pages_extra_langs()
    page_404()
    write_meta()
    version_assets()
    print(f"Built {len(PAGES)} pages ({'with' if ES else 'without'} Spanish; {len(g)} guides) into {OUT}")


if __name__ == "__main__":
    main()
