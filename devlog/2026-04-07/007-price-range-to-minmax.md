# 가격대 필드를 카테고리에서 최소/최대 금액으로 변경

- **ID**: 007
- **날짜**: 2026-04-07
- **유형**: 기능 추가 / 리팩토링
- **Task**: FN-20260407-0027

## 작업 요약
가격대 필터를 low/mid/high 카테고리 방식에서 min_price/max_price 숫자 금액 방식으로 전환. DB 스키마에 min_price/max_price IntegerField 추가, 기존 price_range 필드는 하위 호환을 위해 유지. 마이그레이션 endpoint 추가하여 기존 데이터 변환 지원.

## 변경 파일 목록

### DB Model
- `src/model/db/restaurant.py`: min_price, max_price IntegerField(default=0) 추가, price_range default를 "" 로 변경

### Struct
- `src/model/struct/restaurant.py`: search() 파라미터를 price_min/price_max로 변경, 범위 비교 필터 로직 구현, migrate_price() 메서드 추가 (ALTER TABLE + 데이터 변환)

### 지도 페이지 (공개)
- `src/app/page.map/api.py`: price_range → price_min/price_max int 파라미터로 변경
- `src/app/page.map/view.ts`: priceRange 배열 → priceMin/priceMax 숫자, togglePrice() 제거, getPriceLabel(r) 객체 기반으로 변경, URL 파라미터 동기화 (price_min/price_max)
- `src/app/page.map/view.pug`: 3개 토글 버튼(저가/중가/고가) → 최소/최대 금액 number input, 카드/상세 패널에 금액 표시

### 관리자 페이지
- `src/app/page.admin.restaurants/api.py`: merge_fields에서 price_range → min_price/max_price, create/update에 int 타입 변환 추가, migrate_price() endpoint 추가
- `src/app/page.admin.restaurants/view.ts`: openCreate() defaults에서 price_range:'mid' → min_price:0/max_price:0, getPriceLabel() 추가
- `src/app/page.admin.restaurants/view.pug`: 폼 가격대 select → 최소/최대 금액 input, 테이블 표시 getPriceLabel(r)로 변경
