# 인증 세션

인증 성공 시 응답의 `data`에 Access Token·유효 시간·회원·온보딩 상태를 담습니다. 일반 로그인과 refresh에서 Refresh Token은 브라우저의 `HttpOnly` 쿠키에 전달하며 body의 `refreshToken`은 null입니다. 프론트는 로그인, refresh, [OAuth2 교환](./auth-google-oauth2.md) 직후 `data.onboarding.nextStep`으로 이동할 화면을 결정합니다.

## 로컬 로그인

`POST /api/v1/auth/login` 직전 로그인용 CAPTCHA 토큰을 새로 발급받아 `captchaToken`으로 전송합니다. 서버는 계정 조회와 비밀번호 비교 전에 CAPTCHA를 검증합니다. 현재 Google 검증은 성공 여부·`login` action·설정된 score 임계값(기본 0.5)을 확인합니다. OAuth2에는 이 검증을 적용하지 않습니다.

| 실패 | 처리 |
| --- | --- |
| 필드 누락·빈 토큰 | 400 `COMMON_INVALID_BODY_FIELD` |
| CAPTCHA 거부·action 또는 score 불일치 | 400 `AUTH_CAPTCHA_VERIFICATION_FAILED` |
| CAPTCHA 공급자 장애·검증 불가 | 503 `AUTH_CAPTCHA_SERVICE_UNAVAILABLE`. 로그인을 중단 |
| 등록되지 않은 ID·잘못된 비밀번호 | 같은 401 `AUTH_LOGIN_FAILED`로 응답 |
| 올바른 비밀번호지만 비활성·탈퇴 회원 | 403 `MEMBER_INACTIVE_MEMBER` |

활성 회원은 로그인할 수 있습니다. 온보딩 미완료 상태에서 가능한 호출은 [보호 API 접근 정책](../decisions/required-agreements-api-access-policy.md)을 따릅니다. 공개 site key는 FE에, 공급자 검증용 secret은 BE에 두고 토큰·secret 원문을 로그에 남기지 않습니다.

## 브라우저 세션 복구와 종료

- `POST /api/v1/auth/refresh`는 기존 Access Token 없이 Refresh Token 쿠키로 세션을 복구합니다. 성공하면 현재 회원 상태로 Access Token을 발급하고 Refresh Token도 회전해 쿠키를 다시 설정합니다. 이전 값으로 재발급할 수 없습니다.
- 쿠키 누락·무효·만료는 각각 `AUTH_REFRESH_TOKEN_MISSING`, `AUTH_REFRESH_TOKEN_INVALID`, `AUTH_REFRESH_TOKEN_EXPIRED`입니다. 서버가 쿠키의 토큰을 검증하다 실패하면 응답에서 쿠키를 지웁니다. 비활성 회원은 재발급할 수 없습니다.
- `POST /api/v1/auth/logout`에는 인증과 해당 세션의 Refresh Token 쿠키가 필요합니다. 성공하면 현재 쿠키의 Refresh Token만 폐기하고 쿠키를 만료시킵니다. 다른 로그인 세션은 유지되며 이미 발급된 Access Token은 자체 만료 전까지 유효할 수 있습니다. 쿠키가 없으면 `AUTH_LOGOUT_FAILED`입니다.
- Refresh Token 쿠키 이름은 기본 `matchuri_refresh_token`입니다. `Secure`는 배포 설정을 따르고 운영 HTTPS에서는 활성화합니다. 구조는 `AuthController`, `LoginResponse`, 쿠키 속성은 `RefreshTokenCookieService`가 기준입니다.

## 로컬 부하 테스트

`POST /api/test/login`은 `local` 프로필에서만 동작합니다. 성능 테스트 준비 단계에서 지정한 활성 회원의 Access Token만 발급하며 Refresh Token 저장·쿠키 설정은 없습니다. 계정이 없거나 비활성이면 거절합니다. 일반 로그인 및 배포 환경에 대한 검증은 해당 환경의 실제 인증 경로를 사용합니다.
