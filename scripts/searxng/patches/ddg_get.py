#!/usr/bin/env python3
"""Локальный патч движка DuckDuckGo: POST -> GET.

POST-эндпоинт html.duckduckgo.com отдаёт капчу почти на любом не-резидентском
IP; GET на тот же /html/ с теми же параметрами работает. additionally:
  * снимаются POST-специфичные бот-сигналы (Referer на сам себя, Sec-Fetch-*);
  * _uddg() разворачивает обёртку ddg /l/?uddg=<urlencoded> в прямые URL.

Идемпотентен: маркер 'PATCH local' в файле. Выход 0 — применён/уже был,
2 — контекст апстрима уплыл (новая версия searxng): файл НЕ трогать,
портировать вручную (сравнивать с patches/searxng-ddg-get.patch).

install.sh вызывает это после каждой установки/обновления src, потому что
апгрейд searxng делается `git checkout --detach` и вычищает рабочие деревья.
"""
import pathlib
import sys

src = pathlib.Path(sys.argv[1]).resolve()
f = src / "searx" / "engines" / "duckduckgo.py"
if not f.is_file():
    print(f"ddg-patch: {f} not found"); sys.exit(2)
t = f.read_text()
if "PATCH local" in t:
    print("ddg-patch: already applied"); sys.exit(0)

reps = [
    ("import typing as t\n\nimport babel",
     "import typing as t\nfrom urllib.parse import urlencode, parse_qsl, urlsplit\n\nimport babel"),
    ('    params["headers"]["Content-Type"] = "application/x-www-form-urlencoded"\n'
     '    params["headers"]["Referer"] = ddg_url',
     '''    params["headers"]["Content-Type"] = "application/x-www-form-urlencoded"
    params["headers"]["Referer"] = ddg_url

    # PATCH local: POST-эндпоинт ddg под капчей почти на всех IP; GET работает.
    params["url"] = ddg_url + "?" + urlencode(dict(data))
    params["method"] = "GET"
    params["headers"].pop("Content-Type", None)
    params["headers"].pop("Referer", None)
    for h in ("Sec-Fetch-Dest", "Sec-Fetch-Mode", "Sec-Fetch-Site", "Sec-Fetch-User"):
        params["headers"].pop(h, None)'''),
    ('def response(resp: "SXNG_Response") -> EngineResults:',
     '''def _uddg(href: str) -> str:
    """PATCH local: обёртка ddg /l/?uddg= -> прямой URL."""
    if "uddg=" not in href:
        return href
    full = href if href.startswith("http") else "https:" + href.lstrip("/")
    return dict(parse_qsl(urlsplit(full).query)).get("uddg") or href


def response(resp: "SXNG_Response") -> EngineResults:'''),
    ('url=eval_xpath(div_result, ".//h2/a/@href")[0],',
     'url=_uddg(eval_xpath(div_result, ".//h2/a/@href")[0]),'),
    ('url=zero_click_url,', 'url=_uddg(zero_click_url),'),
]
for old, new in reps:
    if old not in t:
        print(f"ddg-patch: context drift, hunk not found: {old[:60]!r}..."); sys.exit(2)
for old, new in reps:
    t = t.replace(old, new, 1)
f.write_text(t)
print("ddg-patch: applied")
