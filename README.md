# 0가보자0의 리프트바운드 판매창

리프트바운드(League of Legends TCG) 싱글 카드 판매 페이지입니다.

- 주소: https://dks011222-lang.github.io/riftbound-shop/
- 카드 목록·가격 기준: [cardham.app](https://cardham.app/) (2026-12-15 추출, 노말/포일 가격 포함)
- 카드 681종 (오리진 354 · 스피릿포지드 302 · 증명의 전장 25) — 쿠튀르·등급 카드는 판매창에서 제외
- 모든 카드 초기 재고 1장(`stock: 1`, 노말·포일 각 1장)
- 카드 이미지는 cardham.app의 이미지 주소를 그대로 불러옵니다.

## 구성

| 파일 | 설명 |
| --- | --- |
| `index.html` | 판매창 (카드 데이터가 안에 들어 있어 단일 파일로도 동작) |
| `cards.json` | 카드 카탈로그 (번호·이름·레어도·타입·도메인·이미지·노말/포일 가격) |
| `build_cards.py` | `data/` 원본에서 `cards.json` 생성 스크립트 |
| `build_page.py` | `cards.json` + `template.html` → `index.html` 생성 스크립트 |
| `template.html` | 페이지 템플릿 (수정은 여기서) |

## 원본 데이터

`build_cards.py`가 읽는 cardham.app 원본(`data/site.html`·`data/inventory.json`·`data/sets.json`·`data/cardtext.json`)은
용량이 커서 저장소에 넣지 않았습니다. 다시 뽑을 때는 아래처럼 내려받으면 됩니다.

```
cd data
for f in inventory.json sets.json sfd-shop.json cardtext.json; do
  curl -s -A "Mozilla/5.0" -o "$f" "https://cardham.app/data/$f"
done
curl -s -A "Mozilla/5.0" -o site.html https://cardham.app/
```

## 재고·가격 반영 방법

지금은 **테스트 모드**입니다. 실재고는 아직 넣지 않았고, 모든 카드가 노말·포일 각 1장씩(`cards.json`의 `stock: 1`)으로 세팅되어 있어 1장 담으면 품절로 바뀝니다.
재고를 늘리거나 줄일 때는 `cards.json`의 해당 항목 `stock` 값을 고치고 `python3 build_page.py`로 다시 빌드하면 됩니다.

## 배송비 규칙

- GS25 반값택배 · 준등기: 30,000원 이상 무료 (미만 2,000원)
- 일반택배: 50,000원 이상 무료 (미만 4,000원)
- 직거래: 0원
