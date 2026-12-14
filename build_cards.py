#!/usr/bin/env python3
"""cardham.app 카드 목록 + 가격/재고 → cards.json / cards.inline.js

소스
  data/site.html        : 오리진(CARDS 355) · 쿠튀르/등급(EXTRA) · 증명의 전장(OGS_SELL 24) · 이미지 파일명(__IMG)
  data/sfd-shop.json    : 스피릿포지드 288장 목록
  data/sets.json        : 카드 마스터 1,056장 (레어도·타입·도메인 보정용)
  data/cardtext.json    : 오리진 카드 텍스트/타입 (번호 키)
  data/inventory.json   : 재고(qN/qF) · 가격(pN/pF) · 숨김(hide)
"""
import json, re, os, sys

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
OUT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://cardham.app/"

site = open(os.path.join(D, "site.html"), encoding="utf-8").read()

def strip_js_comments(s):
    out, i, n, q = [], 0, len(s), None
    while i < n:
        ch = s[i]
        if q:
            out.append(ch)
            if ch == "\\":
                out.append(s[i + 1]); i += 2; continue
            if ch == q:
                q = None
            i += 1; continue
        if ch in "\"'":
            q = ch; out.append(ch); i += 1; continue
        if ch == "/" and i + 1 < n and s[i + 1] == "/":
            while i < n and s[i] != "\n":
                i += 1
            continue
        if ch == "/" and i + 1 < n and s[i + 1] == "*":
            j = s.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        out.append(ch); i += 1
    return "".join(out)

def grab(pattern):
    m = re.search(pattern, site, re.S)
    if not m:
        sys.exit("pattern not found: " + pattern)
    return m.group(1)

CARDS = json.loads(strip_js_comments(grab(r"const CARDS = (\[.*?\]);\n")))
IMG = json.loads(re.search(r"Object\.fromEntries\(Object\.entries\((\{.*?\})\)\.map\(", site, re.S).group(1))
OGS_SELL = json.loads(strip_js_comments(grab(r"const OGS_SELL = (\[.*?\]);\n")))
EXTRA = json.loads(strip_js_comments(grab(r"const EXTRA = (\[.*?\]);\n")))
SFD_SHOP = json.load(open(os.path.join(D, "sfd-shop.json"), encoding="utf-8"))["cards"]
SETS = json.load(open(os.path.join(D, "sets.json"), encoding="utf-8"))
CARDTEXT = json.load(open(os.path.join(D, "cardtext.json"), encoding="utf-8"))["cards"]
INV = json.load(open(os.path.join(D, "inventory.json"), encoding="utf-8"))["items"]

RARITY_KO = {
    "common": "커먼", "uncommon": "언커먼", "rare": "레어", "epic": "에픽",
    "showcase": "쇼케이스", "legend": "레전드", "signature": "시그니처",
    "overnumbered": "오버넘버", "couture": "쿠튀르", "graded": "등급",
    "token": "토큰", "promo": "프로모", "": "",
}
TYPE_KO = {
    "unit": "유닛", "spell": "주문", "gear": "도구", "battlefield": "전장",
    "rune": "룬", "legend": "레전드", "champion": "챔피언", "token": "토큰",
}
DOM_KO = {"fury": "분노", "calm": "평정", "mind": "정신", "body": "신체",
          "chaos": "혼돈", "order": "질서", "colorless": "무색"}

# sets.json 마스터: (set, no) -> card
master = {}
for c in SETS["cards"]:
    master[(c["s"], c["no"].lower())] = c

def price(n):
    it = INV.get(n) or {}
    pN, pF = it.get("pN"), it.get("pF")
    return (int(pN) if pN else None, int(pF) if pF else None)

def qty(n):
    it = INV.get(n) or {}
    return (int(it.get("qN") or 0), int(it.get("qF") or 0))

cards = []
seen_keys = set()

# ---------- 1) 오리진 (원정? cardham 표기: 오리진) 298장 세트 ----------
for c in CARDS:
    n = c["n"]
    if n == "(no number) Buff":
        continue
    no = n.split("/")[0]                     # 001 · 027a · 299*
    txt = CARDTEXT.get(no) or CARDTEXT.get(no.rstrip("*")) or {}
    t = txt.get("t") or ""
    doms = txt.get("d") or []
    pN, pF = price(n)
    qN, qF = qty(n)
    f = IMG.get(n)
    cards.append({
        "id": n,
        "set": "OGN",
        "no": no,
        "code": "OGN-%s/298" % no,
        "name": c["ko"],
        "nameEn": c["en"],
        "rarity": RARITY_KO.get(str(c["r"]).lower(), c["r"]),
        "type": TYPE_KO.get(t, t),
        "domain": [DOM_KO.get(d, d) for d in doms],
        "img": (BASE + "img/c/" + f + ".jpg") if f else "",
        "pN": pN, "pF": pF,
        "src": "ogn",
    })

# ---------- 2) 스피릿포지드 288장 ----------
for c in SFD_SHOP:
    n = c["n"]
    pN, pF = price(n)
    m = master.get(("sfd", str(c["no"]).lower())) or {}
    cards.append({
        "id": n,
        "set": "SFD",
        "no": str(c["no"]),
        "code": c.get("code") or ("SFD-%s" % c["no"]),
        "name": c["ko"],
        "nameEn": c.get("en", ""),
        "rarity": RARITY_KO.get(str(c.get("r", "")).lower(), c.get("r", "")),
        "type": TYPE_KO.get(c.get("t") or (m.get("t") or [""])[0], c.get("t", "")),
        "domain": [DOM_KO.get(d, d) for d in (c.get("d") or [])],
        "img": BASE + "img/s/sfd/" + str(c["img"]) + ".jpg?v=1208",
        "pN": pN, "pF": pF,
        "src": "sfd",
    })

# ---------- 3) 증명의 전장(스타터) 24장 ----------
for c in OGS_SELL:
    n = c["n"]
    pN, pF = price(n)
    cards.append({
        "id": n,
        "set": "OGS",
        "no": n.replace("OGS-", ""),
        "code": c.get("code", ""),
        "name": c["ko"],
        "nameEn": c.get("en", ""),
        "rarity": RARITY_KO.get(str(c.get("r", "")).lower(), c.get("r", "")),
        "type": TYPE_KO.get(c.get("t", ""), c.get("t", "")),
        "domain": [DOM_KO.get(d, d) for d in (c.get("d") or [])],
        "img": BASE + "img/c/" + str(c["no"]) + ".jpg",
        "pN": pN, "pF": pF,
        "src": "ogs",
    })

# ---------- 4) 쿠튀르(KDA) · 등급(BRG) ----------
for c in EXTRA:
    n = c["n"]
    pN, pF = price(n)
    cards.append({
        "id": n,
        "set": "KDA" if n.startswith("KDA") else "BRG",
        "no": n,
        "code": n,
        "name": c["ko"],
        "nameEn": c.get("en", ""),
        "rarity": RARITY_KO.get(str(c.get("r", "")).lower(), c.get("r", "")),
        "type": TYPE_KO.get(c.get("t", ""), c.get("t", "")),
        "domain": [DOM_KO.get(d, d) for d in (c.get("d") or [])],
        "img": BASE + "img/intl/" + n.lower() + ".jpg",
        "pN": pN, "pF": pF,
        "src": "extra",
    })

json.dump(cards, open(os.path.join(OUT, "cards.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=0)

# ---- 통계 ----
from collections import Counter, defaultdict
by_set = Counter(c["set"] for c in cards)
with_price = [c for c in cards if (c["pN"] or 0) > 0 or (c["pF"] or 0) > 0]
no_price = [c for c in cards if not ((c["pN"] or 0) > 0 or (c["pF"] or 0) > 0)]
no_img = [c for c in cards if not c["img"]]
print("total:", len(cards), dict(by_set))
print("priced:", len(with_price), "unpriced:", len(no_price), "no image:", len(no_img))
print("unpriced sample:", [(c["id"], c["name"]) for c in no_price[:10]])
print("rarities:", Counter(c["rarity"] for c in cards).most_common())
print("types:", Counter(c["type"] for c in cards).most_common())
print("OGN type empty count:", sum(1 for c in cards if c["set"] == "OGN" and not c["type"]))
print("OGN empty type sample:", [c["id"] for c in cards if c["set"] == "OGN" and not c["type"]][:20])
# 인벤토리 키 중 목록에 없는 것
keys_inv = set(INV.keys())
keys_cards = set(c["id"] for c in cards)
print("inv keys not in catalog:", len(keys_inv - keys_cards), sorted(keys_inv - keys_cards)[:12])
print("catalog ids not in inventory:", len(keys_cards - keys_inv), sorted(keys_cards - keys_inv)[:12])
print("size cards.json:", os.path.getsize(os.path.join(OUT, "cards.json" if False else "cards.json")))
