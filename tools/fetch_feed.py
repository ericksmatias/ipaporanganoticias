#!/usr/bin/env python3
"""Atualiza o arquivo de matérias a partir do feed JSON do Blogger (usado pelo GitHub Action).

Dois modos:
  incremental (padrão, a cada 10 min): baixa as 100 matérias mais novas e junta com as já guardadas.
  completo (--full ou FULL=1; roda 1x por dia e na primeira vez): baixa TODAS as matérias do blog,
      sem limite, e refaz o arquivo (assim edições e exclusões feitas no Blogger também chegam aqui).
"""
import json, os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

UA = {"User-Agent": "Mozilla/5.0 (compatible; IpaporangaFrontendBot/2.0)"}


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return json.load(r)
        except Exception as ex:
            print(f"  tentativa {i+1} falhou: {ex}", file=sys.stderr)
            time.sleep(3 * (i + 1))
    raise SystemExit(f"Não consegui baixar {url}")


def alt_link(entry):
    for l in entry.get("link", []):
        if l.get("rel") == "alternate":
            return l["href"]
    return ""


def entry_to_post(en):
    pid = post_id_from_url(alt_link(en))
    if not pid:
        return None
    body = (en.get("content") or en.get("summary") or {}).get("$t", "")
    img = first_image(body)
    if not img and "media$thumbnail" in en:
        img = en["media$thumbnail"]["url"]
    return {
        "id": pid,
        "title": en["title"]["$t"].strip(),
        "published": en["published"]["$t"],
        "updated": en["updated"]["$t"],
        "author": (en.get("author") or [{}])[0].get("name", {}).get("$t", ""),
        "labels": [c["term"] for c in en.get("category", [])],
        "image": img,
        "excerpt": make_excerpt(body),
        "html": body,
    }


def fetch_posts(feed_base, limit=None, step=500):
    """Baixa páginas de `step` matérias até acabar (ou até `limit`)."""
    out, start, total = [], 1, None
    while limit is None or len(out) < limit:
        n = step if limit is None else min(step, limit - len(out))
        url = f"{feed_base}/posts/default?alt=json&orderby=published&max-results={n}&start-index={start}"
        print("GET", url, flush=True)
        feed = get(url)["feed"]
        if total is None:
            total = int(feed.get("openSearch$totalResults", {}).get("$t", 0) or 0)
            print(f"  o blog informa {total} matérias no total")
        entries = feed.get("entry", [])
        if not entries:
            break
        for en in entries:
            p = entry_to_post(en)
            if p:
                out.append(p)
        start += len(entries)  # o Blogger pode devolver menos que o pedido
        if total and start > total:
            break
    return out, total


def main():
    cfg = load_config()
    feed_base = cfg["feedBase"].rstrip("/")
    manifest = load_manifest()
    existing = load_store()
    full = "--full" in sys.argv or os.environ.get("FULL") == "1" or not manifest.get("complete") or not existing
    print("modo:", "COMPLETO" if full else "incremental", f"({len(existing)} matérias guardadas)")

    if full:
        fetched, total = fetch_posts(feed_base)
        if not fetched:
            raise SystemExit("Feed vazio: mantendo dados anteriores.")
        if existing and len(fetched) < 0.8 * len(existing):
            raise SystemExit(f"Só vieram {len(fetched)} matérias e já temos {len(existing)}: abortando para não perder nada.")
        posts = {p["id"]: p for p in fetched}
        # matérias que só existiam na cópia local antiga (ex.: restauradas de backup) continuam
        if manifest.get("complete") is False:
            for k, p in existing.items():
                posts.setdefault(k, p)
        complete = True
    else:
        fetched, _ = fetch_posts(feed_base, limit=100, step=100)
        if not fetched:
            raise SystemExit("Feed vazio: mantendo dados anteriores.")
        posts = dict(existing)
        for p in fetched:
            posts[p["id"]] = p
        complete = True

    pages = {}
    ppath = os.path.join(SITE, "data", "pages.json")
    if os.path.exists(ppath):
        pages = json.load(open(ppath, encoding="utf8"))
    try:
        for en in get(f"{feed_base}/pages/default?alt=json&max-results=50")["feed"].get("entry", []):
            pid = page_id_from_url(alt_link(en))
            if pid:
                pages[pid] = {"title": en["title"]["$t"], "html": en["content"]["$t"]}
    except SystemExit:
        print("Páginas estáticas não atualizadas.", file=sys.stderr)

    write_archive(list(posts.values()), pages, cfg, complete=complete)


if __name__ == "__main__":
    main()
