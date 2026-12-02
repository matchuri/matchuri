# 회원 필수 약관과 온보딩

로그인·refresh·OAuth2 교환 응답의 `data.onboarding.nextStep`으로 약관 동의, 닉네임 확정, 취향 프로필 입력, 완료 순서의 다음 화면을 선택합니다. 소셜 신규 회원의 임시 닉네임은 닉네임 확정으로 처리하지 않습니다. 자체 가입 v2는 약관·닉네임·초기 취향을 가입 요청에서 함께 처리합니다. [온보딩 제품 기준](../product/specs/new-user-onboarding.md)

## 상태와 동의

- `GET /api/v1/member-agreements/required-status`는 인증된 회원의 `requiredAgreementsCompleted`와 `missingAgreementTypes`를 반환합니다. 로그인 후 화면 분기에 필요한 상태는 인증 응답에 이미 포함되며, 이 API는 약관 화면에서 누락된 종류를 다시 확인할 때 사용합니다.
- `POST /api/v1/member-agreements/consents`는 필수 두 종류와 각 종류의 최신 버전을 검증한 뒤 없는 이력만 저장합니다. 재제출로 동일 회원·종류·버전의 동의 기록이 늘지 않습니다. 과거 버전을 덮어쓰지 않고 현재 필수 버전의 존재 여부로 완료를 판정합니다.
- 동의 응답의 `accessToken`으로 교체하고 `onboarding.nextStep`으로 진행합니다. 새 토큰은 최신 약관 revision을 포함합니다. 구 토큰의 revision이 현재와 다르면 서버가 DB를 확인합니다. 닉네임 미완료이면 약관 통과 후에도 핵심 API가 차단됩니다.
- 약관 종류·버전은 `RequiredAgreementVersions`, 구조와 예시는 `MemberAgreementApi` 및 `/docs/openapi`를 기준으로 합니다. 현재 필수 종류는 `TERMS_OF_SERVICE`, `PRIVACY_POLICY`입니다.

## 오류에 따른 소비자 동작

회원 도메인의 약관·닉네임 오류는 로그인에 성공한 뒤 이용 조건을 만족했는지 구분하기 위한 것입니다. 인증 오류는 `AUTH_` 계열로 전달합니다.

| HTTP | 오류 코드 | 소비자 동작 |
| --- | --- | --- |
| 401 | `AUTH_TOKEN_MISSING`, `AUTH_TOKEN_INVALID`, `AUTH_TOKEN_EXPIRED` | 인증 상태를 복구 |
| 400 | `COMMON_INVALID_BODY_FIELD` | 누락·빈 필드 등 입력 형식 수정 |
| 400 | `MEMBER_AGREEMENT_INVALID_TYPE` | 클라이언트가 전송한 약관 종류 수정 |
| 400 | `MEMBER_AGREEMENT_REQUIRED_TYPES_MISSING` | 누락된 필수 종류를 포함해 다시 제출 |
| 409 | `MEMBER_AGREEMENT_VERSION_MISMATCH` | 화면이 사용하는 버전을 현재 약관과 맞춘 뒤 다시 동의 |
| 403 | `MEMBER_AGREEMENT_REQUIRED` | 약관 동의 화면으로 이동 |
| 403 | `MEMBER_NICKNAME_REQUIRED` | 닉네임 설정 화면에서 인증된 `PATCH /api/v1/members/me` 호출 |
| 404 / 403 | `MEMBER_NOT_FOUND` / `MEMBER_INACTIVE_MEMBER` | 활성 회원 조회 실패와 온보딩 미완료를 구분 |

온보딩 예외는 HTTP 메서드와 경로 쌍으로 결정합니다. 조회·동의·닉네임 설정·로그아웃의 예외 범위와 두 차단 사유의 우선순위는 [서버 인가 결정](../decisions/required-agreements-api-access-policy.md), 검증 항목은 [약관 시나리오](./member-required-agreements-test-scenarios.md)를 참조합니다.
