# 글로벌 SCSS 빌드 실패 수정: dizest 잘못된 import 제거

- **ID**: 001
- **날짜**: 2026-04-08
- **유형**: 버그 수정

## 작업 요약
메인 페이지 지도가 검은 박스로 표시되는 문제의 근본 원인을 추적. `src/angular/styles/styles.scss`에 존재하지 않는 파일을 참조하는 `@import` 2건이 있어 SCSS 컴파일이 사일런트 실패하면서 글로벌 CSS(html/body/app-root height:100%, SUIT 폰트 등)가 빌드 번들에 누락되었음. 두 import를 모두 제거하고 클린 빌드하여 정상 복구.

## 원인 상세
1. `@import "portal/dizest/workflow"` — 파일 미존재 (이전 세션에서 제거)
2. `@import "portal/dizest/markdown"` — 파일 미존재, 줄 끝에 개행 없이 숨겨져 있어 `cat`/`tail`/`wc -l`로 감지 불가. `python3`으로 파일을 읽어 발견.

## 변경 파일 목록

### 스타일
- `src/angular/styles/styles.scss` — `@import "portal/dizest/workflow"`, `@import "portal/dizest/markdown"` 2개 라인 제거

### 검증
- `grep -c "app-root" bundle/www/main.css` → 2 (정상)
- `grep -c "SUIT" bundle/www/main.css` → 19 (정상)
- `app-root { height: 100%; width: 100%; }` 스타일 포함 확인
