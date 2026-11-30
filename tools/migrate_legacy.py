#!/usr/bin/env python3
"""Converte o antigo docs/data/posts.json (limitado a 600) para o novo formato sem limite.
Rode uma vez; depois o robô baixa o restante do Blogger sozinho na primeira execução."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

path = os.path.join(SITE, "data", "posts.json")
if not os.path.exists(path):
    raise SystemExit("Nada para migrar (docs/data/posts.json não existe).")
posts = json.load(open(path, encoding="utf8"))["posts"]
pages = json.load(open(os.path.join(SITE, "data", "pages.json"), encoding="utf8"))
write_archive(posts, pages, load_config(), complete=False)
