# 그룹 의사결정 API

이 문서는 그룹 점심 메뉴 의사결정 API의 현재 계약 요약입니다.
상세 schema, request/response 예시, error example은 `GroupApi.java`의 OpenAPI metadata와 `/docs/openapi` 산출물을 기준으로 봅니다.

## 범위

- 그룹 생성, 목록/상세 조회, 정보 수정, 탈퇴, 삭제
- nickname 기반 그룹 초대 생성과 초대 수락/거절
- UUID 링크 기반 초대 발급, 재발급, 현재 링크 조회, 초대받는 사람의 그룹 정보 미리보기와 그룹 참여
- 기존 고정 초대 코드 기반 그룹 참여 API 유지(실 서비스 사용자 흐름에서는 사용하지 않음)
- 그룹 추천 준비 세션 시작, 준비 완료, 준비 상태 조회
- 그룹 추천 목록/상세/후보 조회
- 후보 투표와 최종 메뉴 확정
- MVP 이후 재도입 검토용 deprecated reroll endpoint

전체 endpoint, method, schema와 deprecated 여부는 `GroupApi.java`의 OpenAPI metadata와 `/docs/openapi`에서 확인합니다. 이 문서에는 권한, 만료, 상태 전이처럼 코드 목록을 복사해서는 설명되지 않는 정책만 유지합니다.

## 핵심 계약

- 그룹 생성자는 `OWNER` 멤버로 함께 저장합니다.
- 그룹마다 하나의 고정 초대 코드를 데이터와 참여 로직에 유지합니다. 고정 코드는 별도 만료 시각이 없으며, 실 서비스에서는 코드 입력 화면이나 코드 기반 참여 흐름을 제공하지 않습니다. 사용자 초대는 닉네임 또는 UUID 링크를 사용합니다.
- 그룹 상세는 현재 회원이 해당 그룹의 `ACTIVE` 멤버일 때만 조회할 수 있습니다.
- 그룹 상세의 member 목록은 활성 멤버만 포함합니다.
- `GET /api/v2/groups/{groupId}`는 기존 그룹 상세 계약에 더해 각 member의 `memberProfileImageUrl`을 반환합니다. 프로필 이미지가 없는 회원은 `null`입니다.
- 기존 `GET /api/v1/groups/{groupId}` 응답 계약은 유지하며 `memberProfileImageUrl`을 추가하지 않습니다.
- 그룹 수정과 삭제는 `OWNER` 역할의 활성 멤버만 수행할 수 있습니다.
- 일반 멤버 탈퇴는 허용하고, `OWNER` 탈퇴는 그룹 삭제 API로 분리합니다.
- 일반 멤버의 그룹 탈퇴와 회원탈퇴는 해당 그룹의 활성 멤버십을 `LEFT`로 전환하고, `OPEN` 추천에 남긴 표를 제거합니다. 남은 활성 멤버에게 멤버 탈퇴 이벤트를 보냅니다.
- 삭제된 그룹은 목록과 상세에서 노출하지 않습니다.

## 링크 기반 초대 계약

- 링크 관리 API와 링크 참여 API는 Bearer 인증이 필요한 보호 API입니다. 초대 토큰으로 그룹 정보를 미리 보는 API는 로그인 전에도 호출할 수 있습니다. 비회원의 로그인 유도와 로그인 후 참여 재시도는 클라이언트가 담당합니다.
- 링크 발급·재발급·조회는 해당 그룹의 `ACTIVE` OWNER만 수행할 수 있습니다.
- 초대 토큰은 UUID 문자열이며 발급 시점부터 1일 뒤 만료됩니다.
- 활성 링크는 `expiresAt > 현재 시각`인 링크입니다. 만료 스케줄러나 상태 컬럼 없이 조회 시각을 기준으로 자동 만료를 판단합니다.
- 신규 발급은 활성 링크가 없을 때만 허용합니다. 활성 링크가 있으면 `409 GROUP_INVITE_LINK_ALREADY_EXISTS`를 반환합니다.
- 재발급은 현재 활성 링크의 `expiresAt`을 재발급 시각으로 당긴 뒤 새 링크를 생성합니다. 따라서 이전 토큰은 즉시 사용할 수 없습니다.
- 현재 링크 조회는 만료된 링크를 반환하지 않으며 활성 링크가 없으면 `200`과 `data: null`을 반환합니다. 이 경우 클라이언트는 필요할 때 발급 API를 호출합니다.
- 초대받는 화면은 토큰으로 미리보기 API를 호출해 그룹명, 방장의 현재 닉네임, 활성 그룹원 수(방장 포함)를 표시합니다. 조회만으로 membership이나 링크 상태는 변경하지 않습니다. 그룹 ID, 초대 코드, 토큰 원문, 그룹원 목록은 반환하지 않습니다.
- 미리보기와 참여는 동일하게 토큰 존재·만료·그룹 `ACTIVE` 상태를 검사합니다. 토큰이 없으면 `404 GROUP_INVITE_LINK_NOT_FOUND`, 만료됐으면 `409 GROUP_INVITE_LINK_EXPIRED`, 그룹이 비활성이면 `409 GROUP_NOT_ACTIVE`입니다.
- backend access log에 토큰이 경로로 남지 않도록 미리보기와 참여 API는 `{"token":"..."}` request body로 토큰을 받습니다. 미리보기는 상태를 변경하지 않지만 토큰을 body에 담기 위해 POST를 사용합니다.
- 그룹 삭제 시 남아 있는 활성 링크도 삭제 시각으로 만료합니다.
- 서버는 클라이언트 배포 URL을 소유하지 않으므로 응답에는 완성 URL 대신 `groupId`, `token`, `expiresAt`을 반환합니다. 클라이언트가 `token`을 초대 화면 URL 끝에 조합합니다.

## 그룹 추천 계약

후보 `score`는 구성원별 취향 일치율과 비선호 감점을 반영한 0~100 추천 지표이며 찬성 인원 비율이나 만족 확률을 의미하지 않습니다. `v1.1`부터 음식 분류와 온도감은 각각 선택 항목 중 하나만 일치해도 충족됩니다. 기존 후보 점수는 재계산하지 않습니다. 정확한 계산식과 Before/After 예시는 [추천 점수 계약](../backend/recommendation-scoring.md)을 봅니다.

- 그룹 `v1.3`부터 새 후보를 생성할 때 같은 그룹이 최종 확정한 지 24시간 미만인 메뉴를 모두 제외합니다. 월요일 12시에 확정한 메뉴는 화요일 12시부터 다시 후보가 될 수 있습니다. 이전 투표의 나머지 후보와 다른 그룹의 확정 이력은 이 제외 조건에 영향을 주지 않습니다.
- 그룹 `v1.2`부터 1위를 유지하고, 2·3위 원점수 동점에서 조리 방식과 음식 분류의 겹침을 줄입니다. 한 명이라도 비선호를 제외한 최고 취향 일치율이 낮아지거나 고를 수 있는 메뉴가 모두 사라지면 기본 목록을 사용합니다. 후보 조회는 생성 시 저장한 순위를 반환합니다.
- 그룹 추천 시작은 `PREPARING` 세션을 생성합니다.
- 추천 시작 직후에는 후보를 생성하지 않으며 `candidates`는 빈 배열입니다.
- 모든 현재 `ACTIVE` 그룹 멤버가 준비 완료하면 서버가 후보를 생성하고 세션을 `OPEN`으로 전환합니다.
- 후보 생성에 사용한 당시 활성 그룹원의 취향과 후보 메뉴로 최대 5개의 `recommendationCategories`를 한 번 선택해 세션에 저장합니다. 이후 취향 수정이나 멤버 탈퇴로 다시 계산하지 않습니다.
- `COMMON`은 당시 모든 활성 그룹원이 선호하고 실제 후보 메뉴에도 연결된 카테고리입니다. 공통 항목은 연결된 후보 수가 많은 순서로 고르고, 동률이면 `categoryType`, `sortOrder`, ID 순서로 고릅니다.
- 5개에 못 미치면 추천 후보의 `rankNo` 순서로 활성 메뉴 카테고리를 중복 없이 `MENU` 출처로 채웁니다. 같은 메뉴 안에서는 `categoryType`, `sortOrder`, ID 순서입니다. 가능한 카테고리가 부족하면 5개 미만 또는 빈 배열을 반환합니다.
- `GET /api/v1/groups/{groupId}/recommendations/{sessionId}`의 `recommendationCategories`는 후보 생성 전에는 `null`, 생성 후에는 저장된 순서의 배열입니다. ID·출처·순위는 추천 당시 값이며 카테고리 이름은 조회 당시의 현재 이름입니다. 그룹 상세의 `recentlyRecommendation`에는 이 필드를 추가하지 않습니다.
- `createdAt`은 추천 세션 생성 시각, nullable `startedAt`은 `OPEN` 전환과 투표 시작 시각, `endedAt`은 최종 확정·취소·실패·만료 시각입니다.
- 준비 진행률의 분모는 현재 `ACTIVE` 그룹 멤버입니다.
- 멤버 탈퇴 후 남은 활성 멤버가 모두 준비 완료했다면 후보를 생성하고 `OPEN`으로 전환합니다.
- `PREPARING` 또는 `OPEN` 세션은 상태와 무관하게 `createdAt + 24h` 이후 만료됩니다.
- 만료 처리는 별도 scheduler 없이 생성/조회/상태 변경 API 접근 시점에 lazy expire로 수행합니다.
- 후보 조회 API는 `OPEN` 세션에서만 후보 목록을 반환합니다. `PREPARING`이면 `409 GROUP_RECOMMENDATION_NOT_OPEN`으로 거절합니다.
- 투표는 추천 세션당 회원 1표를 유지하며, `OPEN` 상태에서는 재투표로 선택 후보를 변경할 수 있습니다. 같은 후보에 다시 투표해도 표가 늘어나지 않으며, 확정·만료 등으로 종료된 세션에는 재투표할 수 없습니다.
- `OPEN` 세션에서 탈퇴한 멤버의 표는 제거합니다. 진행률과 후보별 득표, 최종 확정은 남은 표로 계산합니다. 탈퇴 뒤 재참여해도 이전 표는 되살아나지 않습니다.
- 최종 확정은 `OWNER`만 수행합니다.
- 최종 확정에서 동률이면 `rankNo`가 가장 낮은 후보를 선택합니다.
- 투표가 0건이면 `rankNo=1` 후보를 선택합니다.
- 그룹 추천 결과 기록 목록은 `GET /api/v2/groups/{groupId}/recommendations`를 사용합니다. 기존 v1 목록 필드에 `selectedMenuName`을 더하며, `FINALIZED`이고 최종 후보가 있을 때만 메뉴명을 반환하고 그 외 상태는 `null`입니다.
- 개별 기록의 후보와 투표 현황까지 필요한 경우 `GET /api/v1/groups/{groupId}/recommendations/{sessionId}`를 사용합니다.
- 기존 `GET /api/v1/groups/{groupId}/recommendations` 응답 계약에는 `selectedMenuName`을 추가하지 않습니다.
- 그룹 추천의 `contextJson`은 후보 생성 및 `OPEN` 전환 시에는 `null`입니다. 최종 확정 요청에 `latitude`, `longitude`, `radiusMeters`, `address`가 모두 있으면 해당 위치를 스냅샷으로 저장하고, 요청 body가 없거나 하나라도 없으면 확정만 처리한 뒤 `null`을 유지합니다. 이 위치는 `GroupLocation`을 조회하거나 갱신하지 않습니다.

그룹 최종 확정 요청 body와 위치 필드는 이전 클라이언트와의 호환을 위해 선택 사항입니다. 아래 네 필드를 모두 전달하면 클라이언트가 후보 주변 식당을 탐색하며 확장한 최종 검색 반경을 보존합니다. 일부만 전달하면 최종 확정은 정상 처리하고 위치 컨텍스트는 저장하지 않습니다.

```json
{
  "latitude": 37.498095,
  "longitude": 127.027610,
  "radiusMeters": 1500,
  "address": "서울 강남구 테헤란로 123"
}
```

## 상태와 error code

대표 상태:

- `PREPARING`
- `OPEN`
- `FINALIZED`
- `EXPIRED`
- `REROLLED_WITH_SKIP`
- `REROLLED_WITHOUT_SKIP`

대표 error code:

- `GROUP_NOT_FOUND`
- `GROUP_ACCESS_DENIED`
- `GROUP_UPDATE_FORBIDDEN`
- `GROUP_INVITE_FORBIDDEN`
- `GROUP_INVITE_LINK_ALREADY_EXISTS`
- `GROUP_INVITE_LINK_NOT_FOUND`
- `GROUP_INVITE_LINK_EXPIRED`
- `GROUP_RECOMMENDATION_ACTIVE_EXISTS`
- `GROUP_RECOMMENDATION_NOT_OPEN`
- `GROUP_RECOMMENDATION_REROLL_DISABLED`
- `GROUP_RECOMMENDATION_NO_CANDIDATES`

정확한 error envelope와 example은 OpenAPI metadata를 기준으로 봅니다.

## 관련 데이터

최신 저장 구조는 backend의 group JPA Entity를 기준으로 봅니다. 이력·만료·삭제 정책은 `docs/data/policies.md`의 그룹 절을 따릅니다.

## Harness 후보

아래 항목은 prose보다 harness로 검증하는 방향을 우선합니다.

- `OpenApiConfig.API_OPERATION_METADATA`의 GROUP/GREC entry와 backend Controller mapping drift
- `GroupApi.java` operation의 API ID, method, path, status metadata 누락
- group recommendation 상태 enum과 문서의 대표 상태 목록 drift
- group error code enum과 문서의 대표 error code 목록 drift
- `PREPARING`/`OPEN`/`EXPIRED` 상태 전이 테스트 존재 여부
- deprecated reroll endpoint가 410과 `GROUP_RECOMMENDATION_REROLL_DISABLED`를 유지하는지 여부
