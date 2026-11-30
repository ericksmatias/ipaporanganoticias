"""Funções compartilhadas pelos scripts de geração de dados."""
import html, json, os, re, unicodedata
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "docs")


def load_config():
    with open(os.path.join(SITE, "config.json"), encoding="utf8") as f:
        cfg = json.load(f)
    # no GitHub Actions o endereço do site é injetado automaticamente
    if os.environ.get("SITE_URL"):
        cfg["siteUrl"] = os.environ["SITE_URL"].rstrip("/")
    if os.environ.get("FEED_BASE"):  # útil para testes
        cfg["feedBase"] = os.environ["FEED_BASE"].rstrip("/")
    return cfg


def post_id_from_url(url):
    """https://dominio/2026/11/slug.html -> 2026/11/slug"""
    m = re.match(r"https?://[^/]+/(\d{4}/\d{2}/[^?#]+?)(?:\.html)?(?:[?#].*)?$", url.strip())
    return m.group(1) if m else None


def page_id_from_url(url):
    m = re.match(r"https?://[^/]+/p/([^?#]+?)(?:\.html)?(?:[?#].*)?$", url.strip())
    return m.group(1) if m else None


def strip_tags(s):
    s = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", s)
    s = re.sub(r"(?i)<br\s*/?>|</?(?:p|div|li|h[1-6]|tr)[^>]*>", " ", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s).replace("\xa0", " ")
    return re.sub(r"\s+", " ", s).strip()


def make_excerpt(body, n=220):
    t = strip_tags(body)
    if len(t) <= n:
        return t
    cut = t[:n].rsplit(" ", 1)[0]
    return cut.rstrip(" ,;:-") + "…"


def first_image(body):
    m = re.search(r"""<img[^>]+src=["']([^"']+)["']""", body, re.I)
    return m.group(1) if m else ""


def shell_name(pid):
    return pid.replace("/", "-") + ".html"


def e(s):
    return html.escape(s or "", quote=True)


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))


def embed_json(obj):
    """JSON seguro para ficar dentro de <script type="application/json">."""
    t = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return t.replace("</", "<\\/").replace("<!--", "<\\!--").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def no_dash(t):
    """Mesma regra do site (assets/js/text.js): troca travessões por vírgula."""
    t = re.sub(r"^\s*[—–]\s*", "", t or "")
    t = re.sub(r"\s+[—–]\s+", ", ", t)
    t = re.sub(r"\s+-\s+", ", ", t)
    t = re.sub(r"[—–]", "-", t)
    t = re.sub(r",\s*,", ",", t)
    t = re.sub(r",\s*([.!?;:])", r"\1", t)
    return re.sub(r"\s{2,}", " ", t).strip()


def shell_slug(pid):
    return shell_name(pid)[:-5]  # sem ".html"


def shell_head(cfg, post):
    """<head> da página de cada matéria. As etiquetas de prévia (og:*) vêm ANTES do texto embutido,
    porque o WhatsApp/Facebook só leem o começo do HTML."""
    base = cfg.get("siteUrl", "").rstrip("/")
    ptitle = no_dash(post["title"])
    title = f'{ptitle} | {cfg["siteName"]}'
    url = f'{base}/p/{shell_slug(post["id"])}' if base else ""
    img = post.get("image", "").replace("http://", "https://")
    img = re.sub(r"/(?:s\d+|w\d+(?:-h\d+)?(?:-[a-z]+)*)/([^/]+)$", r"/w1200-h630-p-k-no-nu/\1", img)
    if not img and base:
        img = f"{base}/assets/img/og.jpg"  # matéria sem foto: usa a logo (endereço absoluto)
    desc = no_dash(post.get("excerpt", ""))
    parts = [
        '<base href="../">',
        f"<title>{e(title)}</title>",
        f'<meta name="description" content="{e(desc)}">',
        '<meta property="og:type" content="article">',
        '<meta property="og:locale" content="pt_BR">',
        f'<meta property="og:site_name" content="{e(cfg["siteName"])}">',
        f'<meta property="og:title" content="{e(ptitle)}">',
        f'<meta property="og:description" content="{e(desc)}">',
        f'<meta property="article:published_time" content="{e(post["published"])}">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    if url:
        parts.append(f'<meta property="og:url" content="{e(url)}">')
        parts.append(f'<link rel="canonical" href="{e(url)}">')
    if img:
        parts += [
            f'<meta property="og:image" content="{e(img)}">',
            f'<meta property="og:image:secure_url" content="{e(img)}">',
            '<meta property="og:image:width" content="1200">',
            '<meta property="og:image:height" content="630">',
            f'<meta property="og:image:alt" content="{e(ptitle)}">',
            f'<meta name="twitter:image" content="{e(img)}">',
        ]
    parts.append(f"<script>window.__POST_ID={json.dumps(post['id'])};</script>")
    parts.append('<script type="application/json" id="ipaPost">' + embed_json(post) + "</script>")
    return "\n".join(parts)


def summary(p, n=140):
    """Versão leve do post (sem o corpo) usada nas listas."""
    ex = p.get("excerpt", "")
    if len(ex) > n:
        ex = ex[:n].rsplit(" ", 1)[0].rstrip(" ,;:-") + "…"
    return {"id": p["id"], "title": p["title"], "published": p["published"], "updated": p.get("updated", p["published"]),
            "author": p.get("author", ""), "labels": p.get("labels", []), "image": p.get("image", ""), "excerpt": ex}


def ym_of(p):
    return p["published"][:7]


def write_if_changed(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        with open(path, encoding="utf8") as f:
            if f.read() == text:
                return False
    with open(path, "w", encoding="utf8") as f:
        f.write(text)
    return True


def dump(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def load_store():
    """Lê todas as matérias guardadas em docs/data/store/AAAA-MM.json."""
    posts = {}
    d = os.path.join(SITE, "data", "store")
    if os.path.isdir(d):
        for fn in sorted(os.listdir(d)):
            if fn.endswith(".json"):
                with open(os.path.join(d, fn), encoding="utf8") as f:
                    for p in json.load(f).get("posts", []):
                        posts[p["id"]] = p
    return posts


def load_manifest():
    path = os.path.join(SITE, "data", "manifest.json")
    if os.path.exists(path):
        with open(path, encoding="utf8") as f:
            return json.load(f)
    return {}


def write_archive(posts, pages, cfg, complete=False):
    """Grava TODAS as matérias, sem limite:
      data/store/AAAA-MM.json  matérias completas por mês (fonte para o robô)
      data/idx/AAAA-MM.json    resumos por mês (listas, busca, editorias)
      data/latest.json         120 resumos mais novos (página inicial)
      data/manifest.json       meses disponíveis e total
      data/search.json         índice enxuto para a busca (todas as matérias, um arquivo)
      p/<id>.html              página de cada matéria, com o texto embutido (prévia no WhatsApp/Google)
      sitemap.xml / robots.txt
    Só reescreve o que mudou, então o commit do robô fica pequeno."""
    posts = sorted(posts, key=lambda p: p["published"], reverse=True)
    data = os.path.join(SITE, "data")
    months = {}
    for p in posts:
        months.setdefault(ym_of(p), []).append(p)
    keep = set()
    for ym, lst in months.items():
        for sub, items in (("store", lst), ("idx", [summary(p) for p in lst])):
            path = os.path.join(data, sub, ym + ".json")
            keep.add(path)
            write_if_changed(path, dump({"posts": items}))
    for sub in ("store", "idx"):  # meses que não existem mais
        d = os.path.join(data, sub)
        if os.path.isdir(d):
            for fn in os.listdir(d):
                if os.path.join(d, fn) not in keep and fn.endswith(".json"):
                    os.remove(os.path.join(d, fn))
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    latest = {"generated": now, "posts": [summary(p, 220) for p in posts[:120]]}
    write_if_changed(os.path.join(data, "latest.json"), dump(latest))
    mf = {"generated": now, "total": len(posts), "complete": bool(complete),
          "months": [[ym, len(months[ym])] for ym in sorted(months, reverse=True)]}
    old = load_manifest()
    if {k: v for k, v in old.items() if k != "generated"} != {k: v for k, v in mf.items() if k != "generated"}:
        write_if_changed(os.path.join(data, "manifest.json"), dump(mf))
    # índice de busca enxuto (id, título, data, assuntos): um único arquivo pequeno, a busca fica instantânea
    sj = {"p": [[p["id"], p["title"], p["published"][:10], "|".join(p.get("labels", []))] for p in posts]}
    write_if_changed(os.path.join(data, "search.json"), dump(sj))
    write_if_changed(os.path.join(data, "pages.json"), dump(pages))
    legacy = os.path.join(data, "posts.json")
    if os.path.exists(legacy):
        os.remove(legacy)

    with open(os.path.join(SITE, "post.html"), encoding="utf8") as f:
        tpl = f.read()
    pat = re.compile(r"<!--SEO-->.*?<!--/SEO-->", re.S)
    if not pat.search(tpl):
        raise SystemExit("post.html precisa conter <!--SEO-->...<!--/SEO-->")
    pdir = os.path.join(SITE, "p")
    os.makedirs(pdir, exist_ok=True)
    names, changed = set(), 0
    for p in posts:
        fn = shell_name(p["id"])
        names.add(fn)
        if write_if_changed(os.path.join(pdir, fn), pat.sub(lambda m: shell_head(cfg, p), tpl, count=1)):
            changed += 1
    for old_fn in os.listdir(pdir):
        if old_fn.endswith(".html") and old_fn not in names:
            os.remove(os.path.join(pdir, old_fn))

    base = cfg.get("siteUrl", "").rstrip("/")
    if base:
        idx = os.path.join(SITE, "index.html")
        with open(idx, encoding="utf8") as f:
            ih = f.read()
        og = (f'<!--OG--><meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:site_name" content="{e(cfg["siteName"])}">'
              f'<meta property="og:title" content="Ipaporanga Notícias | Ipaporanga e região em foco"><meta property="og:description" content="Polícia, política e comunidade do Sertão de Crateús e Vale do Acaraú.">'
              f'<meta property="og:url" content="{e(base)}/"><meta property="og:image" content="{e(base)}/assets/img/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
              f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{e(base)}/assets/img/og.jpg"><!--/OG-->')
        ih2 = re.sub(r"<!--OG-->.*?<!--/OG-->", lambda m: og, ih, count=1, flags=re.S)
        if ih2 != ih:
            write_if_changed(idx, ih2)
        sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">', f"<url><loc>{e(base)}/</loc></url>", f"<url><loc>{e(base)}/arquivo</loc></url>"]
        sm += [f'<url><loc>{e(base)}/categoria?c={c["slug"]}</loc></url>' for c in cfg["categories"]]
        for p in posts:
            sm.append(f'<url><loc>{e(base)}/p/{e(shell_slug(p["id"]))}</loc><lastmod>{e(p.get("updated", p["published"])[:10])}</lastmod></url>')
        sm.append("</urlset>")
        write_if_changed(os.path.join(SITE, "sitemap.xml"), "\n".join(sm))
        write_if_changed(os.path.join(SITE, "robots.txt"), f"User-agent: *\nAllow: /\nDisallow: /revisor\nSitemap: {base}/sitemap.xml\n")
    print(f"{len(posts)} matérias em {len(months)} meses, {changed} páginas de matéria novas/alteradas, completo={complete}")


write_outputs = write_archive  # nome antigo, usado por build_from_zip.py
