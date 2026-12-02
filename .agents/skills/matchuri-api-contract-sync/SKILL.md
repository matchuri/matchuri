---
name: matchuri-api-contract-sync
description: Matchuri backend와 frontend API 계약을 명시적인 cross-stack 범위에서 동기화한다. 사용자가 BE와 FE 동시 수정, frontend consumer 반영, 또는 양쪽 계약 drift 감사를 요청했을 때 backend API, frontend API client와 domain type, hook, docs/api, OpenAPI/Swagger를 함께 점검하거나 수정하는 데 사용한다. backend-only 또는 frontend-only 요청에는 사용하지 않는다.
---

# Matchuri API 계약 동기화

FE/BE contract alignment에 사용한다. 자동 background trigger가 아니라 cross-stack workflow로 취급한다.

## 범위

사용자가 cross-stack 작업 또는 양쪽 drift 감사를 명시한 아래 상황에 사용한다.

- backend endpoint path, method, request, response, error contract가 바뀐다.
- backend에 맞춰 frontend API client 또는 domain type을 바꿔야 한다.
- Controller mapping과 OpenAPI API ID registry가 어긋났을 수 있다.
- OpenAPI/Swagger output을 수동 또는 script로 검증해야 한다.
- PR이 `app/backend/`와 `app/frontend/`를 함께 건드린다.

상대 영역에 영향이 있다는 사실만으로 이 스킬을 사용하거나 수정 범위를 넓히지 않는다. backend-only 작업에는 `matchuri-backend-scope`와 관련 backend 스킬을 사용하고, frontend-only 작업에는 `matchuri-frontend-scope`를 사용한다.

## 먼저 읽을 것

1. Root `AGENTS.md`
2. backend code가 관련되면 `app/backend/AGENTS.md`
3. frontend code가 관련되면 `app/frontend/AGENTS.md`
4. `docs/api/index.md`
5. `OpenApiConfig.API_OPERATION_METADATA`에서 관련 API ID/path entry 검색
6. domain별 `docs/api/*.md`

계약 기준을 찾기 위해 GitHub Wiki나 local Wiki folder를 읽지 않는다.

양쪽 읽기 전용 감사는 해당 도메인의 Controller·응답 DTO·OpenAPI와 FE client·mapper가 읽는 필드, null 허용과 오류 분기를 대조한 뒤 차이와 근거를 보고하고 종료한다. 아래 변경 절차는 사용자가 양쪽 수정을 명시한 경우에만 적용한다.

## 양쪽 수정 절차

1. 변경된 contract를 식별한다.
   - method와 path
   - request DTO
   - response payload
   - auth requirement
   - error code와 envelope
   - 관련 있으면 streaming/SSE behavior

2. BE Controller와 OpenAPI 등록 정보의 누락·중복을 확인한다.

   ```powershell
   python app/backend/scripts/audit_api_contract.py --root app/backend --strict
   ```

3. contract source가 바뀌면 backend를 먼저 갱신한다.
   - `*Api.java`
   - Controller mapping
   - `OpenApiConfig.API_OPERATION_METADATA`
   - request/response/docs DTOs
   - service tests or controller integration tests
   - 정책이 바뀐 경우에만 관련 `docs/api/*.md`

4. frontend consumer를 갱신한다.
   - `app/frontend/src/features/**/infrastructure/api`
   - `app/frontend/src/features/**/domain`
   - response shape에 의존하는 hooks/usecases/selectors
   - status 또는 error code로 분기하는 UI states

5. 검증한다.
   - Backend: 개발 중에는 영향받은 test를 좁게 실행하고, 마지막 backend 동작 변경 후 `app/backend`에서 `./gradlew test --quiet`를 1회 이상 성공시킨다.
   - Frontend: `app/frontend`에서 `npm run lint`를 실행한다.
   - 사용 가능하거나 명시적으로 필요할 때만 추가 frontend build/type check를 실행한다.

## Contract 규칙

- Backend OpenAPI metadata와 Controller mapping을 implementation contract source로 본다.
- API ID와 flow tag의 registry는 `OpenApiConfig.API_OPERATION_METADATA` 한 곳에서 관리한다.
- method/path/API ID/status 목록을 별도 고정 문서로 유지하지 않는다.
- 구현 endpoint는 기본적으로 실제 노출 상태이며, 폐기는 `@Operation(deprecated = true)`로 표현한다.
- Frontend type은 Swagger wrapper DTO를 맹목적으로 따르지 말고 UI가 실제 소비하는 response를 반영한다.
- Error handling은 backend의 실제 `error.code` 값을 사용한다.
- SSE contract는 event name과 payload shape를 모두 확인한다.

## Harness

`app/backend/scripts/audit_api_contract.py`는 backend 저장소와 CI에서 가벼운 static audit를 수행한다.

- backend의 버전이 붙은 API Controller mapping을 추출한다.
- `OpenApiConfig.API_OPERATION_METADATA`의 path, method, API ID, tag를 추출한다.
- duplicate backend endpoint mapping을 보고한다.
- duplicate API ID를 보고한다.
- duplicate OpenAPI metadata를 보고한다.
- metadata가 없는 backend endpoint를 보고한다.
- backend mapping이 없는 stale metadata를 보고한다.
- FE 소비 필드와 DTO 호환성은 별도로 대조한다. 이 스크립트의 성공은 BE 매핑과 OpenAPI 등록 정보의 누락·중복 검사 결과다.

이 script는 drift detector다. tests 또는 OpenAPI review를 대체하지 않는다.

## 보고

동기화를 끝낼 때 아래를 보고한다.

- 변경한 backend endpoints
- 변경한 frontend API files
- 변경한 OpenAPI registry와 정책 문서
- 실행한 backend/frontend verification commands
- 남은 contract risk
