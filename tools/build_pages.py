"""Build every page of the site for all configured languages.

Configuration:
  - tools/i18n.json  — language metadata, navigation, footer copy, and route map
  - tools/data.json  — shared structured data (ingredients, certificates, news, gallery)
  - tools/pages/<lang>/*.html — page content per language (th, en, zh, ...)

Each page source starts with a JSON front-matter block between <!--meta and -->:
  {"id": "about", "path": "en/about/index.html", "url": "/en/about/", "nav": "/en/about/",
   "crumb": "About Us", "title": "...", "description": "...", "jsonld": [...]}

Page bodies can pull shared blocks with <!--@include NAME-->:
  - a file tools/partials/NAME.html, or
  - a localized block generated from tools/data.json
    (ingredients, certificates, news, news-preview, gallery, gallery-preview).

Run:  python tools/build_pages.py
"""
from datetime import date
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
SITE = "https://www.panarint.com"
IMG = "/assets/img/site"
CSS_VERSION = "4"
JS_VERSION = "2"

i18n = json.loads((TOOLS / "i18n.json").read_text(encoding="utf-8"))
data = json.loads((TOOLS / "data.json").read_text(encoding="utf-8"))

LANGUAGES = i18n["languages"]
LANG_BY_CODE = {lang["code"]: lang for lang in LANGUAGES}
DEFAULT_LANG = i18n["default_lang"]

esc = html.escape

HEAD = """<!doctype html>
<html lang="{html_lang}"{dir_attr}>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
{canonical_tag}{hreflang_tags}  <meta name="robots" content="{robots}">
  <meta name="theme-color" content="#003078">
  <meta property="og:type" content="{og_type}">
  <meta property="og:locale" content="{og_locale}">
{og_alt_locales}  <meta property="og:site_name" content="{site_name}">
  <meta property="og:title" content="{og_title}">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{site}/assets/img/og-panarin.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="{fonts_url}">
  <link rel="stylesheet" href="/assets/css/site.css?v={css_v}">
{extra_head}{jsonld_tag}</head>
<body>
"""


def localized(item, key, lang_code):
    if lang_code != DEFAULT_LANG:
        val = item.get(f"{key}_{lang_code}")
        if val:
            return val
    return item.get(key, "")


def resolve_page_id(meta, lang):
    if meta.get("id"):
        return meta["id"]
    url = meta.get("url")
    for pid, route in lang["routes"].items():
        if route == url:
            return pid
    return None


def alt_url_for(page_id, target_lang):
    if page_id and page_id in target_lang["routes"]:
        return target_lang["routes"][page_id]
    return target_lang["routes"]["home"]


def render_lang_switcher(current_lang, page_id):
    items = []
    for target in LANGUAGES:
        href = alt_url_for(page_id, target)
        is_current = target["code"] == current_lang["code"]
        cls = ' class="is-active" aria-current="true"' if is_current else ""
        items.append(
            f'          <li><a href="{href}" hreflang="{target["hreflang"]}" lang="{target["html_lang"]}"{cls}>'
            f'<span class="lang-switch__code">{esc(target["short_label"])}</span>'
            f'<span class="lang-switch__name">{esc(target["native_name"])}</span></a></li>'
        )
    items_html = "\n".join(items)
    return f"""      <details class="lang-switch">
        <summary aria-label="{esc(current_lang['lang_aria'])}">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>
          <span>{esc(current_lang['short_label'])}</span>
          <svg class="lang-switch__caret" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>
        </summary>
        <ul class="lang-switch__menu">
{items_html}
        </ul>
      </details>"""


def render_header(lang, active_nav, page_id):
    home_url = lang["routes"]["home"]
    nav_links = []
    for item in lang["nav"]:
        url = lang["routes"][item["id"]]
        current_attr = ' aria-current="page"' if active_nav == url else ""
        nav_links.append(f'        <a href="{url}"{current_attr}>{esc(item["label"])}</a>')
    nav_html = "\n".join(nav_links)
    lang_switcher = render_lang_switcher(lang, page_id)
    return f"""  <a class="skip-link" href="#main">{esc(lang['skip_link'])}</a>

  <header class="site-header">
    <div class="container site-header__inner">
      <a class="brand" href="{home_url}" aria-label="{esc(lang['brand_aria'])}">
        <img src="/assets/img/thipmongkol-555-logo-160.webp" width="160" height="123" alt="{esc(lang['logo_alt'])}">
        <span class="brand__name"><span class="brand__word">PANARIN</span><span class="brand__sub">{esc(lang['brand_sub'])}</span></span>
      </a>
      <nav class="nav" id="site-nav" aria-label="{esc(lang['nav_aria'])}">
{nav_html}
      </nav>
{lang_switcher}
      <a class="btn btn--ink btn--header" href="https://line.me/R/ti/p/@thipmongkol" rel="noopener" target="_blank">{esc(lang['header_cta'])}</a>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="{esc(lang['menu_open_label'])}" data-label-open="{esc(lang['menu_open_label'])}" data-label-close="{esc(lang['menu_close_label'])}">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
      </button>
    </div>
  </header>"""


def render_footer(lang, page_id):
    f = lang["footer"]
    prod_items = "\n".join(
        f'            <li><a href="{lang["routes"][item["id"]]}">{esc(item["label"])}</a></li>'
        for item in f["products_links"]
    )
    footer_langs = " · ".join(
        (
            f'<span class="footer-langs__current" lang="{target["html_lang"]}">{esc(target["native_name"])}</span>'
            if target["code"] == lang["code"]
            else f'<a href="{alt_url_for(page_id, target)}" hreflang="{target["hreflang"]}" lang="{target["html_lang"]}">{esc(target["native_name"])}</a>'
        )
        for target in LANGUAGES
    )
    return f"""  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div class="footer-brand">
          <img src="/assets/img/thipmongkol-555-logo.webp" width="480" height="369" loading="lazy" alt="{esc(lang['logo_alt'])}">
          <p><strong style="color:#fff">{esc(f['company_name'])}</strong><br>{esc(f['company_sub'])}</p>
          <address style="font-style:normal">{f['address_html']}</address>
        </div>
        <div>
          <h2>{esc(f['products_heading'])}</h2>
          <ul class="footer-list">
{prod_items}
          </ul>
        </div>
        <div>
          <h2>{esc(f['contact_heading'])}</h2>
          <ul class="footer-list">
            <li>{esc(f['phone_prefix'])} <a href="tel:+66921045555">{esc(f['phone_display'])}</a></li>
            <li>{esc(f['line_prefix'])} <a href="https://line.me/R/ti/p/@thipmongkol" target="_blank" rel="noopener">@thipmongkol</a></li>
            <li>{esc(f['email_prefix'])} <a href="mailto:aswakos@gmail.com">aswakos@gmail.com</a></li>
            <li><a href="https://www.facebook.com/thipmongkol555" target="_blank" rel="noopener">{esc(f['facebook_label'])}</a></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <span>{esc(f['copyright'])}</span>
        <nav class="footer-langs" aria-label="{esc(lang['lang_aria'])}">{footer_langs}</nav>
        <span>{esc(f['brand_mark'])}</span>
      </div>
    </div>
  </footer>

  <a class="btn btn--gold float-cta" href="https://line.me/R/ti/p/@thipmongkol" target="_blank" rel="noopener">{esc(lang['float_cta'])}</a>
  <script src="/assets/js/site.js?v={JS_VERSION}" defer></script>"""


def make_blocks(lang):
    code = lang["code"]

    def ingredients():
        items = "\n".join(
            f'          <li><img src="{IMG}/{i["img"]}" width="320" height="320" loading="lazy" alt="{esc(localized(i, "name", code))}"><span>{esc(localized(i, "name", code))}</span></li>'
            for i in data["ingredients"]
        )
        return f'        <ul class="ing-grid">\n{items}\n        </ul>'

    def certificates():
        items = "\n".join(
            f'          <li><a href="{IMG}/{c["img"]}" target="_blank" rel="noopener"><img src="{IMG}/{c["img"]}" width="{c["w"]}" height="{c["h"]}" loading="lazy" alt="{esc(localized(c, "alt", code))}"></a><span>{esc(localized(c, "title", code))}</span></li>'
            for c in data["certificates"]
        )
        return f'        <ul class="cert-grid">\n{items}\n        </ul>'

    def news(limit=None):
        rows = data["news"][:limit] if limit else data["news"]
        items = "\n".join(
            f'          <article class="news-card"><img src="{IMG}/{n["img"]}" width="{n["w"]}" height="{n["h"]}" loading="lazy" alt="{esc(localized(n, "alt", code))}">'
            f'<div class="news-card__body"><time datetime="{n["date"]}">{esc(n.get(f"date_{code}", n["date_th"]))}</time><h3>{esc(localized(n, "title", code))}</h3></div></article>'
            for n in rows
        )
        return f'        <div class="news-grid">\n{items}\n        </div>'

    def gallery(limit=None):
        rows = data["gallery"][:limit] if limit else data["gallery"]
        tpl = lang["gallery_alt_tpl"]
        items = "\n".join(
            f'          <li><img src="{IMG}/{g}" width="400" height="284" loading="lazy" alt="{esc(tpl.format(n=n))}"></li>'
            for n, g in enumerate(rows, 1)
        )
        return f'        <ul class="gallery">\n{items}\n        </ul>'

    return {
        "ingredients": ingredients,
        "certificates": certificates,
        "news": news,
        "news-preview": lambda: news(3),
        "gallery": gallery,
        "gallery-preview": lambda: gallery(12),
    }


def breadcrumb(lang, name, url):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": lang["breadcrumb_home"], "item": SITE + lang["routes"]["home"]},
            {"@type": "ListItem", "position": 2, "name": name, "item": SITE + url},
        ],
    }


def build_hreflang_tags(page_id, noindex):
    if noindex or not page_id:
        return ""
    lines = []
    for lang in LANGUAGES:
        if page_id in lang["routes"]:
            lines.append(f'  <link rel="alternate" hreflang="{lang["hreflang"]}" href="{SITE}{lang["routes"][page_id]}">')
    default_lang = LANG_BY_CODE[DEFAULT_LANG]
    if page_id in default_lang["routes"]:
        lines.append(f'  <link rel="alternate" hreflang="x-default" href="{SITE}{default_lang["routes"][page_id]}">')
    return ("\n".join(lines) + "\n") if lines else ""


def build_sitemap():
    today = date.today().isoformat()
    priorities = i18n.get("priorities", {})
    page_ids = list(LANG_BY_CODE[DEFAULT_LANG]["routes"].keys())
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for pid in page_ids:
        prio = priorities.get(pid, "0.7")
        for lang in LANGUAGES:
            if pid not in lang["routes"]:
                continue
            loc = SITE + lang["routes"][pid]
            lines.append("  <url>")
            lines.append(f"    <loc>{loc}</loc>")
            lines.append(f"    <lastmod>{today}</lastmod>")
            lines.append(f"    <priority>{prio}</priority>")
            for alt in LANGUAGES:
                if pid in alt["routes"]:
                    lines.append(f'    <xhtml:link rel="alternate" hreflang="{alt["hreflang"]}" href="{SITE}{alt["routes"][pid]}"/>')
            default_route = LANG_BY_CODE[DEFAULT_LANG]["routes"][pid]
            lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{default_route}"/>')
            lines.append("  </url>")
    lines.append("</urlset>\n")
    (ROOT / "sitemap.xml").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("built sitemap.xml")


def main():
    built_count = 0
    for lang in LANGUAGES:
        code = lang["code"]
        pages_dir = TOOLS / "pages" / code
        if not pages_dir.exists():
            continue
        blocks = make_blocks(lang)

        def include(m):
            name = m.group(1)
            if name in blocks:
                return blocks[name]()
            return (TOOLS / "partials" / f"{name}.html").read_text(encoding="utf-8").rstrip()

        for src in sorted(pages_dir.glob("*.html")):
            text = src.read_text(encoding="utf-8")
            m = re.match(r"<!--meta\s*(\{.*?\})\s*-->\s*", text, re.S)
            if not m:
                raise ValueError(f"Missing <!--meta ...--> header in {src}")
            meta = json.loads(m.group(1))
            page_id = resolve_page_id(meta, lang)
            noindex = bool(meta.get("noindex"))
            body = re.sub(r"[ \t]*<!--@include ([\w-]+)-->", include, text[m.end():])

            graph = ([breadcrumb(lang, meta["crumb"], meta["url"])] if meta.get("crumb") else []) + meta.get("jsonld", [])
            jsonld_tag = ""
            if graph:
                jsonld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)
                jsonld_tag = f'  <script type="application/ld+json">\n{jsonld}\n  </script>\n'

            canonical = SITE + meta["url"]
            canonical_tag = "" if noindex else f'  <link rel="canonical" href="{canonical}">\n'
            hreflang_tags = build_hreflang_tags(page_id, noindex)
            og_alt_locales = "".join(
                f'  <meta property="og:locale:alternate" content="{other["og_locale"]}">\n'
                for other in LANGUAGES
                if other["code"] != code
            )
            extra = meta.get("extra_head", "")
            dir_attr = f' dir="{lang["dir"]}"' if lang.get("dir") else ""
            head_html = HEAD.format(
                html_lang=lang["html_lang"],
                dir_attr=dir_attr,
                title=esc(meta["title"]),
                description=esc(meta["description"]),
                canonical_tag=canonical_tag,
                hreflang_tags=hreflang_tags,
                robots="noindex" if noindex else "index, follow, max-image-preview:large",
                og_type=meta.get("og_type", "website"),
                og_locale=lang["og_locale"],
                og_alt_locales=og_alt_locales,
                site_name=esc(lang["site_name"]),
                og_title=esc(meta.get("og_title", meta["title"])),
                canonical=canonical,
                site=SITE,
                fonts_url=lang["fonts_url"],
                css_v=CSS_VERSION,
                extra_head=extra + "\n" if extra else "",
                jsonld_tag=jsonld_tag,
            )

            page_header = render_header(lang, meta.get("nav"), page_id)
            page_footer = render_footer(lang, page_id)
            html_out = head_html + page_header + "\n\n" + body.strip() + "\n\n" + page_footer + "\n</body>\n</html>\n"

            out = ROOT / meta["path"]
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(html_out, encoding="utf-8", newline="\n")
            print("built", meta["path"])
            built_count += 1

    build_sitemap()
    print(f"Done: built {built_count} pages across {len(LANGUAGES)} languages.")


if __name__ == "__main__":
    main()
