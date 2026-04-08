# 관리자 인증 및 라우팅/레이아웃 재구성

- **ID**: 002
- **날짜**: 2026-04-06
- **유형**: 기능 추가

## 작업 요약
기존 이메일+비밀번호 로그인을 관리자 비밀번호 전용(wonje123)으로 변경하고, 불필요한 기존 페이지(dashboard, members, mypage, posts 등)를 삭제했다. 공개 지도 페이지(/)와 관리자 영역(/admin/*)을 분리하는 라우팅/레이아웃 구조를 재구성했다.

## 변경 파일 목록

### Controller
- `src/controller/admin.py` — base 직접 상속, role=admin 검증

### Auth
- `src/app/page.access/api.py` — 비밀번호 전용 로그인 (bcrypt)
- `src/app/page.access/view.ts` — 비밀번호 입력 UI
- `src/app/page.access/view.pug` — 잠금 아이콘 + 비밀번호 폼

### Layout
- `src/app/layout.admin/` — 관리자 레이아웃 (사이드바 + router-outlet)

### Component
- `src/app/component.admin.sidebar/` — 관리자 내비게이션

### 삭제된 앱
- page.dashboard, page.members, page.mypage, page.posts, page.posts.item, component.nav.sidebar
