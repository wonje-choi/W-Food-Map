# 중복 식당 자동 삭제 기능

- **ID**: 005
- **날짜**: 2026-04-07
- **유형**: 기능 추가

## 작업 요약
식당 관리 페이지에 이름+주소 기반 중복 식당 자동 삭제 기능 추가. 중복 그룹 중 최신(updated) 1건만 보존하고 나머지를 삭제. 로딩 팝업과 결과 안내 포함.

## 변경 파일 목록

### Model
- `src/model/struct/restaurant.py`: `deduplicate()` 메서드 추가 (이름+주소 그룹핑, 최신 보존, 연관 리뷰/메뉴 포함 삭제), `check_duplicate()` 메서드 추가 (FN-0026 선행 준비)

### Backend
- `src/app/page.admin.restaurants/api.py`: `deduplicate()` API 함수 추가

### Frontend
- `src/app/page.admin.restaurants/view.ts`: `deduplicate()` 메서드 추가 (확인 팝업 → 로딩 → API 호출 → 결과 표시 → 새로고침)
- `src/app/page.admin.restaurants/view.pug`: 헤더에 "🗑 중복 제거" 버튼 추가
