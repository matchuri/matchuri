# 온보딩과 보호 API 접근

로그인은 회원의 신원을 확인합니다. 서버는 보호 요청에서 필수 약관 동의와 닉네임 확정도 확인합니다. 온보딩을 끝낼 수 있는 경로는 열어 두되, 상태를 읽는 일반 프로필 화면으로 곧바로 진입하는 것은 막기 위한 결정입니다.

## 접근 판단

1. 공개 경로는 `SecurityConfig`가 적용하는 경로·HTTP 메서드 설정을 따릅니다. OAuth2 교환은 단기 코드, refresh는 쿠키를 검증합니다. 두 요청 모두 기존 Access Token 없이 호출할 수 있습니다.
2. 서비스 API에서 JWT로 인증된 회원의 일반 보호 요청은 `RequiredAgreementAccessFilter`를 거칩니다. Access Token의 `requiredAgreementRevision`이 현재 서버 revision과 같으면 약관 검사를 통과합니다. 다르거나 없으면 DB의 동의 이력에서 최신 필수 버전 2종을 확인합니다. 미완료면 `403 MEMBER_AGREEMENT_REQUIRED`입니다.
3. 약관을 통과하면 DB에서 닉네임 확정 여부를 확인합니다. 미완료면 `403 MEMBER_NICKNAME_REQUIRED`입니다. 두 조건을 통과해도 해당 리소스의 소유권·그룹 역할·관리자 권한은 별도로 적용됩니다.

## 온보딩을 마치기 위한 예외

공개 경로와 OPTIONS는 온보딩 필터에서 제외합니다. 다음 네 요청도 온보딩 필터를 건너뛰며 서비스 요청 자체의 인증 요건은 유지됩니다.

| 메서드와 경로 | 예외가 필요한 이유 |
| --- | --- |
| `GET /api/v1/member-agreements/required-status` | 현재 누락 약관 확인 |
| `POST /api/v1/member-agreements/consents` | 누락 약관 동의 및 새 Access Token 수령 |
| `PATCH /api/v1/members/me` | 닉네임 확정. 필터 예외는 약관 완료 전에도 이 메서드에 적용 |
| `POST /api/v1/auth/logout` | 미완료 회원도 현재 세션을 종료 |

같은 경로의 `GET /api/v1/members/me`에는 예외가 적용되지 않습니다. 취향 프로필 입력은 화면 온보딩의 다음 단계이며 이 필터의 접근 차단 조건은 약관과 닉네임입니다. 관리 화면의 세션 인가는 [백엔드 보안 기준](../backend/security.md)이 설명합니다.

로그인·refresh·OAuth2 교환 후 화면은 `data.onboarding.nextStep`을 따릅니다. 동의 성공 시 새 Access Token으로 교체합니다. 구 토큰도 만료 전에는 DB 확인 결과와 닉네임 상태에 따라 보호 요청을 통과할 수 있습니다. [약관 API와 오류 처리](../api/member-required-agreements.md) · [온보딩 제품 기준](../product/specs/new-user-onboarding.md)
