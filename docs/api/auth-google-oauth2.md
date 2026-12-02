# Google·Kakao·Naver OAuth2 로그인

## 로그인과 토큰 교환

1. 브라우저는 `GET /api/v1/auth/oauth2/{provider}`로 로그인을 시작합니다. 지원 값은 `google`, `kakao`, `naver`입니다. Spring Security가 `/login/oauth2/code/{provider}`에서 결과를 받습니다. 공급자에 등록한 콜백의 프로토콜·호스트·포트·경로는 실제 콜백과 일치해야 합니다.
2. 성공하면 서버는 해당 로그인 세션의 Refresh Token을 `HttpOnly` 쿠키에 넣고 프론트 성공 경로의 공급자별 하위 경로로 이동시킵니다. 쿼리에는 `loginResult=success`, `provider`, 짧게 유효한 `code`가 들어갑니다. 이 교환 방식은 브라우저 이력·리퍼러·로그에 Access Token이 남는 것을 피하기 위한 결정입니다.
3. 프론트는 `POST /api/v1/auth/oauth2/exchange`에 공급자와 단기 코드를 보냅니다. 기존 Access Token 없이 교환하며 동일한 코드는 한 번만 사용할 수 있습니다. 응답의 Matchuri Access Token·회원 정보·`onboarding.nextStep`으로 세션과 화면을 설정합니다. 브라우저의 후속 복구는 [인증 세션의 refresh](./auth-session.md)를 사용합니다.
4. 실패하면 프론트 실패 경로로 이동합니다. `loginResult=failed`, `provider`, `errorCode`로 안내하거나 재시도합니다. 공급자 거절·사용자 식별 정보 누락·지원하지 않는 공급자·처리 실패를 구분합니다. 잘못된 공급자와 코드 조합, 만료·사용된 교환 코드는 교환에 실패합니다.

## 계정과 온보딩

- 기존 회원은 공급자와 공급자 사용자 ID 조합으로 식별합니다. 이메일이 같아도 자체 로그인 계정과 자동 병합하지 않습니다. 비활성·탈퇴 계정은 `MEMBER_INACTIVE_MEMBER`로 거절합니다.
- 신규 소셜 회원은 즉시 생성합니다. 이메일 로컬파트와 공급자 이름(이메일이 없으면 `user`와 공급자 이름)으로 임시 닉네임을 정하고 충돌 시 길이 한도 내에서 숫자 접미사를 붙입니다. 임시 닉네임은 닉네임 온보딩을 완료시키지 않습니다.
- 프론트는 교환 응답의 다음 단계에 따라 필수 약관, 닉네임, 취향 프로필을 진행합니다. 동의 제출 후 새 Access Token을 적용합니다. 서버의 서비스 접근 조건은 [온보딩 접근 정책](../decisions/required-agreements-api-access-policy.md)에서 확인합니다.
- API 인증에는 Matchuri JWT를 사용합니다. 공급자 토큰의 취급, 공급자별 사용자 정보 매핑과 인가 요청의 임시 보관은 [공급자 확장 결정](../decisions/oauth2-provider-extensibility.md)과 [인가 요청 저장 결정](../decisions/oauth2-authorization-request-storage.md)에 있습니다.

라우팅·응답 스키마는 `AuthController`와 OpenAPI, 프론트 복귀 파라미터는 `OAuth2RedirectService`가 기준입니다.
