---
name: matchuri-backend-scope
description: Matchuri 작업을 backend-only 범위로 제한한다. backend 구현, API 계약, 데이터 모델, 보안, 신뢰성, 리팩터링처럼 백엔드 담당자가 backend와 직접 관련 문서만 수정하고 frontend 변경은 영향 분석과 후속 작업 보고로 남겨야 할 때 사용한다.
---

# Matchuri Backend Scope

공통 수정 권한과 양쪽 작업의 진입점은 루트 `AGENTS.md`를 따른다.

## 범위

- `app/backend/**`와 변경된 동작이나 계약에 직접 관련된 `docs/backend/**`, `docs/api/**`, `docs/data/**`, `docs/decisions/**`를 수정한다.
- 루트 공용 설정, 다른 문서, repo-local skill은 사용자가 해당 변경을 요청한 경우에만 수정한다.
- 프론트엔드 코드, 테스트, 설정, 프론트엔드 전용 문서는 `app/frontend/**`와 함께 이 범위에서 제외한다.
- 백엔드 저장소의 브랜치, 커밋, PR 작업은 `app/backend/CONTRIBUTING.md`를 따른다.
- API 계약 변경 절차는 `matchuri-backend-api-change`, 필수 테스트 선택과 실행 시점은 `app/backend/AGENTS.md`를 따른다.

## 보고

- 수정한 backend 영역과 관련 문서
- 실행한 backend 검증
- 영향받는 frontend 영역, 확인한 호환성 위험, 변경이 필요한 파일 또는 기능 단위의 후속 작업

