#!/usr/bin/env python3
"""cards.json + template.html → index.html (카드 데이터 인라인 포함)

사용: python3 build_page.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
cards = json.load(open(os.path.join(HERE, "cards.json"), encoding="utf-8"))

# 화면에 필요한 것만, 짧은 키로
rows = [{
    "id": c["id"], "s": c["set"], "c": c["code"], "n": c["name"], "e": c["nameEn"],
    "r": c["rarity"], "t": c["type"] or "기타", "d": "·".join(c["domain"]),
    "i": c["img"], "pn": c["pN"], "pf": c["pF"], "st": c.get("stock", 1),
} for c in cards]

payload = json.dumps(rows, ensure_ascii=False, separators=(",", ":"))
tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
html = tpl.replace("/*__CARD_DATA__*/null", payload)
assert "__CARD_DATA__" not in html
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(html)
print("cards:", len(rows), "html bytes:", os.path.getsize(os.path.join(HERE, "index.html")))
