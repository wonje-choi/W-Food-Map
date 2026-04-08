# 런타임 오류 수정: detectChanges, categories 500, 네이버 검색 안내

- **ID**: 003
- **날짜**: 2026-04-07
- **유형**: 버그 수정

## 작업 요약
브라우저 콘솔에서 발견된 다수의 런타임 오류를 일괄 수정. layout.empty의 service.init(this) 누락, admin.settings의 wiz.response.status() kwargs 미사용, cross-app fetch 문제, 네이버 검색 API 키 미설정 시 안내 메시지 추가.

## 변경 파일 목록

### layout.empty (FN-0012)
- `src/app/layout.empty/view.ts`: `service.init()` → `service.init(this)` — service.app 미설정으로 render() detectChanges 크래시 해결

### page.admin.settings (FN-0013)
- `src/app/page.admin.settings/api.py`: `wiz.response.status(200, rows)` → `wiz.response.status(200, rows=rows)` — categories(), regions() 모두 kwargs 방식으로 변경

### page.admin.requests (FN-0014)
- `src/app/page.admin.requests/api.py`: 자체 `categories()` 함수 추가 (cross-app fetch 제거)
- `src/app/page.admin.requests/view.ts`: fetch() → wiz.call("categories") 방식으로 변경

### page.map (FN-0015)
- `src/app/page.map/view.ts`: `naverError` 상태 변수 추가, naverSearch()에서 에러 메시지 캡처
- `src/app/page.map/view.pug`: API 키 미설정 안내 UI 추가 (에러 아이콘 + 관리자 설정 안내)

### 빌드 (FN-0016)
- 새 API 함수 추가로 클린 빌드 수행 — 성공
